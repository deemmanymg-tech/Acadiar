from __future__ import annotations

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from .chat_control_center import UnifiedChatControlCenter


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description='ACADIAR unified chat + control center')
    p.add_argument('message', nargs='*')
    p.add_argument('--json', action='store_true')
    p.add_argument('--html', action='store_true', help='Generate local HTML control center')
    p.add_argument('--serve', action='store_true', help='Serve local HTTP chat/control API')
    p.add_argument('--host', default='127.0.0.1')
    p.add_argument('--port', type=int, default=8765)
    args = p.parse_args(argv)
    center = UnifiedChatControlCenter()
    if args.html:
        print(center.write_html())
        return 0
    if args.serve:
        return serve(center, args.host, args.port)
    if args.message:
        result = center.handle(' '.join(args.message))
        print(json.dumps(result, indent=2, sort_keys=True) if args.json else result['response']['text'])
        return 0
    print('ACADIAR unified chat/control ready. Type /controls, /status, /control <name> on|off, /html, or quit.')
    while True:
        try:
            message = input('you> ').strip()
        except (EOFError, KeyboardInterrupt):
            print('\nACADIAR> session closed')
            return 0
        if message.lower() in {'quit', 'exit', ':q'}:
            print('ACADIAR> session closed')
            return 0
        result = center.handle(message)
        print('ACADIAR> ' + result['response']['text'])


def serve(center: UnifiedChatControlCenter, host: str, port: int) -> int:
    class Handler(BaseHTTPRequestHandler):
        def _send(self, code: int, payload, content_type='application/json'):
            if isinstance(payload, bytes):
                raw = payload
            elif content_type == 'application/json':
                raw = json.dumps(payload, indent=2, sort_keys=True).encode('utf-8')
            else:
                raw = str(payload).encode('utf-8')
            self.send_response(code)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            path = urlparse(self.path).path
            if path == '/health':
                self._send(200, {'ok': True, 'service': 'acadiar-chat-control'})
            elif path == '/state':
                self._send(200, center.status())
            elif path in {'/', '/ui'}:
                html_path = center.write_html()
                with open(html_path, 'rb') as fh:
                    self._send(200, fh.read(), 'text/html; charset=utf-8')
            else:
                self._send(404, {'error': 'not found'})

        def do_POST(self):
            length = int(self.headers.get('Content-Length', '0') or '0')
            body = self.rfile.read(length).decode('utf-8') if length else '{}'
            try:
                data = json.loads(body)
            except json.JSONDecodeError:
                data = {'message': body}
            path = urlparse(self.path).path
            if path == '/chat':
                self._send(200, center.handle(str(data.get('message', ''))))
            elif path == '/control':
                self._send(200, center.set_control(str(data.get('control')), bool(data.get('enabled'))))
            else:
                self._send(404, {'error': 'not found'})

        def log_message(self, fmt, *args):
            return

    server = ThreadingHTTPServer((host, port), Handler)
    print(f'ACADIAR chat/control server: http://{host}:{port}/ui')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nACADIAR chat/control server stopped')
        return 0


if __name__ == '__main__':
    raise SystemExit(main())
