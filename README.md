# AI智能体开发教学项目

## 项目结构

```
AIclass/
├── practice01/          # 练习目录1：基础LLM调用
│   └── llm_client.py    # LLM客户端代码
├── practice02/          # 练习目录2：交互式聊天
│   ├── chat_client.py   # 交互式聊天客户端代码
│   └── chat_client_with_tools.py   # 带工具调用的聊天客户端代码
├── practice03/          # 练习目录3：工具函数
│   └── tools.py         # 工具函数实现
├── venv/               # Python虚拟环境
├── .env                # 环境配置文件
├── .env.example        # 环境配置示例文件
├── .gitignore          # Git忽略文件
└── README.md           # 项目说明文档
```

## Python代码功能说明

### practice01/llm_client.py

这是一个基于Python标准HTTP库的LLM（大语言模型）客户端，用于与OpenAI兼容的API进行交互。

#### 主要功能：

1. **环境变量加载**：从项目根目录的`.env`文件中读取配置信息
2. **文件读取**：读取指定路径的TXT文件内容
3. **LLM API调用**：使用Python标准HTTP库向LLM API发送请求
4. **响应处理**：解析LLM的响应并提取有用信息
5. **性能统计**：计算token消耗、请求时间和token处理速度

#### 核心函数：

- **load_env()**：加载并解析`.env`文件中的环境变量
- **read_txt_file(file_path)**：读取指定路径的TXT文件内容
- **main()**：主函数，协调整个流程

#### 使用方法：

1. 复制`env.example`为`.env`并填写正确的配置信息
2. 确保`test.txt`文件存在于指定路径
3. 运行`python practice01/llm_client.py`

#### 配置说明：

- **BASE_URL**：LLM API的基础URL（默认为http://localhost:1234/v1）
- **MODEL**：使用的模型名称
- **TOKEN**：API访问令牌
- **TEMPERATURE**：生成文本的随机性（0.0-1.0）
- **MAX_TOKENS**：最大生成token数

## 环境设置

1. **Python环境**：Python 3.6+
2. **虚拟环境**：已初始化`venv`目录
3. **依赖**：仅使用Python标准库，无需额外安装依赖

## 运行示例

```bash
# 运行LLM客户端
python practice01/llm_client.py
```

运行后会输出：
- 模型的回答内容
- 统计信息（token消耗、时间、速度）

### practice02/chat_client.py

这是一个交互式聊天客户端，支持终端界面输入、流式输出和历史聊天记录管理。

#### 主要功能：

1. **终端交互**：支持在终端中输入聊天内容
2. **流式输出**：实时显示模型的回答，提供更好的用户体验
3. **历史记录**：自动将聊天记录添加到上下文中，实现连续对话
4. **信号处理**：支持按Ctrl+C退出程序
5. **错误处理**：包含完善的错误处理机制
6. **历史记录管理**：限制聊天历史长度，避免token超限

#### 核心函数：

- **load_env()**：加载并解析`.env`文件中的环境变量
- **signal_handler(sig, frame)**：处理Ctrl+C信号，优雅退出程序
- **process_streaming_response(response)**：处理流式响应，实时显示模型回答
- **main()**：主函数，实现聊天循环逻辑

#### 使用方法：

1. 复制`env.example`为`.env`并填写正确的配置信息
2. 运行`python practice02/chat_client.py`
3. 在终端中输入您的问题，按Enter发送
4. 查看模型的流式回答
5. 按Ctrl+C退出程序

### practice03/tools.py

这是一个工具函数库，实现了5个文件操作相关的功能。

#### 主要功能：

1. **list_files(directory)**：列出指定目录下的所有文件及其基本属性（大小、修改时间等）
2. **rename_file(directory, old_name, new_name)**：修改指定目录下的文件名称
3. **delete_file(directory, filename)**：删除指定目录下的文件
4. **create_file(directory, filename, content)**：在指定目录下创建新文件并写入内容
5. **read_file(directory, filename)**：读取指定目录下的文件内容
6. **curl(url)**：通过HTTP请求访问指定URL并返回网页内容

#### 使用方法：

```python
from practice03.tools import list_files, rename_file, delete_file, create_file, read_file

# 列出目录文件
print(list_files("e:\\AIclass"))

# 重命名文件
print(rename_file("e:\\AIclass", "old.txt", "new.txt"))

# 删除文件
print(delete_file("e:\\AIclass", "file.txt"))

# 创建文件
print(create_file("e:\\AIclass", "new_file.txt", "Hello, world!"))

# 读取文件
print(read_file("e:\AIclass", "file.txt"))

# 访问网页
print(curl("https://www.example.com"))
```

### practice02/chat_client_with_tools.py

这是一个带工具调用功能的交互式聊天客户端，基于chat_client.py扩展而来。

#### 主要功能：

1. **终端交互**：支持在终端中输入聊天内容
2. **工具调用**：能够使用practice03中的6个工具函数
3. **历史记录**：自动将聊天记录添加到上下文中，实现连续对话
4. **信号处理**：支持按Ctrl+C退出程序
5. **错误处理**：包含完善的错误处理机制
6. **历史记录管理**：限制聊天历史长度，避免token超限

#### 使用方法：

1. 复制`env.example`为`.env`并填写正确的配置信息
2. 运行`python practice02/chat_client_with_tools.py`
3. 在终端中输入需要工具执行的请求，例如：
   - "列出e:\AIclass目录下的文件"
   - "在e:\AIclass目录下创建一个test.txt文件，内容为'Hello World'"
   - "读取e:\AIclass目录下的test.txt文件内容"
   - "访问https://www.example.com并返回网页内容"
4. 查看模型的回答和工具执行结果
5. 按Ctrl+C退出程序

## 注意事项

- 确保`.env`文件中的配置信息正确
- 确保LLM API服务正在运行
- 对于本地LM Studio服务，使用HTTP协议而非HTTPS
- practice01需要确保`test.txt`文件存在且包含有效内容
- practice02支持连续对话，会自动管理聊天历史
- practice03中的工具函数需要相应的文件系统权限