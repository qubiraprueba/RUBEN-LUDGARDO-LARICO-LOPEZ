"""Vista previa en http://localhost:8941 — /i/1, /i/2 y /i/3 son invitados de prueba (no toca la hoja real)."""
import functools
import http.server
import json
import os
from urllib.parse import parse_qs, urlparse

WEB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'web')
INVITADOS = {
    '1': {'nombre': 'Familia de Prueba', 'total': 3, 'confirmacion': '', 'regalo': ''},
    '2': {'nombre': 'Invitado de Prueba', 'total': 1, 'confirmacion': '', 'regalo': ''},
    '3': {'nombre': 'María Fernanda de los Ángeles & Juan Carlos Prueba', 'total': 2, 'confirmacion': '', 'regalo': ''},
}


class H(http.server.SimpleHTTPRequestHandler):
    def _json(self, d):
        b = json.dumps(d).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path == '/api':
            i = parse_qs(u.query).get('id', [''])[0]
            return self._json({'ok': True, 'id': i, **INVITADOS[i]} if i in INVITADOS else {'ok': False})
        if u.path.startswith('/i/'):
            self.path = '/index.html'
        return super().do_GET()

    def do_POST(self):
        d = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        print('RECIBIDO', d, flush=True)
        x = INVITADOS.get(str(d.get('id')))
        if x and d['tipo'] == 'respuesta':
            if x['confirmacion']:
                return self._json({'ok': False, 'error': 'ya respondido', 'confirmacion': x['confirmacion']})
            x['confirmacion'] = f"Confirmado – {d['personas']} personas" if d['asiste'] else 'No asistirá'
        if x and d['tipo'] == 'regalo':
            if x['regalo']:
                return self._json({'ok': False, 'error': 'ya respondido', 'regalo': x['regalo']})
            x['regalo'] = d['regalo']
        self._json({'ok': bool(x)})


http.server.ThreadingHTTPServer(('127.0.0.1', 8941), functools.partial(H, directory=WEB)).serve_forever()
