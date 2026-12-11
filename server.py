from http.server import HTTPServer, SimpleHTTPRequestHandler
from socketserver import ThreadingMixIn

class ThreadingSimpleServer(ThreadingMixIn, HTTPServer):
    pass

if __name__ == '__main__':
    server = ThreadingSimpleServer(('', 8080), SimpleHTTPRequestHandler)
    print("Serving on port 8080 (Threaded)")
    server.serve_forever()
