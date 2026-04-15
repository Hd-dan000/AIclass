import os
import json
import time
import http.client
import sys
import signal
from urllib.parse import urlparse

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入工具函数
from practice03.tools import list_files, rename_file, delete_file, create_file, read_file, curl

# 主聊天循环
def main():
    # 初始化聊天历史记录
    chat_history = []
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
    is_https = parsed_url.scheme == 'https'
    
    # 注册信号处理
    signal.signal(signal.SIGINT, signal_handler)
    
    print("""===================================== 智能聊天助手（带工具调用） =====================================\n""")
    print("欢迎使用智能聊天助手！输入您的问题，按Enter发送。按Ctrl+C退出。\n")
    
    while True:
        try:
            # 确保chat_history始终是有效的列表
            if 'chat_history' not in locals() or chat_history is None:
                chat_history = []
            
            # 获取用户输入
            user_input = input("用户: ")
            if not user_input.strip():
                continue
            
            # 添加用户消息到聊天历史
            chat_history.append({"role": "user", "content": user_input})
            
            # 构建系统提示词，包含工具信息
            system_prompt = {
                "role": "system",
                "content": "你是一个智能助手，能够使用以下工具来帮助用户：\n\n" +
                "1. list_files(directory) - 列出指定目录下的所有文件及其基本属性（大小、修改时间等）\n" +
                "2. rename_file(directory, old_name, new_name) - 修改指定目录下的文件名称\n" +
                "3. delete_file(directory, filename) - 删除指定目录下的文件\n" +
                "4. create_file(directory, filename, content) - 在指定目录下创建新文件并写入内容\n" +
                "5. read_file(directory, filename) - 读取指定目录下的文件内容\n" +
                "6. curl(url) - 通过HTTP请求访问指定URL并返回网页内容\n\n" +
                "当用户的请求需要使用这些工具时，请以JSON格式输出工具调用请求，格式如下：\n" +
                "{\"tool_call\": {\"function\": \"工具名称\", \"args\": {\"参数1\": \"值1\", \"参数2\": \"值2\"}}}\n\n" +
                "例如：\n" +
                "{\"tool_call\": {\"function\": \"list_files\", \"args\": {\"directory\": \"e:\\AIclass\"}}}\n" +
                "{\"tool_call\": {\"function\": \"curl\", \"args\": {\"url\": \"https://www.example.com\"}}}\n\n" +
                "当你收到工具执行的结果后，请将结果用自然语言总结给用户。"
            }
            
            # 准备请求数据
            data = {
                "model": model,
                "messages": [system_prompt] + chat_history,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "stream": False  # 工具调用暂时不使用流式输出
            }
            
            # 开始计时
            start_time = time.time()
            
            # 发送请求
            if is_https:
                conn = http.client.HTTPSConnection(host, timeout=60)
            else:
                conn = http.client.HTTPConnection(host, timeout=60)
            headers = {
                'Content-Type': 'application/json; charset=utf-8',
                'Authorization': f'Bearer {token}'
            }
            body = json.dumps(data, ensure_ascii=False).encode('utf-8')
            conn.request('POST', f"{path}/chat/completions", body, headers)
            response = conn.getresponse()
            response_data = response.read().decode('utf-8')
            conn.close()
            
            # 计算时间
            end_time = time.time()
            time_taken = end_time - start_time
            
            # 解析响应
            try:
                result = json.loads(response_data)
            except json.JSONDecodeError as e:
                print(f"JSON解析错误，返回内容：{response_data}")
                continue
            
            if not isinstance(result, dict):
                print(f"错误：返回结果不是字典，内容：{result}")
                continue
            
            if 'error' in result:
                print(f"API错误: {result['error']}")
                continue
            
            if 'choices' not in result:
                print(f"错误：返回结果缺少必要字段，内容：{result}")
                continue
            
            # 获取模型回答
            assistant_message = result['choices'][0]['message']['content']
            
            # 检查是否是工具调用请求
            if assistant_message and assistant_message.strip().startswith('{"tool_call":'):
                try:
                    tool_call = json.loads(assistant_message.strip())
                    if 'tool_call' in tool_call:
                        tool_info = tool_call['tool_call']
                        function_name = tool_info.get('function')
                        args = tool_info.get('args', {})
                        
                        print("\n模型请求调用工具：")
                        print(f"函数：{function_name}")
                        print(f"参数：{args}")
                        
                        # 执行工具
                        tool_result = execute_tool(function_name, args)
                        
                        print("\n工具执行结果：")
                        print(tool_result)
                        
                        # 将工具执行结果添加到聊天历史
                        chat_history.append({"role": "assistant", "content": assistant_message})
                        chat_history.append({"role": "user", "content": f"工具执行结果：{tool_result}"})
                        
                        # 再次发送请求，让模型总结结果
                        data = {
                            "model": model,
                            "messages": [system_prompt] + chat_history,
                            "temperature": temperature,
                            "max_tokens": max_tokens,
                            "stream": False
                        }
                        
                        if is_https:
                            conn = http.client.HTTPSConnection(host, timeout=60)
                        else:
                            conn = http.client.HTTPConnection(host, timeout=60)
                        body = json.dumps(data, ensure_ascii=False).encode('utf-8')
                        conn.request('POST', f"{path}/chat/completions", body, headers)
                        response = conn.getresponse()
                        response_data = response.read().decode('utf-8')
                        conn.close()
                        
                        # 解析响应
                        try:
                            result = json.loads(response_data)
                            if 'choices' in result:
                                assistant_summary = result['choices'][0]['message']['content']
                                print("\n模型总结：")
                                print(assistant_summary)
                                chat_history.append({"role": "assistant", "content": assistant_summary})
                        except json.JSONDecodeError:
                            print("JSON解析错误，无法处理模型总结")
                except json.JSONDecodeError:
                    print("模型输出的工具调用格式不正确")
                    chat_history.append({"role": "assistant", "content": assistant_message})
            else:
                # 普通回答
                print("\n模型回答：")
                print("=" * 50)
                print(assistant_message)
                print("=" * 50)
                chat_history.append({"role": "assistant", "content": assistant_message})
            
            # 提取token使用情况
            if 'usage' in result:
                usage = result['usage']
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
            
            # 限制聊天历史长度，避免token超限
            if len(chat_history) > 10:
                # 保留最近的10条消息
                chat_history = chat_history[-10:]
            
            print()
            
        except Exception as e:
            print(f"\n程序运行错误: {str(e)}")
            # 确保异常后chat_history仍然有效
            if 'chat_history' not in locals() or chat_history is None:
                chat_history = []
            print()

