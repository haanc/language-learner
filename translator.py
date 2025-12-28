#!/usr/bin/env python3
"""
翻译与标注模块 (优化版)
功能：使用 GPT 进行翻译，并作为语言大师标注语法和生词
优化：智能合并段落 + 大批次处理 + 并行调用 + 重试机制
"""

import os
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from openai import AzureOpenAI

# ===== 优化配置 =====
MERGE_THRESHOLD = 50      # 字符数少于此值则尝试合并
MERGE_MAX_LENGTH = 200    # 合并后最大长度
BATCH_SIZE = 40           # 每批段落数
MAX_WORKERS = 3           # 并行线程数
RETRY_ATTEMPTS = 2        # 失败重试次数
RETRY_DELAY = 2           # 重试延迟(秒)


def get_client():
    """创建 Azure OpenAI 客户端"""
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    api_key = os.getenv("AZURE_OPENAI_KEY")
    deployment = os.getenv("AZURE_GPT_DEPLOYMENT", "gpt-5.2-chat")

    if not endpoint or not api_key:
        raise ValueError("请设置 AZURE_OPENAI_ENDPOINT 和 AZURE_OPENAI_KEY 环境变量")

    client = AzureOpenAI(
        azure_endpoint=endpoint,
        api_key=api_key,
        api_version="2024-06-01"
    )

    return client, deployment


LANGUAGE_NAMES = {
    "zh": "中文",
    "en": "English",
    "ja": "日本語",
    "ko": "한국어",
    "es": "Español",
    "fr": "Français",
    "de": "Deutsch",
}


def merge_short_segments(segments: list) -> list:
    """
    智能合并短段落
    - 将相邻的短段落合并成完整句子
    - 基于标点符号和长度判断是否合并
    """
    if not segments:
        return segments

    merged = []
    current_text = ""

    for seg in segments:
        text = seg.get("text", "").strip()
        if not text:
            continue

        # 判断是否应该合并
        if current_text:
            combined_length = len(current_text) + len(text) + 1

            # 条件：当前累积文本较短，且合并后不超过最大长度
            if len(current_text) < MERGE_THRESHOLD and combined_length <= MERGE_MAX_LENGTH:
                # 检查上一段是否以句末标点结束
                if not current_text[-1] in '.!?。！？':
                    current_text += " " + text
                    continue

        # 不合并：保存当前累积的文本，开始新段落
        if current_text:
            merged.append({"text": current_text})
        current_text = text

    # 保存最后一段
    if current_text:
        merged.append({"text": current_text})

    return merged


def process_batch_with_retry(client, deployment, system_prompt, batch, batch_index, total_batches):
    """
    处理单个批次，带重试机制
    """
    batch_text = "\n".join([f"{j+1}. {text}" for j, text in enumerate(batch)])
    user_message = f"请翻译并标注以下句子：\n\n{batch_text}"

    for attempt in range(RETRY_ATTEMPTS + 1):
        try:
            response = client.chat.completions.create(
                model=deployment,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                response_format={"type": "json_object"},
                timeout=120  # 2分钟超时
            )

            # 解析响应
            if hasattr(response, 'choices') and response.choices:
                content = response.choices[0].message.content
            elif isinstance(response, str):
                content = response
            else:
                content = str(response)

            result = json.loads(content)
            entries = result.get("entries", [])

            print(f"  ✓ 批次 {batch_index}/{total_batches} 完成 ({len(entries)} 条)")
            return entries

        except json.JSONDecodeError as e:
            print(f"  ⚠️ 批次 {batch_index} JSON 解析错误: {e}")
            if attempt < RETRY_ATTEMPTS:
                print(f"    重试 {attempt + 1}/{RETRY_ATTEMPTS}...")
                time.sleep(RETRY_DELAY)
            else:
                # 最终失败，返回占位结果
                return [{"original": t, "translation": "[解析失败]", "grammar_notes": "", "vocabulary": []} for t in batch]

        except Exception as e:
            error_msg = str(e)
            print(f"  ⚠️ 批次 {batch_index} 错误: {error_msg[:100]}")

            # 检查是否是速率限制
            if "429" in error_msg or "rate" in error_msg.lower():
                wait_time = RETRY_DELAY * (attempt + 1) * 2  # 指数退避
                print(f"    速率限制，等待 {wait_time} 秒...")
                time.sleep(wait_time)
            elif attempt < RETRY_ATTEMPTS:
                print(f"    重试 {attempt + 1}/{RETRY_ATTEMPTS}...")
                time.sleep(RETRY_DELAY)
            else:
                # 最终失败
                return [{"original": t, "translation": "[翻译失败]", "grammar_notes": "", "vocabulary": []} for t in batch]

    return []


