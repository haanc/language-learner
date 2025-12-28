#!/usr/bin/env python3
"""
Word 文档生成模块
功能：生成逐行对照的学习文档，包含原文、译文、语法标注、词汇表
"""

import os
import sys
from datetime import datetime
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

# 输出目录
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")

# 如果是打包后运行，使用用户目录
if getattr(sys, 'frozen', False):
    user_dir = os.path.expanduser("~")
    OUTPUT_DIR = os.path.join(user_dir, "LanguageLearner", "output")

def ensure_output_dir():
    """确保输出目录存在"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

def generate_word_document(translation_result: dict, target_lang_name: str) -> str:
    """
    生成 Word 学习文档

    参数:
        translation_result: 翻译标注结果
        target_lang_name: 目标语言名称

    返回:
        str: 生成的文档路径
    """
    ensure_output_dir()

    # 创建文档
    doc = Document()

    # 设置标题
    title = doc.add_heading('语言学习笔记', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # 添加元信息
    source_lang = translation_result.get("source_language", "未知")
    target_lang = translation_result.get("target_language", target_lang_name)

    meta_para = doc.add_paragraph()
    meta_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    meta_run = meta_para.add_run(f"原文语言: {source_lang} → 目标语言: {target_lang}")
    meta_run.font.size = Pt(12)
    meta_run.font.color.rgb = RGBColor(100, 100, 100)

    date_para = doc.add_paragraph()
    date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    date_run = date_para.add_run(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    date_run.font.size = Pt(10)
    date_run.font.color.rgb = RGBColor(150, 150, 150)

    doc.add_paragraph()  # 空行

    # 添加目录说明
    doc.add_heading('使用说明', level=1)
    usage_text = """本文档包含逐句对照的原文和译文，以及每句话的：
• 语法要点：帮助理解句子结构
• 重点词汇：标注生词和重要表达

建议学习方法：
1. 先阅读原文，尝试理解
2. 对照译文检验理解
3. 学习语法要点和词汇
4. 尝试复述或仿写"""
    doc.add_paragraph(usage_text)

    doc.add_paragraph()  # 空行
    doc.add_heading('正文内容', level=1)

    # 处理每个条目
    entries = translation_result.get("entries", [])

    for i, entry in enumerate(entries, 1):
        original = entry.get("original", "")
        translation = entry.get("translation", "")
        grammar_notes = entry.get("grammar_notes", "")
        vocabulary = entry.get("vocabulary", [])

        # 添加序号标题
        doc.add_heading(f'第 {i} 句', level=2)

        # 创建对照表格
        table = doc.add_table(rows=2, cols=2)
        table.style = 'Table Grid'
        table.alignment = WD_TABLE_ALIGNMENT.CENTER

        # 设置表格宽度
        for row in table.rows:
            for cell in row.cells:
                cell.width = Inches(3.5)

        # 原文
        cell_orig_label = table.cell(0, 0)
        cell_orig_label.text = "原文"
        run = cell_orig_label.paragraphs[0].runs[0]
        run.font.bold = True
        run.font.color.rgb = RGBColor(0, 100, 180)

        cell_orig_text = table.cell(0, 1)
        cell_orig_text.text = original
        run = cell_orig_text.paragraphs[0].runs[0]
        run.font.size = Pt(12)

        # 译文
        cell_trans_label = table.cell(1, 0)
        cell_trans_label.text = "译文"
        run = cell_trans_label.paragraphs[0].runs[0]
        run.font.bold = True
        run.font.color.rgb = RGBColor(0, 150, 100)

        cell_trans_text = table.cell(1, 1)
        cell_trans_text.text = translation
        run = cell_trans_text.paragraphs[0].runs[0]
        run.font.size = Pt(12)

        # 语法要点
        if grammar_notes:
            grammar_para = doc.add_paragraph()
            grammar_label = grammar_para.add_run("📚 语法要点：")
            grammar_label.font.bold = True
            grammar_label.font.color.rgb = RGBColor(180, 100, 0)
            grammar_para.add_run(grammar_notes)

        # 重点词汇
        if vocabulary:
            vocab_para = doc.add_paragraph()
            vocab_label = vocab_para.add_run("📝 重点词汇：")
            vocab_label.font.bold = True
            vocab_label.font.color.rgb = RGBColor(150, 0, 150)

            for vocab in vocabulary:
                word = vocab.get("word", "")
                meaning = vocab.get("meaning", "")
                usage = vocab.get("usage", vocab.get("example", ""))

                vocab_item = doc.add_paragraph(style='List Bullet')
                word_run = vocab_item.add_run(f"{word}")
                word_run.font.bold = True
                vocab_item.add_run(f" - {meaning}")
                if usage:
                    usage_run = vocab_item.add_run(f"\n   用法：{usage}")
                    usage_run.font.italic = True
                    usage_run.font.color.rgb = RGBColor(100, 100, 100)

        # 添加分隔线
        doc.add_paragraph("─" * 50)

    # 添加词汇汇总表
    all_vocab = []
    for entry in entries:
        for vocab in entry.get("vocabulary", []):
            if vocab not in all_vocab:
                all_vocab.append(vocab)

    if all_vocab:
        doc.add_heading('词汇汇总表', level=1)

        vocab_table = doc.add_table(rows=1, cols=3)
        vocab_table.style = 'Table Grid'

        # 表头
        header_cells = vocab_table.rows[0].cells
        header_cells[0].text = "词汇"
        header_cells[1].text = "含义"
        header_cells[2].text = "用法/例句"

        for cell in header_cells:
            run = cell.paragraphs[0].runs[0]
            run.font.bold = True

        # 添加词汇
        for vocab in all_vocab:
            row_cells = vocab_table.add_row().cells
            row_cells[0].text = vocab.get("word", "")
            row_cells[1].text = vocab.get("meaning", "")
            row_cells[2].text = vocab.get("usage", vocab.get("example", ""))

    # 保存文档
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"学习笔记_{timestamp}.docx"
    filepath = os.path.join(OUTPUT_DIR, filename)

    doc.save(filepath)

    print(f"  ✅ 文档已生成: {filename}")

    return filepath

if __name__ == "__main__":
    # 测试
    print("Word 文档生成模块测试")

    test_data = {
        "source_language": "English",
        "target_language": "中文",
        "entries": [
            {
                "original": "Hello, how are you today?",
                "translation": "你好，你今天怎么样？",
                "grammar_notes": "这是一个简单的问候句，使用 'How are you' 询问对方状况。",
                "vocabulary": [
                    {"word": "how are you", "meaning": "你好吗", "usage": "日常问候用语"}
                ]
            },
            {
                "original": "The weather is beautiful.",
                "translation": "天气很美。",
                "grammar_notes": "'The weather is + 形容词' 是描述天气的常用句型。",
                "vocabulary": [
                    {"word": "weather", "meaning": "天气", "usage": "The weather today is sunny."}
                ]
            }
        ]
    }

    result_path = generate_word_document(test_data, "中文")
    print(f"测试文档已生成: {result_path}")
