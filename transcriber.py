#!/usr/bin/env python3
"""
语音识别模块
功能：使用 Azure OpenAI Whisper 将音频转为文字
"""

import os
from openai import AzureOpenAI

def get_client():
    """创建 Azure OpenAI 客户端"""
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    api_key = os.getenv("AZURE_OPENAI_KEY")
    deployment = os.getenv("AZURE_WHISPER_DEPLOYMENT", "whisper")

    if not endpoint or not api_key:
        raise ValueError("请设置 AZURE_OPENAI_ENDPOINT 和 AZURE_OPENAI_KEY 环境变量")

    # Azure OpenAI 客户端
    client = AzureOpenAI(
        azure_endpoint=endpoint,
        api_key=api_key,
        api_version="2024-06-01"
    )

    return client, deployment

def transcribe_audio(audio_path: str) -> dict:
    """
    将音频文件转为文字

    参数:
        audio_path: 音频文件路径

    返回:
        dict: {
            "text": 完整文本,
            "segments": [
                {"start": 开始时间, "end": 结束时间, "text": 文本},
                ...
            ],
            "language": 检测到的语言
        }
    """
    try:
        client, deployment = get_client()

        print(f"  正在识别: {os.path.basename(audio_path)}")

        # 读取音频文件
        with open(audio_path, "rb") as audio_file:
            # 调用 Whisper API
            response = client.audio.transcriptions.create(
                model=deployment,
                file=audio_file,
                response_format="verbose_json",  # 获取详细信息包括时间戳
                language=None  # 自动检测语言
            )

        # 解析响应
        result = {
            "text": response.text,
            "language": getattr(response, "language", "unknown"),
            "segments": []
        }

        # 提取分段信息
        if hasattr(response, "segments") and response.segments:
            for seg in response.segments:
                result["segments"].append({
                    "start": getattr(seg, "start", 0),
                    "end": getattr(seg, "end", 0),
                    "text": getattr(seg, "text", "").strip()
                })
        else:
            # 如果没有分段，将整个文本作为一个段落
            # 按句号/问号/感叹号分割
            import re
            sentences = re.split(r'(?<=[.!?。！？])\s*', response.text)
            sentences = [s.strip() for s in sentences if s.strip()]

            for i, sentence in enumerate(sentences):
                result["segments"].append({
                    "start": i,
                    "end": i + 1,
                    "text": sentence
                })

        print(f"  ✅ 识别完成")
        print(f"  📝 检测到语言: {result['language']}")
        print(f"  📊 共 {len(result['segments'])} 个段落")

        return result

    except Exception as e:
        print(f"  ❌ 语音识别失败: {e}")
        return None

def transcribe_audio_simple(audio_path: str) -> str:
    """
    简单版本：只返回文本
    """
    result = transcribe_audio(audio_path)
    if result:
        return result["text"]
    return None

if __name__ == "__main__":
    # 测试
    print("语音识别模块测试")
    path = input("输入音频文件路径: ").strip()

    if os.path.exists(path):
        result = transcribe_audio(path)
        if result:
            print("\n--- 识别结果 ---")
            print(f"语言: {result['language']}")
            print(f"内容: {result['text'][:500]}...")
    else:
        print("文件不存在")
