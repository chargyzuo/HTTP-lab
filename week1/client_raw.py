# client_raw.py
import socket


# 1. 手动构造HTTP请求（纯字节）
request = b"""GET /get HTTP/1.1\r
HOST: httpbin.org\r
User-Agent: MyHttpClient/1.0(macOS)\r
Accept: */*\r
Connection: close\r
\r
"""



print("正在发送请求...")
print(request.decode())   # 打印可读版本


# 2. 建立TCP连接
with socket.create_connection(('httpbin.org',80), timeout=80) as conn:
    conn.sendall(request)  #发送

    # 3. 循环接受完整响应
    response = b""
    while True:
        data = conn.recv(4096)
        if not data:
            break
        response += data

# 4. 打印响应
print("\n收到响应")
print(response.decode('utf-8', errors='ignore'))
