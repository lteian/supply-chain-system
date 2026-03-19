import os
import yaml
import glob
import datetime
from pathlib import Path
from collections import Counter

# 读取配置
with open('config.yaml', 'r') as f:
    config = yaml.safe_load(f)

# 获取录音目录和输出目录
sound_dir = config['directories']['sound']
output_dir = config['directories']['output']

# 获取今天的日期
today = datetime.date.today()
today_str = today.strftime("%Y-%m-%d")

# 获取今日所有 MD 文件
md_files = glob.glob(os.path.join(output_dir, f"{today_str}*.md"))

# 统计关键词
keywords = []
all_text = ""
for md_file in md_files:
    with open(md_file, 'r', encoding='utf-8') as f:
        content = f.read()
        all_text += content + " "

# 简单关键词分析（仅当有多行）
if all_text.strip():
    words = all_text.split()
    # 这里可以使用更复杂的 NLP 分析，为了简单起见，使用基本统计
    word_count = Counter(words)
    most_common = word_count.most_common(10)  # 前10个高频词
    
    # 简单总结
    summary = f"今日电话录音分析报告\n\n"
    summary += f"总文件数: {len(md_files)}\n"
    summary += f"高频词: {', '.join([word for word, count in most_common])}\n\n"
    summary += f"原始文本摘要:\n{all_text[:500]}...\n\n"
    
    # 生成报告文件
    report_file = os.path.join(output_dir, f"daily_report_{today_str}.md")
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(summary)
    
    print(f"已生成日报: {report_file}")
else:
    print("没有可用的录音转写文本，无法生成报告")
