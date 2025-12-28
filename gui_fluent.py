#!/usr/bin/env python3
"""
语言学习助手 - Fluent Design 版本
Language Learning Assistant - Fluent Design Edition

采用 Microsoft Fluent Design 风格:
- 深色模式 + 亚克力效果
- 卡片式选择器 (替代单选框)
- 时间轴日志 (Timeline Log)
- 现代化动画和交互
"""

import os
import sys
import json
import threading
import time
import locale
from datetime import datetime

import customtkinter as ctk
from tkinter import filedialog, messagebox

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# ===== Fluent Design 主题配置 =====
THEME = {
    # 背景层次
    "bg_base": "#0D0D0D",           # 最深背景
    "bg_surface": "#1A1A1A",        # 表面背景
    "bg_card": "#2B2B2B",           # 卡片背景
    "bg_card_hover": "#3A3A3A",     # 卡片悬停
    "bg_card_selected": "#1E3A5F",  # 卡片选中

    # 强调色 (电光紫/科技蓝)
    "accent": "#7B68EE",            # 主强调色 (中等紫)
    "accent_light": "#9B8BFF",      # 浅强调色
    "accent_glow": "#5B4BCF",       # 发光效果
    "accent_blue": "#0078D4",       # 科技蓝

    # 文本
    "text_primary": "#FFFFFF",
    "text_secondary": "#A0A0A0",
    "text_tertiary": "#6B6B6B",
    "text_accent": "#9B8BFF",

    # 状态色
    "success": "#10B981",           # 翡翠绿
    "warning": "#F59E0B",           # 琥珀橙
    "error": "#EF4444",             # 红色
    "info": "#3B82F6",              # 蓝色
    "processing": "#8B5CF6",        # 处理中紫色

    # 边框和分隔
    "border": "#3D3D3D",
    "border_accent": "#7B68EE",
    "divider": "#2A2A2A",

    # 进度条
    "progress_bg": "#2A2A2A",
    "progress_fill": "#7B68EE",
}

# 字体配置
FONTS = {
    "title": ("Segoe UI", 20, "bold"),
    "heading": ("Segoe UI", 14, "bold"),
    "body": ("Segoe UI", 12),
    "small": ("Segoe UI", 10),
    "icon": ("Segoe UI Emoji", 16),
    "icon_large": ("Segoe UI Emoji", 24),
}

# ===== 多语言支持 =====
TRANSLATIONS = {
    "en": {
        "app_title": "Language Learning Assistant",
        "input_source": "Input Source",
        "target_language": "Target Language",
        "start_processing": "Start Processing",
        "stop": "Stop",
        "activity_log": "Activity Timeline",
        "settings": "Settings",
        "output": "Output",
        "youtube": "YouTube",
        "bilibili": "Bilibili",
        "local_file": "Local File",
        "microphone": "Microphone",
        "chinese": "Chinese",
        "english": "English",
        "japanese": "Japanese",
        "korean": "Korean",
        "spanish": "Spanish",
        "french": "French",
        "german": "German",
        "ready": "Ready to start",
        "extracting": "Extracting audio...",
        "transcribing": "Transcribing speech...",
        "translating": "Translating & annotating...",
        "generating": "Generating document...",
        "completed": "Processing completed!",
        "failed": "Processing failed",
        "enter_url": "Enter video URL...",
        "select_file": "Select file...",
        "open_document": "Open Document",
        "no_output": "No output yet",
    },
    "zh": {
        "app_title": "语言学习助手",
        "input_source": "输入来源",
        "target_language": "目标语言",
        "start_processing": "开始处理",
        "stop": "停止",
        "activity_log": "处理时间轴",
        "settings": "设置",
        "output": "输出",
        "youtube": "YouTube",
        "bilibili": "Bilibili",
        "local_file": "本地文件",
        "microphone": "麦克风",
        "chinese": "中文",
        "english": "English",
        "japanese": "日本語",
        "korean": "한국어",
        "spanish": "Español",
        "french": "Français",
        "german": "Deutsch",
        "ready": "准备就绪",
        "extracting": "正在提取音频...",
        "transcribing": "正在识别语音...",
        "translating": "正在翻译标注...",
        "generating": "正在生成文档...",
        "completed": "处理完成！",
        "failed": "处理失败",
        "enter_url": "输入视频链接...",
        "select_file": "选择文件...",
        "open_document": "打开文档",
        "no_output": "暂无输出",
    }
}

