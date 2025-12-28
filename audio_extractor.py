#!/usr/bin/env python3
"""
音频提取模块
功能：从视频链接、本地文件、麦克风提取音频
"""

import os
import subprocess
import tempfile
import threading
import sys
from datetime import datetime

# 获取应用程序路径（支持 PyInstaller 打包后的路径）
def get_app_path():
    """获取应用程序所在目录"""
    if getattr(sys, 'frozen', False):
        # 打包后的路径
        return sys._MEIPASS
    else:
        # 开发环境路径
        return os.path.dirname(os.path.abspath(__file__))

# 设置 ffmpeg 路径
def setup_ffmpeg_path():
    """将 ffmpeg 添加到 PATH"""
    app_path = get_app_path()

    # 可能的 ffmpeg 路径列表
    ffmpeg_paths = [
        os.path.join(app_path, "ffmpeg.exe"),  # 打包在应用内
        r"C:\ffmpeg\ffmpeg-8.0.1-essentials_build\bin",  # 常见安装路径
        r"C:\ffmpeg\bin",
        r"C:\Program Files\ffmpeg\bin",
        r"C:\Program Files (x86)\ffmpeg\bin",
    ]

    for path in ffmpeg_paths:
        if os.path.isfile(path):
            # 如果是文件，添加其目录
            ffmpeg_dir = os.path.dirname(path)
            os.environ["PATH"] = ffmpeg_dir + os.pathsep + os.environ.get("PATH", "")
            print(f"  Found ffmpeg at: {ffmpeg_dir}")
            return True
        elif os.path.isdir(path):
            # 如果是目录，检查 ffmpeg.exe 是否存在
            ffmpeg_exe = os.path.join(path, "ffmpeg.exe")
            if os.path.exists(ffmpeg_exe):
                os.environ["PATH"] = path + os.pathsep + os.environ.get("PATH", "")
                print(f"  Found ffmpeg at: {path}")
                return True

    return False

# 初始化时设置 ffmpeg 路径
setup_ffmpeg_path()

# 输出目录
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
TEMP_DIR = os.path.join(OUTPUT_DIR, "temp")

# 如果是打包后运行，使用用户目录
if getattr(sys, 'frozen', False):
    user_dir = os.path.expanduser("~")
    OUTPUT_DIR = os.path.join(user_dir, "LanguageLearner", "output")
    TEMP_DIR = os.path.join(OUTPUT_DIR, "temp")

