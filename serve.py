from flask import Flask, render_template, send_file
import os
import yaml
import glob
import datetime
from pathlib import Path

app = Flask(__name__)

# 读取配置
with open('config.yaml', 'r') as f:
    config = yaml.safe_load(f)

# 获取输出目录
output_dir = config['directories']['output']

@app.route('/')
def index():
    # 获取所有日报文件
    today = datetime.date.today()
    today_str = today.strftime("%Y-%m-%d")
    
    # 获取今日报告
    report_files = glob.glob(os.path.join(output_dir, f"daily_report_{today_str}.md"))
    
    # 获取所有当日 MD 内容
    md_files = glob.glob(os.path.join(output_dir, f"{today_str}*.md"))
    
    # 为每个文件准备数据
    daily_files = []
    for md_file in md_files:
        filename = os.path.basename(md_file)
        with open(md_file, 'r', encoding='utf-8') as f:
            content = f.read()
        daily_files.append({
            'filename': filename,
            'content': content[:300] + '...' if len(content) > 300 else content
        })
        
    return render_template('index.html', daily_files=daily_files, report=report_files[0] if report_files else None)

@app.route('/file/<filename>')
def get_file(filename):
    file_path = os.path.join(output_dir, filename)
    return send_file(file_path, as_attachment=True)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)