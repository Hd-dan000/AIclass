import os
import json
import time
import http.client
import sys
import signal
from urllib.parse import urlparse

# 加载环境变量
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

# 处理Ctrl+C信号
def signal_handler(sig, frame):
    print("\n感谢使用，再见！")
    sys.exit(0)

# 流式处理响应
def process_streaming_response(response):
    response_data = b''
    full_response = {}
    content = ""
    
    print("\n模型回答：")
    print("=" * 50)
    
    try:
        while True:
            chunk = response.read(1024)
            if not chunk:
                break
            response_data += chunk
            
            chunks = response_data.split(b'\n\n')
            for i, chunk in enumerate(chunks):
                if i == len(chunks) - 1:
                    response_data = chunk
                    continue
                
                if chunk.startswith(b'data: '):
                    chunk_data = chunk[6:].strip()
                    if chunk_data == b'[DONE]':
                        break
                    
                    try:
                        json_data = json.loads(chunk_data.decode('utf-8'))
                        if 'choices' in json_data:
                            choice = json_data['choices'][0]
                            if 'delta' in choice:
                                delta = choice['delta']
                                if 'content' in delta:
                                    print(delta['content'], end='', flush=True)
                                    content += delta['content']
                            if 'finish_reason' in choice and choice['finish_reason'] is not None:
                                full_response = json_data
                    except json.JSONDecodeError:
                        pass
    except Exception as e:
        print(f"\n处理流式响应时出错: {str(e)}")
    
    print("\n" + "=" * 50)
    return content, full_response

# 主聊天循环
def main():
    # 【关键】一开始就定义，不搞任何动态判断
    chat_history = []

    env_vars = load_env()
    base_url = env_vars.get('BASE_URL', 'http://localhost:1234/v1')
    model = env_vars.get('MODEL', 'gpt-3.5-turbo')
    token = env_vars.get('TOKEN', '')
    temperature = float(env_vars.get('TEMPERATURE', 0.7))
    max_tokens = int(env_vars.get('MAX_TOKENS', 1000))
    
    if not token:
        print('错误: .env文件中未找到TOKEN')
        return
    
    parsed_url = urlparse(base_url)
    host = parsed_url.netloc
    path = parsed_url.path or '/'
    
    signal.signal(signal.SIGINT, signal_handler)
    
    print("""===================================== 智能聊天助手 =====================================\n""")
    print("欢迎使用智能聊天助手！输入您的问题，按Enter发送。按Ctrl+C退出。\n")
    
    while True:
        try:
            user_input = input("用户: ")
            if not user_input.strip():
                continue
            
            chat_history.append({"role": "user", "content": user_input})
            
            data = {
                "model": model,
                "messages": chat_history,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "stream": True
            }
            
            start_time = time.time()
            
            conn = http.client.HTTPConnection(host, timeout=60)
            headers = {
                'Content-Type': 'application/json; charset=utf-8',
                'Authorization': f'Bearer {token}'
            }
            body = json.dumps(data, ensure_ascii=False).encode('utf-8')
            conn.request('POST', f"{path}/chat/completions", body, headers)
            response = conn.getresponse()
            
            assistant_content, full_response = process_streaming_response(response)
            conn.close()
            
            end_time = time.time()
            time_taken = end_time - start_time
            
            total_tokens = 0
            if 'usage' in full_response:
                usage = full_response['usage']
                total_tokens = usage.get('total_tokens', 0)
                prompt_tokens = usage.get('prompt_tokens', 0)
                completion_tokens = usage.get('completion_tokens', 0)
                token_speed = total_tokens / time_taken if time_taken > 0 else 0
                
                print("\n📊 统计信息：")
                print(f"Prompt tokens: {prompt_tokens}")
                print(f"Completion tokens: {completion_tokens}")
                print(f"Total tokens: {total_tokens}")
                print(f"Time taken: {time_taken:.2f} seconds")
                print(f"Token speed: {token_speed:.2f} tokens/second")
            
            chat_history.append({"role": "assistant", "content": assistant_content})
            
            if len(chat_history) > 10:
                chat_history = chat_history[-10:]
            
            print()
            
        except Exception as e:
            print(f"\n程序运行错误: {str(e)}")
            print()

if __name__ == "__main__":
    main()