current_lang = "en"

def get_system_language():
    try:
        lang = locale.getdefaultlocale()[0]
        if lang and lang.startswith("zh"):
            return "zh"
        return "en"
    except:
        return "en"

def t(key):
    return TRANSLATIONS.get(current_lang, TRANSLATIONS["en"]).get(key, key)

def set_language(lang):
    global current_lang
    if lang in TRANSLATIONS:
        current_lang = lang


# ===== 自定义组件 =====

class SelectableCard(ctk.CTkFrame):
    """
    可选择的卡片组件 - 替代传统单选框
    点击时有发光边框效果
    """

    def __init__(self, parent, icon: str, text: str, value: str,
                 variable=None, command=None, **kwargs):
        super().__init__(parent,
                        fg_color=THEME["bg_card"],
                        corner_radius=12,
                        border_width=2,
                        border_color=THEME["border"],
                        **kwargs)

        self.value = value
        self.variable = variable
        self.command = command
        self.is_selected = False

        # 布局
        self.grid_columnconfigure(0, weight=1)

        # 图标
        self.icon_label = ctk.CTkLabel(
            self, text=icon,
            font=FONTS["icon_large"],
            text_color=THEME["text_secondary"]
        )
        self.icon_label.grid(row=0, column=0, pady=(15, 5))

        # 文本
        self.text_label = ctk.CTkLabel(
            self, text=text,
            font=FONTS["small"],
            text_color=THEME["text_secondary"]
        )
        self.text_label.grid(row=1, column=0, pady=(0, 15), padx=10)

        # 绑定点击事件
        self.bind("<Button-1>", self.on_click)
        self.icon_label.bind("<Button-1>", self.on_click)
        self.text_label.bind("<Button-1>", self.on_click)

        # 绑定悬停事件
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        self.icon_label.bind("<Enter>", self.on_enter)
        self.text_label.bind("<Enter>", self.on_enter)

        # 检查初始状态
        if self.variable and self.variable.get() == self.value:
            self.set_selected(True)

    def on_click(self, event=None):
        if self.variable:
            self.variable.set(self.value)
        if self.command:
            self.command()

    def on_enter(self, event=None):
        if not self.is_selected:
            self.configure(fg_color=THEME["bg_card_hover"])

    def on_leave(self, event=None):
        if not self.is_selected:
            self.configure(fg_color=THEME["bg_card"])

    def set_selected(self, selected: bool):
        self.is_selected = selected
        if selected:
            self.configure(
                fg_color=THEME["bg_card_selected"],
                border_color=THEME["accent"]
            )
            self.icon_label.configure(text_color=THEME["accent_light"])
            self.text_label.configure(text_color=THEME["text_primary"])
        else:
            self.configure(
                fg_color=THEME["bg_card"],
                border_color=THEME["border"]
            )
            self.icon_label.configure(text_color=THEME["text_secondary"])
            self.text_label.configure(text_color=THEME["text_secondary"])


class CardGroup:
    """卡片组管理器 - 确保只有一个卡片被选中"""

    def __init__(self, variable):
        self.variable = variable
        self.cards = []
        self.variable.trace_add("write", self._on_variable_change)

    def add_card(self, card: SelectableCard):
        self.cards.append(card)
        # 检查初始状态
        if self.variable.get() == card.value:
            card.set_selected(True)

    def _on_variable_change(self, *args):
        current_value = self.variable.get()
        for card in self.cards:
            card.set_selected(card.value == current_value)