def translate_and_annotate(transcript: dict, target_lang: str, progress_callback=None) -> dict:
    """
    翻译并标注文本 (优化版)

    参数:
        transcript: 语音识别结果 {"text": str, "segments": list, "language": str}
        target_lang: 目标语言代码 (zh, en, ja, etc.)
        progress_callback: 可选的进度回调函数 (current, total)

    返回:
        dict: {
            "source_language": 原文语言,
            "target_language": 目标语言,
            "entries": [...]
        }
    """
    try:
        client, deployment = get_client()

        source_lang = transcript.get("language", "unknown")
        segments = transcript.get("segments", [])

        if not segments:
            # 如果没有分段，将整个文本分成句子
            import re
            text = transcript.get("text", "")
            sentences = re.split(r'(?<=[.!?。！？])\s*', text)
            segments = [{"text": s.strip()} for s in sentences if s.strip()]

        original_count = len(segments)
        print(f"  📊 原始段落数: {original_count}")

        # 步骤1: 智能合并短段落
        merged_segments = merge_short_segments(segments)
        merged_count = len(merged_segments)

        if merged_count < original_count:
            print(f"  🔗 合并后段落数: {merged_count} (减少 {original_count - merged_count} 个)")

        # 构建提示词
        target_lang_name = LANGUAGE_NAMES.get(target_lang, target_lang)
        source_lang_name = LANGUAGE_NAMES.get(source_lang, source_lang)

        system_prompt = f"""你是一位精通多国语言的语言大师和老师。你的任务是：

1. 将以下文本从 {source_lang_name} 翻译成 {target_lang_name}
2. 对每个句子进行详细的语言学习标注

对于每个句子，请提供：
- 精确的翻译
- 语法要点：解释句子中重要的语法结构
- 重点词汇：标注生词或重要词汇，给出含义和用法

请以 JSON 格式返回，格式如下：
{{
    "entries": [
        {{
            "original": "原文句子",
            "translation": "翻译后的句子",
            "grammar_notes": "语法要点说明",
            "vocabulary": [
                {{"word": "生词", "meaning": "含义", "usage": "用法说明"}}
            ]
        }}
    ]
}}

重要提示：
- 只返回 JSON，不要有其他文字
- vocabulary 只标注对语言学习者有价值的词汇（不常见的词、专业术语、习语等）
- 如果句子很简单，vocabulary 可以为空数组
- grammar_notes 要简洁明了，突出重点
- 保持输出条目数与输入句子数一致"""

        # 准备要翻译的文本
        texts_to_translate = [seg.get("text", "") for seg in merged_segments if seg.get("text")]

        # 步骤2: 分批
        batches = []
        for i in range(0, len(texts_to_translate), BATCH_SIZE):
            batches.append(texts_to_translate[i:i + BATCH_SIZE])

        total_batches = len(batches)
        print(f"  📦 分为 {total_batches} 个批次 (每批最多 {BATCH_SIZE} 段)")
        print(f"  🚀 使用 {MAX_WORKERS} 个并行线程处理")

        # 步骤3: 并行处理
        all_entries = [None] * total_batches  # 保持顺序
        completed = 0

        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            # 提交所有任务
            future_to_index = {
                executor.submit(
                    process_batch_with_retry,
                    client, deployment, system_prompt,
                    batch, i + 1, total_batches
                ): i
                for i, batch in enumerate(batches)
            }

            # 收集结果
            for future in as_completed(future_to_index):
                index = future_to_index[future]
                try:
                    entries = future.result()
                    all_entries[index] = entries
                    completed += 1

                    if progress_callback:
                        progress_callback(completed, total_batches)

                except Exception as e:
                    print(f"  ❌ 批次 {index + 1} 异常: {e}")
                    # 填充失败占位
                    all_entries[index] = [
                        {"original": t, "translation": "[处理失败]", "grammar_notes": "", "vocabulary": []}
                        for t in batches[index]
                    ]

        # 合并所有结果
        final_entries = []
        for batch_entries in all_entries:
            if batch_entries:
                final_entries.extend(batch_entries)

        result = {
            "source_language": source_lang_name,
            "target_language": target_lang_name,
            "entries": final_entries
        }

        print(f"  ✅ 翻译标注完成")
        print(f"  📊 共处理 {len(final_entries)} 个条目")

        return result

    except Exception as e:
        print(f"  ❌ 翻译标注失败: {e}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    # 测试
    print("翻译标注模块测试 (优化版)")
    print("=" * 50)

    # 模拟大量短段落
    test_transcript = {
        "text": "Hello. How are you? I am fine. Thank you. The weather is nice today. Let's go for a walk.",
        "language": "en",
        "segments": [
            {"text": "Hello."},
            {"text": "How are you?"},
            {"text": "I am fine."},
            {"text": "Thank you."},
            {"text": "The weather is nice today."},
            {"text": "Let's go for a walk."},
        ]
    }

    print(f"\n测试数据: {len(test_transcript['segments'])} 个段落")

    # 测试合并
    merged = merge_short_segments(test_transcript['segments'])
    print(f"合并后: {len(merged)} 个段落")
    for seg in merged:
        print(f"  - {seg['text']}")

    print("\n开始翻译测试...")
    result = translate_and_annotate(test_transcript, "zh")

    if result:
        print("\n--- 结果 ---")
        print(json.dumps(result, ensure_ascii=False, indent=2))
