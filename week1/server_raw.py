# server_raw.py
import socket

# 1. 构造响应报文
response = b"""HTTP/1.1 200 OK\r
Content-Type:text/plain; charset=utf-8\r
Content-Length: 13\r
Connection: close\r
\r
Hello, World!\r\n"""

# 2. 创建服务器 socket
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(('127.0.0.1',8000))
server.listen(1)

print("服务器启动：http://localhost:8000")
print("按 Ctrl+C 停止")

try:
    # 3. 接受连接
    conn, addr = server.accept()
    with conn:
        print(f"客户端连接：{addr}")
        

        # 4. 接受请求
        request_data = conn.recv(1024)
        print("收到请求：")
        print(request_data.decode('utf-8', errors='ignore'))

        # 5.发送响应
        conn.sendall(response)
        print("响应已发送")
finally:
    server.close()
