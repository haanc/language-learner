# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller 打包配置文件
语言学习助手 Language Learning Assistant (Fluent Design Edition)
"""

import sys
import os

block_cipher = None

# 项目路径
project_path = os.path.dirname(os.path.abspath(SPEC))

# ffmpeg 路径 (Windows)
ffmpeg_dir = "C:\\ffmpeg\\ffmpeg-8.0.1-essentials_build\\bin"

# 检查 ffmpeg 是否存在
ffmpeg_binaries = []
if os.path.exists(ffmpeg_dir):
    for exe in ["ffmpeg.exe", "ffprobe.exe"]:
        exe_path = os.path.join(ffmpeg_dir, exe)
        if os.path.exists(exe_path):
            ffmpeg_binaries.append((exe_path, "."))
    print(f"Found ffmpeg binaries: {ffmpeg_binaries}")
else:
    print(f"WARNING: ffmpeg directory not found: {ffmpeg_dir}")

a = Analysis(
    ['gui_fluent.py'],
    pathex=[project_path],
    binaries=ffmpeg_binaries,
    datas=[
        ('audio_extractor.py', '.'),
        ('transcriber.py', '.'),
        ('translator.py', '.'),
        ('doc_generator.py', '.'),
    ],
    hiddenimports=[
        'openai',
        'customtkinter',
        'docx',
        'docx.shared',
        'docx.enum.text',
        'docx.enum.table',
        'scipy',
        'scipy.io',
        'scipy.io.wavfile',
        'sounddevice',
        'yt_dlp',
        'PIL',
        'PIL.Image',
        'json',
        'concurrent.futures',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'torch',
        'tensorflow',
        'numpy.testing',
        'pandas',
        'matplotlib',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='LanguageLearner',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)
