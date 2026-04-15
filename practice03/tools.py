import os
import time
import requests

# 1. 列出某个目录下有哪些文件（包括文件的基本属性，大小等信息）
def list_files(directory):
    """
    列出指定目录下的所有文件及其基本属性
    
    Args:
        directory: 要列出文件的目录路径
    
    Returns:
        包含文件信息的字符串
    """
    try:
        if not os.path.exists(directory):
            return f"错误：目录 '{directory}' 不存在"
        
        if not os.path.isdir(directory):
            return f"错误：'{directory}' 不是一个目录"
        
        files = []
        for filename in os.listdir(directory):
            file_path = os.path.join(directory, filename)
            if os.path.isfile(file_path):
                # 获取文件属性
                size = os.path.getsize(file_path)
                mtime = os.path.getmtime(file_path)
                mtime_str = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(mtime))
                files.append(f"文件名: {filename}, 大小: {size} 字节, 修改时间: {mtime_str}")
            elif os.path.isdir(file_path):
                files.append(f"[目录] {filename}")
        
        if not files:
            return f"目录 '{directory}' 为空"
        
        return "\n".join(files)
    except Exception as e:
        return f"错误：{str(e)}"

# 2. 修改某个目录下的某个文件的名字
def rename_file(directory, old_name, new_name):
    """
    修改指定目录下的文件名称
    
    Args:
        directory: 文件所在的目录路径
        old_name: 原文件名
        new_name: 新文件名
    
    Returns:
        操作结果的字符串
    """
    try:
        old_path = os.path.join(directory, old_name)
        new_path = os.path.join(directory, new_name)
        
        if not os.path.exists(old_path):
            return f"错误：文件 '{old_path}' 不存在"
        
        if os.path.exists(new_path):
            return f"错误：文件 '{new_path}' 已存在"
        
        os.rename(old_path, new_path)
        return f"成功：文件已从 '{old_name}' 重命名为 '{new_name}'"
    except Exception as e:
        return f"错误：{str(e)}"

# 3. 删除某个目录下的某个文件
def delete_file(directory, filename):
    """
    删除指定目录下的文件
    
    Args:
        directory: 文件所在的目录路径
        filename: 要删除的文件名
    
    Returns:
        操作结果的字符串
    """
    try:
        file_path = os.path.join(directory, filename)
        
        if not os.path.exists(file_path):
            return f"错误：文件 '{file_path}' 不存在"
        
        if not os.path.isfile(file_path):
            return f"错误：'{file_path}' 不是一个文件"
        
        os.remove(file_path)
        return f"成功：文件 '{filename}' 已删除"
    except Exception as e:
        return f"错误：{str(e)}"

# 4. 在某个目录下新建1个文件，并且写入内容
def create_file(directory, filename, content):
    """
    在指定目录下创建新文件并写入内容
    
    Args:
        directory: 要创建文件的目录路径
        filename: 要创建的文件名
        content: 要写入文件的内容
    
    Returns:
        操作结果的字符串
    """
    try:
        if not os.path.exists(directory):
            return f"错误：目录 '{directory}' 不存在"
        
        if not os.path.isdir(directory):
            return f"错误：'{directory}' 不是一个目录"
        
        file_path = os.path.join(directory, filename)
        if os.path.exists(file_path):
            return f"错误：文件 '{file_path}' 已存在"
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return f"成功：文件 '{filename}' 已创建并写入内容"
    except Exception as e:
        return f"错误：{str(e)}"

# 5. 读取某个目录下的某个文件的内容
def read_file(directory, filename):
    """
    读取指定目录下的文件内容
    
    Args:
        directory: 文件所在的目录路径
        filename: 要读取的文件名
    
    Returns:
        文件内容的字符串
    """
    try:
        file_path = os.path.join(directory, filename)
        
        if not os.path.exists(file_path):
            return f"错误：文件 '{file_path}' 不存在"
        
        if not os.path.isfile(file_path):
            return f"错误：'{file_path}' 不是一个文件"
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return content
    except Exception as e:
        return f"错误：{str(e)}"

# 测试函数
def test_tools():
    test_dir = "test_dir"
    test_file = "test.txt"
    test_content = "这是测试内容"
    
    # 创建测试目录
    if not os.path.exists(test_dir):
        os.makedirs(test_dir)
    
    print("=== 测试工具函数 ===")
    
    # 测试创建文件
    print("\n1. 测试创建文件:")
    result = create_file(test_dir, test_file, test_content)
    print(result)
    
    # 测试读取文件
    print("\n2. 测试读取文件:")
    result = read_file(test_dir, test_file)
    print(result)
    
    # 测试列出文件
    print("\n3. 测试列出文件:")
    result = list_files(test_dir)
    print(result)
    
    # 测试重命名文件
    print("\n4. 测试重命名文件:")
    new_file = "renamed_test.txt"
    result = rename_file(test_dir, test_file, new_file)
    print(result)
    
    # 测试列出文件
    print("\n5. 测试列出文件:")
    result = list_files(test_dir)
    print(result)
    
    # 测试删除文件
    print("\n6. 测试删除文件:")
    result = delete_file(test_dir, new_file)
    print(result)
    
    # 测试列出文件
    print("\n7. 测试列出文件:")
    result = list_files(test_dir)
    print(result)
    
    # 清理测试目录
    if os.path.exists(test_dir):
        os.rmdir(test_dir)
    
    print("\n=== 测试完成 ===")

# 6. 通过curl访问网页并返回网页内容
def curl(url):
    """
    通过HTTP请求访问指定URL并返回网页内容
    
    Args:
        url: 要访问的网页URL
    
    Returns:
        网页内容的字符串，或错误信息
    """
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()  # 检查请求是否成功
        return response.text
    except requests.exceptions.RequestException as e:
        return f"错误：{str(e)}"

if __name__ == "__main__":
    test_tools()