def ensure_dirs():
    """确保输出目录存在"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(TEMP_DIR, exist_ok=True)


def compress_audio_if_needed(audio_path: str, max_size_mb: int = 24) -> str:
    """
    如果音频文件超过指定大小，压缩它
    Whisper API 限制为 25MB，我们用 24MB 留点余量
    """
    file_size_mb = os.path.getsize(audio_path) / (1024 * 1024)

    if file_size_mb <= max_size_mb:
        return audio_path

    print(f"  ⚠️ 文件过大 ({file_size_mb:.1f}MB)，正在压缩...")

    # 生成压缩后的文件路径
    base, ext = os.path.splitext(audio_path)
    compressed_path = f"{base}_compressed.mp3"

    try:
        # 使用 ffmpeg 压缩：降低比特率到 64k
        cmd = [
            "ffmpeg",
            "-i", audio_path,
            "-b:a", "64k",  # 低比特率
            "-ar", "16000",  # 16kHz 采样率（Whisper 推荐）
            "-ac", "1",  # 单声道
            "-y",  # 覆盖
            compressed_path
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode == 0 and os.path.exists(compressed_path):
            new_size_mb = os.path.getsize(compressed_path) / (1024 * 1024)
            print(f"  ✅ 压缩完成: {new_size_mb:.1f}MB")
            return compressed_path
        else:
            print(f"  ⚠️ 压缩失败，使用原文件")
            return audio_path

    except Exception as e:
        print(f"  ⚠️ 压缩出错: {e}")
        return audio_path

def extract_audio_from_url(url: str) -> str:
    """
    从 YouTube/Bilibili 链接提取音频
    返回音频文件路径
    """
    ensure_dirs()

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join(TEMP_DIR, f"audio_{timestamp}.mp3")

    try:
        print("  正在下载音频，请稍候...")

        # 使用 yt-dlp 提取音频
        cmd = [
            "yt-dlp",
            "-x",  # 仅提取音频
            "--audio-format", "mp3",
            "--audio-quality", "0",  # 最高质量
            "-o", output_path.replace(".mp3", ".%(ext)s"),
            "--no-playlist",  # 不下载播放列表
            "--quiet",
            "--progress",
            url
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode != 0:
            print(f"  yt-dlp 错误: {result.stderr}")
            return None

        # 查找生成的文件（可能扩展名不同）
        base_path = output_path.replace(".mp3", "")
        for ext in [".mp3", ".m4a", ".webm", ".opus", ".wav"]:
            check_path = base_path + ext
            if os.path.exists(check_path):
                print(f"  ✅ 音频已提取: {os.path.basename(check_path)}")
                # 检查文件大小，必要时压缩
                final_path = compress_audio_if_needed(check_path)
                return final_path

        print("  ❌ 未找到提取的音频文件")
        return None

    except FileNotFoundError:
        print("  ❌ 错误: 未安装 yt-dlp")
        print("  请运行: pip3 install yt-dlp")
        return None
    except Exception as e:
        print(f"  ❌ 提取音频时出错: {e}")
        return None

def extract_audio_from_file(filepath: str) -> str:
    """
    从本地视频/音频文件提取音频
    返回音频文件路径
    """
    ensure_dirs()

    # 如果已经是音频文件，直接返回
    audio_extensions = [".mp3", ".wav", ".m4a", ".flac", ".ogg", ".opus"]
    if any(filepath.lower().endswith(ext) for ext in audio_extensions):
        print(f"  ✅ 已是音频文件: {os.path.basename(filepath)}")
        return filepath

    # 否则用 ffmpeg 提取音频
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join(TEMP_DIR, f"audio_{timestamp}.mp3")

    try:
        print("  正在提取音频...")

        cmd = [
            "ffmpeg",
            "-i", filepath,
            "-vn",  # 不要视频
            "-acodec", "libmp3lame",
            "-q:a", "2",  # 高质量
            "-y",  # 覆盖
            output_path
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)

        if result.returncode != 0:
            print(f"  ffmpeg 错误: {result.stderr[:200]}")
            return None

        if os.path.exists(output_path):
            print(f"  ✅ 音频已提取: {os.path.basename(output_path)}")
            return output_path

        return None

    except FileNotFoundError:
        print("  ❌ 错误: 未安装 ffmpeg")
        print("  请运行: sudo apt install ffmpeg")
        return None
    except Exception as e:
        print(f"  ❌ 提取音频时出错: {e}")
        return None

def record_from_microphone() -> str:
    """
    从麦克风录音
    返回音频文件路径
    """
    ensure_dirs()

    try:
        import sounddevice as sd
        from scipy.io.wavfile import write as write_wav
        import numpy as np
    except ImportError:
        print("  ❌ 错误: 缺少录音库")
        print("  请运行: pip3 install sounddevice scipy")
        return None

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join(TEMP_DIR, f"recording_{timestamp}.wav")

    # 录音参数
    sample_rate = 16000  # Whisper 推荐的采样率

    print("  🔴 录音中... 按 Enter 停止")

    # 使用列表存储录音数据
    recording_data = []
    is_recording = True

    def record():
        nonlocal is_recording
        while is_recording:
            chunk = sd.rec(int(sample_rate * 1), samplerate=sample_rate, channels=1, dtype='int16')
            sd.wait()
            recording_data.append(chunk)

    # 开始录音线程
    record_thread = threading.Thread(target=record)
    record_thread.start()

    # 等待用户按 Enter 停止
    input()
    is_recording = False
    record_thread.join()

    if not recording_data:
        print("  ❌ 未录制到任何音频")
        return None

    # 合并录音数据
    audio_data = np.concatenate(recording_data)

    # 保存为 WAV 文件
    write_wav(output_path, sample_rate, audio_data)

    duration = len(audio_data) / sample_rate
    print(f"  ✅ 录音完成: {duration:.1f} 秒")
    print(f"  📁 保存到: {os.path.basename(output_path)}")

    return output_path

if __name__ == "__main__":
    # 测试
    print("音频提取模块测试")
    print("1. 测试 YouTube")
    print("2. 测试麦克风")
    choice = input("选择: ")

    if choice == "1":
        url = input("输入 YouTube 链接: ")
        result = extract_audio_from_url(url)
        print(f"结果: {result}")
    elif choice == "2":
        result = record_from_microphone()
        print(f"结果: {result}")
