# server.py — servidor local da visual novel (só 127.0.0.1).
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from . import core
from .web import PAGINA_HTML

PORTA_PADRAO = 8760


class Manipulador(BaseHTTPRequestHandler):
    def log_message(self, *args):  # silêncio no terminal
        pass

    def _enviar(self, status, corpo, tipo):
        dados = corpo.encode("utf-8") if isinstance(corpo, str) else corpo
        self.send_response(status)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(dados)))
        self.end_headers()
        self.wfile.write(dados)

    def _json(self, status, valor):
        self._enviar(status, json.dumps(valor, ensure_ascii=False),
                     "application/json; charset=utf-8")

    def do_GET(self):
        rota = urlparse(self.path)
        if rota.path == "/":
            self._enviar(200, PAGINA_HTML, "text/html; charset=utf-8")
        elif rota.path == "/api/health":
            self._json(200, {"ok": True, "agente": "ara876", "porta": PORTA_PADRAO})
        elif rota.path == "/api/demo":
            self._json(200, {"roteiro": core.ROTEIRO_DEMO,
                             "analise": core.analisar(core.ROTEIRO_DEMO)})
        elif rota.path == "/api/fundo.svg":
            tipo = parse_qs(rota.query).get("tipo", ["quarto"])[0]
            self._enviar(200, core.fundo_svg(tipo), "image/svg+xml; charset=utf-8")
        elif rota.path == "/api/grafico.svg":
            self._enviar(200, core.grafico_svg(core.analisar(core.ROTEIRO_DEMO)),
                         "image/svg+xml; charset=utf-8")
        else:
            self._json(404, {"erro": "rota não encontrada"})

    def do_POST(self):
        rota = urlparse(self.path)
        if rota.path != "/api/analisar":
            self._json(404, {"erro": "rota não encontrada"})
            return
        try:
            tamanho = int(self.headers.get("Content-Length") or 0)
            if tamanho > 1_000_000:
                raise ValueError("corpo grande demais")
            roteiro = json.loads(self.rfile.read(tamanho).decode("utf-8"))
            if not isinstance(roteiro, dict):
                raise ValueError("roteiro deve ser um objeto JSON")
        except (ValueError, UnicodeDecodeError) as erro:
            self._json(400, {"erro": str(erro)})
            return
        self._json(200, core.analisar(roteiro))


def criar_servidor(porta=PORTA_PADRAO):
    return ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)


def servir(porta=PORTA_PADRAO):
    servidor = criar_servidor(porta)
    print(f"ARA 876 Visual Novels no ar: http://127.0.0.1:{porta} "
          "(Ctrl+C para fechar a janela)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
