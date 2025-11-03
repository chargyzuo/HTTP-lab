# week3/server_headers.py
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import hashlib
import time
import secrets

class ProdHandler(BaseHTTPRequestHandler):
    # 模拟用户数据库
    users = [
        {"id": 1, "name": "Alice", "password": "alice123"},
        {"id": 2, "name": "Bob", "password": "bob456"}

]
    sessions = {}  # {session_id: user_id}
    etags = {}     #{path:etag}

    def do_POST(self):
        if self.path == '/login':
            self._handle_login()
        elif self.path == '/users':
            self._auth_required(self._create_user)
        else:
            self.send_error(404)

    def do_GET(self):
        if self.path == '/profile':
            self._auth_required(self._get_profile)
        elif self.path == '/static/data.json':
            self._handle_static_with_cache()
        else:
            self.send_error(404)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin','*')
        self.send_header('Access-Control-Allow-Methods','GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization, Cookie')
        self.end_headers()

#=====重写错误响应=========
    def send_error(self, code, message=None):
        # 自定义错误响应，统一加 CORS
        self.send_response(code)
        self.send_header('Content-Type', 'text/html;charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')  # 允许所有来源
        self.end_headers()
        
        # 生成错误页面
        error_html = f"""
        <!DOCTYPE HTML>
        <html>
            <body>
                <h1>Error {code}</h1>
                <p>{message or "Unknown error"}</p>
            </body>
        </html>
        """
        self.wfile.write(error_html.encode('utf-8'))


    #=========登录&Cookie=============
    def _handle_login(self):
        # 1. 安全获取 Content-Length
        content_length = self.headers.get('Content-Length')
        if not content_length:
            self.send_error(400, "Missing Content-Length")
            return
        try:
            length = int(content_length)
        except ValueError:
            self.send_error(400, "Invalid Content-Length")
            return

        # 2. 读取 body
        if length > 0:
            data = self.rfile.read(length).decode('utf-8')
        else:
            data = ""

        # 3. 解析 JSON
        try:
            creds = json.loads(data) if data else {}
        except json.JSONDecodeError as e:
            print(f"JSON 解析错误: {e}")
            self.send_error(400, "Invalid JSON")
            return

        # 4. 验证用户
        user = next((u for u in self.users if u["name"] == creds.get("name") and u["password"] == creds.get("password")), None)
        if user:
            session_id = secrets.token_hex(16)
            self.sessions[session_id] = user["id"]
            self.send_response(200)
            self.send_header('Set-Cookie', f'session_id={session_id}; Path=/; HttpOnly; Max-Age=3600')
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"msg": "Login success", "user": user["name"]}).encode())
        else:
            self.send_error(401, "Invalid credentials")

    def _auth_required(self, handler_func):
        cookie = self.headers.get('Cookie', '')
        session_id = None
        for part in cookie.split(';'):
            if 'session_id=' in part:
                session_id = part.split('=')[1].strip()
        if session_id and session_id in self.sessions:
            handler_func()
        else:
            self.send_error(401, "Login required")

    def _get_profile(self):
        user_id = self.sessions[self._get_session_id()] 
        user = next(u for u in self.users if u["id"] == user_id)
        self.send_json(200, {"name":user["name"], "msg": "Welcome!"})

    def _get_session_id(self):
        cookie = self.headers.get('Cookie', '')
        for part in cookie.split(';'):
            if 'session_id=' in part:
                return part.split('=')[1].strip()

    #===============缓存&ETag=======================
    def _handle_static_with_cache(self):
        data = {"time": time.time(), 'msg': "This is cached data"}
        payload = json.dumps(data).encode()
        etag = hashlib.md5(payload).hexdigest()
        self.etags['/static/data.json'] = etag

        client_etag = self.headers.get('If-None-Match')
        if client_etag == etag:
            self.send_response(304)
            self.end_headers()
            return


        self.send_response(200)
        self.send_header('Cache-Control', 'public, max-age=60')
        self.send_header('ETag', etag)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(payload)


    #==================CORS 跨域======================
    def send_json(self, code, data):
        payload = json.dumps(data).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')    #允许所有来源
        self.end_headers()
        if code != 204:
            self.wfile.write(payload)


# 启动服务器
if __name__ == '__main__':
    server = HTTPServer(('127.0.0.1', 8000), ProdHandler)
    print("生产级 API 服务器运行中：http://localhost:8000")
    print("功能：登录（cookie）、缓存（ETag）、跨域（CORS）")
    server.serve_forever()

