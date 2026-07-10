import http.server
import json
import os
import time
import uuid

PORT = 5000
REQ_DIR = "/home/bbelanger/Projects/chit-chat/requests"

os.makedirs(REQ_DIR, exist_ok=True)

class ProxyHandler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path.endswith("/interactions"):
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            req_data = json.loads(post_data.decode('utf-8'))
            
            # Generate request ID
            req_id = str(uuid.uuid4())
            req_file = os.path.join(REQ_DIR, f"req_{req_id}.json")
            resp_file = os.path.join(REQ_DIR, f"resp_{req_id}.json")
            
            # Save request JSON
            with open(req_file, "w") as f:
                json.dump(req_data, f)
                
            # Print token to stdout so Agent is notified
            print(f"\n[PROXY_REQUEST] {req_id}\n", flush=True)
            
            # Wait for response file
            timeout = 180  # 3 minutes timeout for agent thinking/interaction
            start_time = time.time()
            resp_data = None
            
            while time.time() - start_time < timeout:
                if os.path.exists(resp_file):
                    time.sleep(0.2) # brief pause to ensure write finished
                    try:
                        with open(resp_file, "r") as f:
                            resp_data = json.load(f)
                        # Clean up
                        os.remove(req_file)
                        os.remove(resp_file)
                        break
                    except Exception as e:
                        # might be partially written, retry
                        time.sleep(0.3)
                        continue
                time.sleep(0.5)
                
            if resp_data is None:
                # Cleanup request if timeout
                if os.path.exists(req_file):
                    os.remove(req_file)
                self.send_response(504)
                self.end_headers()
                self.wfile.write(b"Gateway Timeout - IDE Agent did not respond in time.")
                return
                
            # Return response to client
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(resp_data).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"404 Not Found")

def run():
    server_address = ('', PORT)
    httpd = http.server.HTTPServer(server_address, ProxyHandler)
    print(f"Proxy server running on port {PORT}...", flush=True)
    httpd.serve_forever()

if __name__ == '__main__':
    run()