# 执行工具函数
def execute_tool(function_name, args):
    """
    执行指定的工具函数
    
    Args:
        function_name: 工具函数名称
        args: 工具函数参数
    
    Returns:
        工具执行结果
    """
    try:
        if function_name == "list_files":
            directory = args.get("directory")
            if not directory:
                return "错误：缺少directory参数"
            return list_files(directory)
        elif function_name == "rename_file":
            directory = args.get("directory")
            old_name = args.get("old_name")
            new_name = args.get("new_name")
            if not directory or not old_name or not new_name:
                return "错误：缺少必要参数"
            return rename_file(directory, old_name, new_name)
        elif function_name == "delete_file":
            directory = args.get("directory")
            filename = args.get("filename")
            if not directory or not filename:
                return "错误：缺少必要参数"
            return delete_file(directory, filename)
        elif function_name == "create_file":
            directory = args.get("directory")
            filename = args.get("filename")
            content = args.get("content", "")
            if not directory or not filename:
                return "错误：缺少必要参数"
            return create_file(directory, filename, content)
        elif function_name == "read_file":
            directory = args.get("directory")
            filename = args.get("filename")
            if not directory or not filename:
                return "错误：缺少必要参数"
            return read_file(directory, filename)
        elif function_name == "curl":
            url = args.get("url")
            if not url:
                return "错误：缺少url参数"
            return curl(url)
        else:
            return f"错误：未知工具函数 '{function_name}'"
    except Exception as e:
        return f"错误：执行工具时出错 - {str(e)}"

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

if __name__ == "__main__":
    main()