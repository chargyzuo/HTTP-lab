# week2/server_methods.py
from http.server import BaseHTTPRequestHandler, HTTPServer
import json

class RESTHandler(BaseHTTPRequestHandler):
    # 模拟数据库
    users = [{"id":1, "name": "Alice"}]

    def do_GET(self):
        print(f"调试路径是：{self.path}")
        if self.path == '/users':
            self.send_json(200, self.users)
        elif self.path.startswith('/users/'):
            user_id = int(self.path.split('/')[-1])
            user = next((u for u in self.users if u["id"] == user_id), None)
            if user:
                self.send_json(200, user)
            else:
                self.send_error(404, "user not found")
        else:
            self.send_error(404, "Not Found")

    def do_POST(self):
        if self.path == '/users':
            length = int(self.headers['Content-Length'])
            data = self.rfile.read(length).decode()
            try:
                new_user = json.loads(data)
                new_user["id"] = len(self.users) + 1
                self.users.append(new_user)
                self.send_json(201, new_user)
            except:
                self.send_error(400, "Invalid JSON")
        else:
            self.send_error(405)

    def do_PUT(self):
        if self.path.startswith('/users/'):
            user_id = int(self.path.split('/')[-1])
            length = int(self.headers.get('Content-Length', 0))
            data = self.rfile.read(length).decode()
            try:
                updates = json.loads(data)
                user = next((u for u in self.users if u["id"] == user_id), None)
                if user:
                    user.update(updates)
                    self.send_json(200,user)
                else:
                    self.send_error(404)
            except:
                self.send_error(400)
        else:
            self.send_error(405)


    def do_DELETE(self):
        if self.path.startswith('/users/'):
            user_id = int(self.path.split('/')[-1])
            user = next((u for u in self.users if u["id"] == user_id), None)
            if user:
                self.users.remove(user)
                self.send_response(204)
                self.end_headers()
            else:
                self.send_error(404)
        else:
            self.send_error(405)
    def do_HEAD(self):
        self.do_GET()     # HEAD 与GET 响应头相同，无body
        self.wfile.write(b"")   # 不写body

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Allow', 'GET, POST, PUT, DELETE, HEAD, OPTIONS')
        self.send_header('Content-Length', '0')
        self.end_headers()
    
    def do_PATCH(self): self.send_error(405)
    def do_TRACE(self): self.send_error(405)
    
    def send_json(self, code, data):
        payload = json.dumps(data).encode()
        self.send_response(code)
        self.send_header('Content-Length', str(len(payload)))
        self.end_headers()
        if code != 204:
            self.wfile.write(payload)

# 启动服务器
if __name__ == '__main__':
    server = HTTPServer(('127.0.0.1', 8000),RESTHandler)
    print("REST API 服务器运行中：http://localhost:8000")
    print("按 Ctrl+C 停止")
    server.serve_forever()

