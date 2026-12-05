import http.server
import socketserver

PORT = 8000

class CORSHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate, max-age=0')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        super().end_headers()

# Force proper MIME types for local testing
CORSHandler.extensions_map['.wasm'] = 'application/wasm'
CORSHandler.extensions_map['.mjs'] = 'application/javascript'
CORSHandler.extensions_map['.js'] = 'application/javascript'

# Multi-threaded server prevents concurrent request hangs & timeouts
class ThreadedHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True

if __name__ == '__main__':
    server = ThreadedHTTPServer(('', PORT), CORSHandler)
    print(f"Multi-threaded server running at http://localhost:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()
