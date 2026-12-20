#!/usr/bin/env python3
# ==============================================================================
# Script Name: bunq_mock_server.py
# Description: Lightweight local mock server for bunq Sandbox API & OAuth
# ==============================================================================

import http.server
import json
import urllib.parse

PORT = 8080

class BunqMockHandler(http.server.BaseHTTPRequestHandler):
    def _send_json(self, status_code, data):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))

    def do_POST(self):
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode('utf-8') if content_length > 0 else ""

        print(f"[MockServer] POST {path} | Body: {body}")

        if path == "/v1/sandbox-user-person":
            response_data = {
                "Response": [
                    {"Id": {"id": 12345}},
                    {"ApiKey": {"api_key": "sandbox-key-mock-abc123xyz"}},
                    {"UserPerson": {
                        "id": 12345,
                        "public_nick_name": "MockSandboxUser",
                        "first_name": "John",
                        "last_name": "Doe",
                        "email": "sandbox@bunq.mock"
                    }}
                ]
            }
            self._send_json(200, response_data)

        elif "/oauth-client" in path and not "callback-url" in path:
            response_data = {
                "Response": [
                    {"Id": {"id": 98765}},
                    {"OAuthClient": {
                        "id": 98765,
                        "client_id": "mock_client_id_xyz999",
                        "client_secret": "mock_client_secret_abc111",
                        "status": "ACTIVE",
                        "display_name": "SandboxApp"
                    }}
                ]
            }
            self._send_json(200, response_data)

        elif "callback-url" in path:
            response_data = {
                "Response": [
                    {"Id": {"id": 111}}
                ]
            }
            self._send_json(200, response_data)

        elif path == "/v1/token":
            response_data = {
                "access_token": "mock_access_token_token_777",
                "token_type": "Bearer",
                "expires_in": 3600,
                "refresh_token": "mock_refresh_token_888"
            }
            self._send_json(200, response_data)

        else:
            self._send_json(404, {"error": "Not Found", "path": path})

    def do_GET(self):
        parsed_path = urllib.parse.urlparse(self.path)
        self._send_json(200, {"status": "Mock bunq server running", "path": parsed_path.path})

def run():
    server_address = ('', PORT)
    httpd = http.server.HTTPServer(server_address, BunqMockHandler)
    print(f"bunq Mock Sandbox Server running on port {PORT}...")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    httpd.server_close()
    print("Server stopped.")

if __name__ == '__main__':
    run()