class TimelineItem(ctk.CTkFrame):
    """时间轴日志项"""

    STATUS_CONFIG = {
        "pending": {"icon": "⏳", "color": THEME["text_tertiary"]},
        "processing": {"icon": "🔄", "color": THEME["processing"]},
        "success": {"icon": "✅", "color": THEME["success"]},
        "warning": {"icon": "⚠️", "color": THEME["warning"]},
        "error": {"icon": "❌", "color": THEME["error"]},
        "info": {"icon": "ℹ️", "color": THEME["info"]},
    }

    def __init__(self, parent, message: str, status: str = "info",
                 timestamp: str = None, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)

        self.grid_columnconfigure(1, weight=1)

        # 时间线连接点
        self.dot = ctk.CTkLabel(
            self, text="●",
            font=("Segoe UI", 10),
            text_color=self.STATUS_CONFIG.get(status, self.STATUS_CONFIG["info"])["color"],
            width=20
        )
        self.dot.grid(row=0, column=0, padx=(5, 0), sticky="n", pady=(5, 0))

        # 内容容器
        content = ctk.CTkFrame(self, fg_color=THEME["bg_card"], corner_radius=8)
        content.grid(row=0, column=1, sticky="ew", padx=(10, 5), pady=3)
        content.grid_columnconfigure(1, weight=1)

        # 状态图标
        config = self.STATUS_CONFIG.get(status, self.STATUS_CONFIG["info"])
        self.status_icon = ctk.CTkLabel(
            content, text=config["icon"],
            font=FONTS["icon"],
            width=30
        )
        self.status_icon.grid(row=0, column=0, padx=(10, 5), pady=8)

        # 消息文本
        self.message_label = ctk.CTkLabel(
            content, text=message,
            font=FONTS["body"],
            text_color=THEME["text_primary"],
            anchor="w"
        )
        self.message_label.grid(row=0, column=1, sticky="w", pady=8)

        # 时间戳
        if timestamp:
            self.time_label = ctk.CTkLabel(
                content, text=timestamp,
                font=FONTS["small"],
                text_color=THEME["text_tertiary"]
            )
            self.time_label.grid(row=0, column=2, padx=(10, 15), pady=8)

    def update_status(self, status: str):
        config = self.STATUS_CONFIG.get(status, self.STATUS_CONFIG["info"])
        self.status_icon.configure(text=config["icon"])
        self.dot.configure(text_color=config["color"])


class TimelineLog(ctk.CTkScrollableFrame):
    """时间轴日志组件"""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=THEME["bg_surface"],
                        corner_radius=12, **kwargs)

        self.items = []
        self.grid_columnconfigure(0, weight=1)

        # 时间线装饰线
        self.line_canvas = None

    def add_item(self, message: str, status: str = "info") -> TimelineItem:
        timestamp = datetime.now().strftime("%H:%M:%S")

        item = TimelineItem(self, message, status, timestamp)
        item.grid(row=len(self.items), column=0, sticky="ew", pady=2)

        self.items.append(item)

        # 滚动到底部
        self.after(50, lambda: self._parent_canvas.yview_moveto(1.0))

        return item

    def clear(self):
        for item in self.items:
            item.destroy()
        self.items = []

    def update_last_item(self, status: str):
        if self.items:
            self.items[-1].update_status(status)


class ModernProgressBar(ctk.CTkFrame):
    """现代化进度条"""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color=THEME["bg_surface"],
                        corner_radius=12, height=80, **kwargs)

        self.grid_columnconfigure(0, weight=1)

        # 状态文本
        self.status_label = ctk.CTkLabel(
            self, text=t("ready"),
            font=FONTS["body"],
            text_color=THEME["text_primary"]
        )
        self.status_label.grid(row=0, column=0, sticky="w", padx=20, pady=(15, 5))

        # 进度条
        self.progress = ctk.CTkProgressBar(
            self,
            progress_color=THEME["accent"],
            fg_color=THEME["progress_bg"],
            height=8,
            corner_radius=4
        )
        self.progress.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 5))
        self.progress.set(0)

        # 百分比和时间
        info_frame = ctk.CTkFrame(self, fg_color="transparent")
        info_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 15))
        info_frame.grid_columnconfigure(1, weight=1)

        self.percent_label = ctk.CTkLabel(
            info_frame, text="0%",
            font=FONTS["small"],
            text_color=THEME["text_secondary"]
        )
        self.percent_label.grid(row=0, column=0, sticky="w")

        self.time_label = ctk.CTkLabel(
            info_frame, text="",
            font=FONTS["small"],
            text_color=THEME["text_tertiary"]
        )
        self.time_label.grid(row=0, column=2, sticky="e")

    def set_progress(self, value: float, status: str = None):
        self.progress.set(value / 100)
        self.percent_label.configure(text=f"{int(value)}%")
        if status:
            self.status_label.configure(text=status)

    def set_time(self, text: str):
        self.time_label.configure(text=text)


