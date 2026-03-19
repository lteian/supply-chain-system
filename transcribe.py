import os
import yaml
import requests
import datetime
import glob
from pathlib import Path

# 读取配置
with open('config.yaml', 'r') as f:
    config = yaml.safe_load(f)

# 获取API地址
api_host = config['api']['host']
api_port = config['api']['port']
api_url = f"http://{api_host}:{api_port}/transcribe"

# 获取录音目录
sound_dir = config['directories']['sound']
output_dir = config['directories']['output']

# 确保输出目录存在
Path(output_dir).mkdir(parents=True, exist_ok=True)

# 读取所有 MP3 文件
mp3_files = glob.glob(os.path.join(sound_dir, "*.mp3"))

# 为每个 MP3 调用 API
for mp3_file in mp3_files:
    try:
        # 发送文件到 API
        with open(mp3_file, 'rb') as f:
            response = requests.post(api_url, files={'file': f})
        
        if response.status_code == 200:
            # 成功结果
            result = response.json()
            
            # 构建输出文件路径
            filename = os.path.basename(mp3_file)
            base_name = os.path.splitext(filename)[0]
            output_file = os.path.join(output_dir, f"{base_name}.md")
            
            # 写入 MD 文件
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(result['text'])
            
            print(f"已成功转换: {filename} -> {output_file}")
        else:
            print(f"API 调用失败: {mp3_file} - 状态码: {response.status_code}")
            
    except Exception as e:
        print(f"处理失败: {mp3_file} - 错误: {str(e)}")