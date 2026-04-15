import os
import json
import time
import http.client
from urllib.parse import urlparse

def load_env():
    env_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
    env_vars = {}
    if os.path.exists(env_file):
        with open(env_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    key, value = line.split('=', 1)
                    env_vars[key.strip()] = value.strip().strip('"')
    return env_vars

def read_txt_file(file_path):
    print(f"尝试读取文件路径：{file_path}")
    if not os.path.exists(file_path):
        print(f"错误：文件不存在，请检查路径！")
        return None
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        print(f"文件读取成功，内容长度：{len(content)} 字符")
        return content
    except Exception as e:
        print(f"读取TXT文件出错：{str(e)}")
        return None

def main():
    env_vars = load_env()
    base_url = env_vars.get('BASE_URL', 'http://localhost:1234/v1')
    model = env_vars.get('MODEL', 'gpt-3.5-turbo')
    token = env_vars.get('TOKEN', '')
    temperature = float(env_vars.get('TEMPERATURE', 0.7))
    max_tokens = int(env_vars.get('MAX_TOKENS', 1000))
    
    if not token:
        print('Error: TOKEN not found in .env file')
        return
    
    # 文件路径（保持不变）
    txt_file_path = r"E:\AIclass\test.txt"
    txt_content = read_txt_file(txt_file_path)
    if not txt_content:
        print("错误：未读取到有效文件内容，程序终止")
        return

    # ====================== 核心修改：拼接提问 ======================
    # 让模型根据TXT内容，回答：我最喜爱的老师是谁
    prompt = f"""
请你仔细阅读下面的文档内容，然后准确回答问题：
问题：我最喜爱的老师是谁？

文档内容：
{txt_content}
"""
    
    parsed_url = urlparse(base_url)
    host = parsed_url.netloc
    path = parsed_url.path or '/'
    
    data = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": temperature,
        "max_tokens": max_tokens
    }
    
    start_time = time.time()
    
    try:
        conn = http.client.HTTPConnection(host, timeout=30)
        headers = {
            'Content-Type': 'application/json; charset=utf-8',
            'Authorization': f'Bearer {token}'
        }
        body = json.dumps(data, ensure_ascii=False).encode('utf-8')
        conn.request('POST', f"{path}/chat/completions", body, headers)
        response = conn.getresponse()
        response_data = response.read().decode('utf-8')
        conn.close()
        
        end_time = time.time()
        time_taken = end_time - start_time
        
        # JSON解析校验
        try:
            result = json.loads(response_data)
        except json.JSONDecodeError as e:
            print(f"JSON解析错误，返回内容：{response_data}")
            return
        
        if not isinstance(result, dict):
            print(f"错误：返回结果不是字典，内容：{result}")
            return
        
        # ====================== 修复报错：兼容LM Studio错误格式 ======================
        if 'error' in result:
            print(f"API错误: {result['error']}")
            return
        
        if 'choices' not in result or 'usage' not in result:
            print(f"错误：返回结果缺少必要字段，内容：{result}")
            return
        
        usage = result.get('usage', {})
        prompt_tokens = usage.get('prompt_tokens', 0)
        completion_tokens = usage.get('completion_tokens', 0)
        total_tokens = usage.get('total_tokens', 0)
        
        token_speed = total_tokens / time_taken if time_taken > 0 else 0
        
        print("\n✅ 模型回答：")
        print(result['choices'][0]['message']['content'])
        print("\n📊 统计信息：")
        print(f"Prompt tokens: {prompt_tokens}")
        print(f"Completion tokens: {completion_tokens}")
        print(f"Total tokens: {total_tokens}")
        print(f"Time taken: {time_taken:.2f} seconds")
        print(f"Token speed: {token_speed:.2f} tokens/second")
        
    except Exception as e:
        print(f"程序运行错误: {str(e)}")

if __name__ == "__main__":
    main()