class FluentLanguageLearner(ctk.CTk):
    """Fluent Design 主应用"""

    def __init__(self):
        super().__init__()

        # 窗口配置
        self.title(t("app_title"))
        self.geometry("1000x700")
        self.minsize(900, 600)

        # 设置外观
        ctk.set_appearance_mode("dark")
        self.configure(fg_color=THEME["bg_base"])

        # 状态变量
        self.is_processing = False
        self.output_file_path = None
        self.start_time = None

        # 创建界面
        self.create_layout()
        self.check_api_config()

    def create_layout(self):
        """创建主布局"""

        # 配置 grid
        self.grid_columnconfigure(0, weight=0, minsize=320)  # 左侧面板
        self.grid_columnconfigure(1, weight=1)               # 右侧面板
        self.grid_rowconfigure(0, weight=1)

        # ===== 左侧控制面板 =====
        left_panel = ctk.CTkFrame(self, fg_color=THEME["bg_surface"], corner_radius=0)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 1))
        left_panel.grid_rowconfigure(4, weight=1)  # 弹性空间

        self.create_left_panel(left_panel)

        # ===== 右侧内容面板 =====
        right_panel = ctk.CTkFrame(self, fg_color=THEME["bg_base"], corner_radius=0)
        right_panel.grid(row=0, column=1, sticky="nsew")
        right_panel.grid_columnconfigure(0, weight=1)
        right_panel.grid_rowconfigure(1, weight=1)

        self.create_right_panel(right_panel)

    def create_left_panel(self, parent):
        """创建左侧控制面板"""

        # Logo 和标题
        header = ctk.CTkFrame(parent, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(25, 20))

        ctk.CTkLabel(
            header, text="🎓",
            font=("Segoe UI Emoji", 32)
        ).pack(side="left")

        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.pack(side="left", padx=15)

        ctk.CTkLabel(
            title_frame, text=t("app_title"),
            font=FONTS["heading"],
            text_color=THEME["text_primary"]
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_frame, text="Fluent Edition",
            font=FONTS["small"],
            text_color=THEME["accent_light"]
        ).pack(anchor="w")

        # 分隔线
        ctk.CTkFrame(parent, fg_color=THEME["divider"], height=1).grid(
            row=1, column=0, sticky="ew", padx=20, pady=10)

        # ===== 输入来源区域 =====
        source_section = ctk.CTkFrame(parent, fg_color="transparent")
        source_section.grid(row=2, column=0, sticky="ew", padx=20, pady=10)

        ctk.CTkLabel(
            source_section, text=t("input_source"),
            font=FONTS["heading"],
            text_color=THEME["text_primary"]
        ).pack(anchor="w", pady=(0, 15))

        # 来源卡片网格
        source_grid = ctk.CTkFrame(source_section, fg_color="transparent")
        source_grid.pack(fill="x")
        source_grid.grid_columnconfigure((0, 1), weight=1, uniform="source")

        self.source_var = ctk.StringVar(value="youtube")
        self.source_group = CardGroup(self.source_var)

        sources = [
            ("🎬", t("youtube"), "youtube"),
            ("📺", t("bilibili"), "bilibili"),
            ("📁", t("local_file"), "local_file"),
            ("🎤", t("microphone"), "microphone"),
        ]

        for i, (icon, text, value) in enumerate(sources):
            card = SelectableCard(
                source_grid, icon, text, value,
                variable=self.source_var,
                command=self.on_source_change
            )
            card.grid(row=i // 2, column=i % 2, padx=5, pady=5, sticky="ew")
            self.source_group.add_card(card)

        # URL 输入框
        self.url_entry = ctk.CTkEntry(
            source_section,
            placeholder_text=t("enter_url"),
            font=FONTS["body"],
            height=45,
            corner_radius=10,
            fg_color=THEME["bg_card"],
            border_color=THEME["border"],
            text_color=THEME["text_primary"]
        )
        self.url_entry.pack(fill="x", pady=(15, 0))

        # 浏览按钮 (初始隐藏)
        self.browse_btn = ctk.CTkButton(
            source_section, text="📂 " + t("select_file"),
            font=FONTS["body"],
            height=40,
            corner_radius=10,
            fg_color=THEME["bg_card"],
            hover_color=THEME["bg_card_hover"],
            command=self.browse_file
        )

        # ===== 目标语言区域 =====
        lang_section = ctk.CTkFrame(parent, fg_color="transparent")
        lang_section.grid(row=3, column=0, sticky="ew", padx=20, pady=(20, 10))

        ctk.CTkLabel(
            lang_section, text=t("target_language"),
            font=FONTS["heading"],
            text_color=THEME["text_primary"]
        ).pack(anchor="w", pady=(0, 15))

        # 语言卡片网格
        lang_grid = ctk.CTkFrame(lang_section, fg_color="transparent")
        lang_grid.pack(fill="x")
        lang_grid.grid_columnconfigure((0, 1, 2), weight=1, uniform="lang")

        self.lang_var = ctk.StringVar(value="zh")
        self.lang_group = CardGroup(self.lang_var)

        languages = [
            ("🇨🇳", t("chinese"), "zh"),
            ("🇺🇸", t("english"), "en"),
            ("🇯🇵", t("japanese"), "ja"),
            ("🇰🇷", t("korean"), "ko"),
            ("🇪🇸", t("spanish"), "es"),
            ("🇫🇷", t("french"), "fr"),
        ]

        for i, (icon, text, value) in enumerate(languages):
            card = SelectableCard(
                lang_grid, icon, text, value,
                variable=self.lang_var
            )
            card.grid(row=i // 3, column=i % 3, padx=4, pady=4, sticky="ew")
            self.lang_group.add_card(card)

        # ===== 开始按钮 =====
        self.start_btn = ctk.CTkButton(
            parent,
            text="▶  " + t("start_processing"),
            font=FONTS["heading"],
            height=55,
            corner_radius=12,
            fg_color=THEME["accent"],
            hover_color=THEME["accent_light"],
            command=self.start_processing
        )
        self.start_btn.grid(row=5, column=0, sticky="ew", padx=20, pady=20)

        # ===== 输出区域 =====
        output_frame = ctk.CTkFrame(parent, fg_color=THEME["bg_card"], corner_radius=12)
        output_frame.grid(row=6, column=0, sticky="ew", padx=20, pady=(0, 20))

        ctk.CTkLabel(
            output_frame, text="📄 " + t("output"),
            font=FONTS["body"],
            text_color=THEME["text_secondary"]
        ).pack(anchor="w", padx=15, pady=(12, 5))

        self.output_label = ctk.CTkLabel(
            output_frame, text=t("no_output"),
            font=FONTS["small"],
            text_color=THEME["accent_light"],
            cursor="hand2"
        )
        self.output_label.pack(anchor="w", padx=15, pady=(0, 12))
        self.output_label.bind("<Button-1>", lambda e: self.open_output())

        # ===== 设置按钮 =====
        settings_btn = ctk.CTkButton(
            parent, text="⚙️  " + t("settings"),
            font=FONTS["body"],
            height=40,
            corner_radius=10,
            fg_color="transparent",
            hover_color=THEME["bg_card"],
            border_width=1,
            border_color=THEME["border"],
            command=self.show_settings
        )
        settings_btn.grid(row=7, column=0, sticky="ew", padx=20, pady=(0, 20))

    def create_right_panel(self, parent):
        """创建右侧内容面板"""

        # 标题
        header = ctk.CTkFrame(parent, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=25, pady=(25, 15))

        ctk.CTkLabel(
            header, text="📊 " + t("activity_log"),
            font=FONTS["heading"],
            text_color=THEME["text_primary"]
        ).pack(side="left")

        # 时间轴日志
        self.timeline = TimelineLog(parent)
        self.timeline.grid(row=1, column=0, sticky="nsew", padx=25, pady=(0, 15))

        # 添加欢迎消息
        self.timeline.add_item(t("ready"), "info")

        # 进度条
        self.progress_bar = ModernProgressBar(parent)
        self.progress_bar.grid(row=2, column=0, sticky="ew", padx=25, pady=(0, 25))

    def on_source_change(self):
        """输入来源改变时"""
        source = self.source_var.get()

        if source == "local_file":
            self.url_entry.pack_forget()
            self.browse_btn.pack(fill="x", pady=(15, 0))
        else:
            self.browse_btn.pack_forget()
            self.url_entry.pack(fill="x", pady=(15, 0))

            if source == "youtube":
                self.url_entry.configure(placeholder_text="https://youtube.com/...")
            elif source == "bilibili":
                self.url_entry.configure(placeholder_text="https://bilibili.com/...")
            else:
                self.url_entry.configure(placeholder_text=t("enter_url"))

    def browse_file(self):
        """浏览文件"""
        filetypes = [
            ("Media Files", "*.mp3 *.mp4 *.wav *.m4a *.webm *.mkv *.avi"),
            ("All Files", "*.*")
        ]
        filepath = filedialog.askopenfilename(filetypes=filetypes)
        if filepath:
            self.url_entry.delete(0, "end")
            self.url_entry.insert(0, filepath)

    def check_api_config(self):
        """检查 API 配置"""
        load_config()
        endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
        if not endpoint:
            self.timeline.add_item("API not configured - Click Settings", "warning")
        else:
            self.timeline.add_item("API configuration loaded", "success")

    def start_processing(self):
        """开始处理"""
        if self.is_processing:
            return

        source = self.source_var.get()
        url = self.url_entry.get().strip()

        # 验证
        if source in ["youtube", "bilibili"] and not url:
            messagebox.showerror("Error", "Please enter a URL")
            return

        if source == "local_file" and not os.path.exists(url):
            messagebox.showerror("Error", "File not found")
            return

        # 开始
        self.is_processing = True
        self.start_time = time.time()
        self.start_btn.configure(state="disabled", text="⏳ Processing...")
        self.timeline.clear()
        self.progress_bar.set_progress(0, t("extracting"))

        # 后台线程
        thread = threading.Thread(
            target=self.process_task,
            args=(source, url, self.lang_var.get())
        )
        thread.start()

    def process_task(self, source, url, target_lang):
        """后台处理任务"""
        try:
            from audio_extractor import extract_audio_from_url, extract_audio_from_file
            from transcriber import transcribe_audio
            from translator import translate_and_annotate
            from doc_generator import generate_word_document

            # 步骤1: 提取音频
            self.after(0, lambda: self.timeline.add_item(t("extracting"), "processing"))
            self.after(0, lambda: self.progress_bar.set_progress(10, t("extracting")))

            if source in ["youtube", "bilibili"]:
                audio_path = extract_audio_from_url(url)
            else:
                audio_path = extract_audio_from_file(url)

            if not audio_path:
                self.after(0, lambda: self.on_error("Audio extraction failed"))
                return

            self.after(0, lambda: self.timeline.update_last_item("success"))

            # 步骤2: 语音识别
            self.after(0, lambda: self.timeline.add_item(t("transcribing"), "processing"))
            self.after(0, lambda: self.progress_bar.set_progress(30, t("transcribing")))

            transcript = transcribe_audio(audio_path)

            if not transcript:
                self.after(0, lambda: self.on_error("Transcription failed"))
                return

            self.after(0, lambda: self.timeline.update_last_item("success"))
            segments = len(transcript.get("segments", []))
            self.after(0, lambda: self.timeline.add_item(f"Found {segments} segments", "info"))

            # 步骤3: 翻译标注
            self.after(0, lambda: self.timeline.add_item(t("translating"), "processing"))
            self.after(0, lambda: self.progress_bar.set_progress(50, t("translating")))

            result = translate_and_annotate(transcript, target_lang)

            if not result:
                self.after(0, lambda: self.on_error("Translation failed"))
                return

            self.after(0, lambda: self.timeline.update_last_item("success"))

            # 步骤4: 生成文档
            self.after(0, lambda: self.timeline.add_item(t("generating"), "processing"))
            self.after(0, lambda: self.progress_bar.set_progress(85, t("generating")))

            lang_names = {"zh": "中文", "en": "English", "ja": "日本語",
                         "ko": "한국어", "es": "Español", "fr": "Français"}
            doc_path = generate_word_document(result, lang_names.get(target_lang, target_lang))

            self.output_file_path = doc_path
            self.after(0, lambda: self.on_complete(doc_path))

        except Exception as e:
            self.after(0, lambda: self.on_error(str(e)))

    def on_complete(self, doc_path):
        """处理完成"""
        self.is_processing = False
        self.start_btn.configure(state="normal", text="▶  " + t("start_processing"))

        self.timeline.update_last_item("success")
        self.timeline.add_item(t("completed"), "success")
        self.progress_bar.set_progress(100, t("completed"))

        self.output_label.configure(text=os.path.basename(doc_path))

        messagebox.showinfo("Success", f"Document saved:\n{doc_path}")

    def on_error(self, error_msg):
        """处理错误"""
        self.is_processing = False
        self.start_btn.configure(state="normal", text="▶  " + t("start_processing"))

        self.timeline.update_last_item("error")
        self.timeline.add_item(f"Error: {error_msg[:50]}", "error")
        self.progress_bar.set_progress(0, t("failed"))

        messagebox.showerror("Error", error_msg)

    def open_output(self):
        """打开输出文件"""
        if self.output_file_path and os.path.exists(self.output_file_path):
            if sys.platform == "win32":
                os.startfile(self.output_file_path)
            else:
                import subprocess
                subprocess.run(["xdg-open", self.output_file_path])

    def show_settings(self):
        """显示设置窗口"""
        SettingsDialog(self)


class SettingsDialog(ctk.CTkToplevel):
    """设置对话框"""

    def __init__(self, parent):
        super().__init__(parent)

        self.title(t("settings"))
        self.geometry("500x550")
        self.configure(fg_color=THEME["bg_base"])
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        # 居中
        self.update_idletasks()
        x = (self.winfo_screenwidth() - 500) // 2
        y = (self.winfo_screenheight() - 550) // 2
        self.geometry(f"+{x}+{y}")

        self.create_widgets()

    def create_widgets(self):
        # 标题
        ctk.CTkLabel(
            self, text="⚙️ Settings",
            font=FONTS["title"],
            text_color=THEME["text_primary"]
        ).pack(anchor="w", padx=30, pady=(30, 20))

        # 卡片容器
        card = ctk.CTkFrame(self, fg_color=THEME["bg_surface"], corner_radius=12)
        card.pack(fill="both", expand=True, padx=30, pady=(0, 30))

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=25, pady=25)

        # Endpoint
        ctk.CTkLabel(inner, text="Azure OpenAI Endpoint",
                    font=FONTS["body"], text_color=THEME["text_secondary"]).pack(anchor="w")

        self.endpoint_entry = ctk.CTkEntry(
            inner, font=FONTS["body"], height=40,
            fg_color=THEME["bg_card"], border_color=THEME["border"]
        )
        self.endpoint_entry.pack(fill="x", pady=(5, 15))
        self.endpoint_entry.insert(0, os.getenv("AZURE_OPENAI_ENDPOINT", ""))

        # API Key
        ctk.CTkLabel(inner, text="API Key",
                    font=FONTS["body"], text_color=THEME["text_secondary"]).pack(anchor="w")

        self.key_entry = ctk.CTkEntry(
            inner, font=FONTS["body"], height=40, show="●",
            fg_color=THEME["bg_card"], border_color=THEME["border"]
        )
        self.key_entry.pack(fill="x", pady=(5, 15))
        self.key_entry.insert(0, os.getenv("AZURE_OPENAI_KEY", ""))

        # Whisper Deployment
        ctk.CTkLabel(inner, text="Whisper Deployment",
                    font=FONTS["body"], text_color=THEME["text_secondary"]).pack(anchor="w")

        self.whisper_entry = ctk.CTkEntry(
            inner, font=FONTS["body"], height=40,
            fg_color=THEME["bg_card"], border_color=THEME["border"]
        )
        self.whisper_entry.pack(fill="x", pady=(5, 15))
        self.whisper_entry.insert(0, os.getenv("AZURE_WHISPER_DEPLOYMENT", "whisper"))

        # GPT Deployment
        ctk.CTkLabel(inner, text="GPT Deployment",
                    font=FONTS["body"], text_color=THEME["text_secondary"]).pack(anchor="w")

        self.gpt_entry = ctk.CTkEntry(
            inner, font=FONTS["body"], height=40,
            fg_color=THEME["bg_card"], border_color=THEME["border"]
        )
        self.gpt_entry.pack(fill="x", pady=(5, 25))
        self.gpt_entry.insert(0, os.getenv("AZURE_GPT_DEPLOYMENT", "gpt-4o"))

        # 按钮
        btn_frame = ctk.CTkFrame(inner, fg_color="transparent")
        btn_frame.pack(fill="x")

        ctk.CTkButton(
            btn_frame, text="Save",
            font=FONTS["body"], height=45,
            fg_color=THEME["accent"],
            hover_color=THEME["accent_light"],
            command=self.save
        ).pack(side="left", expand=True, fill="x", padx=(0, 10))

        ctk.CTkButton(
            btn_frame, text="Cancel",
            font=FONTS["body"], height=45,
            fg_color=THEME["bg_card"],
            hover_color=THEME["bg_card_hover"],
            command=self.destroy
        ).pack(side="left", expand=True, fill="x")

    def save(self):
        endpoint = self.endpoint_entry.get().strip()
        key = self.key_entry.get().strip()
        whisper = self.whisper_entry.get().strip()
        gpt = self.gpt_entry.get().strip()

        if not endpoint or not key:
            messagebox.showerror("Error", "Endpoint and API Key are required")
            return

        config = {
            "AZURE_OPENAI_ENDPOINT": endpoint,
            "AZURE_OPENAI_KEY": key,
            "AZURE_WHISPER_DEPLOYMENT": whisper or "whisper",
            "AZURE_GPT_DEPLOYMENT": gpt or "gpt-4o",
            "UI_LANGUAGE": current_lang
        }

        if save_config(config):
            for k, v in config.items():
                os.environ[k] = v
            messagebox.showinfo("Success", "Settings saved!")
            self.destroy()
        else:
            messagebox.showerror("Error", "Failed to save settings")


# ===== 配置管理 =====

def get_config_path():
    if sys.platform == "win32":
        app_data = os.environ.get("APPDATA", os.path.expanduser("~"))
        config_dir = os.path.join(app_data, "LanguageLearner")
    else:
        config_dir = os.path.join(os.path.expanduser("~"), ".language-learner")
    os.makedirs(config_dir, exist_ok=True)
    return os.path.join(config_dir, "config.json")

def load_config():
    global current_lang
    config_path = get_config_path()

    if os.path.exists(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                config = json.load(f)
                for key, value in config.items():
                    if key == "UI_LANGUAGE" and value:
                        set_language(value)
                    elif value:
                        os.environ[key] = value
                return True
        except:
            pass
    else:
        set_language(get_system_language())
    return False

def save_config(config: dict):
    try:
        with open(get_config_path(), "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2)
        return True
    except:
        return False


# ===== 主入口 =====

def main():
    load_config()

    app = FluentLanguageLearner()
    app.mainloop()


if __name__ == "__main__":
    main()
