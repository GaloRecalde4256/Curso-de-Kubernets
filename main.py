from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class HelloWorldHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        response = b"Hola mundo"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)


server = ThreadingHTTPServer(("0.0.0.0", 8000), HelloWorldHandler)
server.serve_forever()
