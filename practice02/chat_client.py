import os
import json
import time
import http.client
import sys
import signal
from urllib.parse import urlparse

# 全局变量：聊天历史记录
chat_history = []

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
    choices = []
    content = ""
    
    print("\n模型回答：")
    print("=" * 50)
    
    try:
        while True:
            chunk = response.read(1024)
            if not chunk:
                break
            response_data += chunk
            
            # 处理分块数据
            chunks = response_data.split(b'\n\n')
            for i, chunk in enumerate(chunks):
                if i == len(chunks) - 1:
                    # 最后一个块可能不完整，保留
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
    # 加载环境变量
    env_vars = load_env()
    base_url = env_vars.get('BASE_URL', 'http://localhost:1234/v1')
    model = env_vars.get('MODEL', 'gpt-3.5-turbo')
    token = env_vars.get('TOKEN', '')
    temperature = float(env_vars.get('TEMPERATURE', 0.7))
    max_tokens = int(env_vars.get('MAX_TOKENS', 1000))
    
    if not token:
        print('错误: .env文件中未找到TOKEN')
        return
    
    # 解析URL
    parsed_url = urlparse(base_url)
    host = parsed_url.netloc
    path = parsed_url.path or '/'
    
    # 注册信号处理
    signal.signal(signal.SIGINT, signal_handler)
    
    print("""===================================== 智能聊天助手 =====================================\n""")
    print("欢迎使用智能聊天助手！输入您的问题，按Enter发送。按Ctrl+C退出。\n")
    
    while True:
        try:
            # 获取用户输入
            user_input = input("用户: ")
            if not user_input.strip():
                continue
            
            # 添加用户消息到聊天历史
            chat_history.append({"role": "user", "content": user_input})
            
            # 准备请求数据
            data = {
                "model": model,
                "messages": chat_history,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "stream": True  # 启用流式输出
            }
            
            # 开始计时
            start_time = time.time()
            
            # 发送请求
            conn = http.client.HTTPConnection(host, timeout=60)
            headers = {
                'Content-Type': 'application/json; charset=utf-8',
                'Authorization': f'Bearer {token}'
            }
            body = json.dumps(data, ensure_ascii=False).encode('utf-8')
            conn.request('POST', f"{path}/chat/completions", body, headers)
            response = conn.getresponse()
            
            # 处理流式响应
            assistant_content, full_response = process_streaming_response(response)
            conn.close()
            
            # 计算时间
            end_time = time.time()
            time_taken = end_time - start_time
            
            # 提取token使用情况
            total_tokens = 0
            if 'usage' in full_response:
                usage = full_response['usage']
                total_tokens = usage.get('total_tokens', 0)
                prompt_tokens = usage.get('prompt_tokens', 0)
                completion_tokens = usage.get('completion_tokens', 0)
                
                # 计算token速度
                token_speed = total_tokens / time_taken if time_taken > 0 else 0
                
                print("\n📊 统计信息：")
                print(f"Prompt tokens: {prompt_tokens}")
                print(f"Completion tokens: {completion_tokens}")
                print(f"Total tokens: {total_tokens}")
                print(f"Time taken: {time_taken:.2f} seconds")
                print(f"Token speed: {token_speed:.2f} tokens/second")
            
            # 添加助手回复到聊天历史
            chat_history.append({"role": "assistant", "content": assistant_content})
            
            # 限制聊天历史长度，避免token超限
            if len(chat_history) > 10:
                # 保留最近的10条消息
                chat_history = chat_history[-10:]
            
            print()
            
        except Exception as e:
            print(f"\n程序运行错误: {str(e)}")
            print()

if __name__ == "__main__":
    main()