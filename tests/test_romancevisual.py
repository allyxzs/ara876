import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from romancevisual import core
from romancevisual.server import criar_servidor


class TestAnalise(unittest.TestCase):
    def test_demo_sa_e_completa(self):
        a = core.analisar(core.ROTEIRO_DEMO)
        self.assertEqual(a["problemas"], [])
        self.assertEqual(a["cenas"], 4)
        self.assertEqual(a["finais"], ["praia"])
        self.assertGreater(a["duracao_segundos"], 30)
        self.assertIn("Marina", a["personagens"])
        participacoes = sum(r["participacao"] for r in a["personagens"].values())
        self.assertAlmostEqual(participacoes, 100.0, delta=0.2)

    def test_duracao_cresce_com_palavras_e_escolhas(self):
        curto = {"titulo": "x", "inicio": "a", "personagens": ["Ana"],
                 "fundos": ["praia"],
                 "cenas": [{"id": "a", "fundo": "praia", "final": True,
                            "falas": [{"personagem": "Ana", "texto": "Oi."}],
                            "escolhas": []}]}
        longo = json.loads(json.dumps(curto))
        longo["cenas"][0]["falas"][0]["texto"] = "palavra " * 160
        self.assertGreater(core.analisar(longo)["duracao_segundos"],
                           core.analisar(curto)["duracao_segundos"] + 50)

    def test_problemas_estruturais(self):
        roteiro = {
            "titulo": "Quebrado", "inicio": "a",
            "personagens": ["Ana"], "fundos": ["praia"],
            "cenas": [
                {"id": "a", "fundo": "marte",
                 "falas": [{"personagem": "Fantasma", "texto": "bu"}],
                 "escolhas": [{"texto": "ir", "para": "nada"}]},
                {"id": "orfa", "fundo": "praia", "final": True,
                 "falas": [{"personagem": "Ana", "texto": "sozinha"}],
                 "escolhas": []},
            ],
        }
        problemas = " ".join(core.validar_roteiro(roteiro))
        for trecho in ("fundo não declarado", "personagem não declarado",
                       "cena inexistente", "órfã"):
            self.assertIn(trecho, problemas)

    def test_fluxo_linear_alcanca_proxima_cena(self):
        roteiro = {"titulo": "Linear", "inicio": "a",
                   "personagens": ["Ana"], "fundos": ["quarto"],
                   "cenas": [
                       {"id": "a", "fundo": "quarto", "escolhas": [],
                        "falas": [{"personagem": "Ana", "texto": "um"}]},
                       {"id": "b", "fundo": "quarto", "escolhas": [],
                        "final": True,
                        "falas": [{"personagem": "Ana", "texto": "dois"}]},
                   ]}
        self.assertEqual(core.validar_roteiro(roteiro), [])

    def test_fundo_e_grafico_deterministicos(self):
        self.assertEqual(core.fundo_svg("praia"), core.fundo_svg("praia"))
        self.assertNotEqual(core.fundo_svg("praia"), core.fundo_svg("chuva"))
        for tipo in core.FUNDOS:
            self.assertIn("<svg", core.fundo_svg(tipo))
        grafico = core.grafico_svg(core.analisar(core.ROTEIRO_DEMO))
        self.assertEqual(grafico,
                         core.grafico_svg(core.analisar(core.ROTEIRO_DEMO)))
        self.assertIn("Cartas de Agosto", grafico)

    def test_demo_deterministica(self):
        self.assertEqual(core.texto_demo(), core.texto_demo())
        self.assertIn("Cartas de Agosto", core.texto_demo())


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(0)
        cls.porta = cls.servidor.server_address[1]
        cls.fio = threading.Thread(target=cls.servidor.serve_forever,
                                   daemon=True)
        cls.fio.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, rota):
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.porta}{rota}", timeout=5) as r:
            return r.status, r.read().decode("utf-8")

    def test_health(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo),
                         {"ok": True, "agente": "ara876", "porta": 8760})

    def test_pagina_janela_e_dialogo(self):
        _, corpo = self._get("/")
        self.assertIn("Visual Novels", corpo)
        self.assertIn("127.0.0.1:8760", corpo)
        self.assertIn("dialogo", corpo)

    def test_demo_e_fundo(self):
        _, corpo = self._get("/api/demo")
        dados = json.loads(corpo)
        self.assertEqual(dados["roteiro"]["titulo"], "Cartas de Agosto")
        _, svg = self._get("/api/fundo.svg?tipo=praia")
        self.assertIn("<svg", svg)

    def test_post_analisar(self):
        pedido = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/analisar",
            data=json.dumps(core.ROTEIRO_DEMO).encode("utf-8"),
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(pedido, timeout=5) as r:
            analise = json.loads(r.read().decode("utf-8"))
        self.assertEqual(analise["cenas"], 4)

    def test_post_invalido_400(self):
        pedido = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/analisar",
            data=b"{quebrado",
            headers={"Content-Type": "application/json"}, method="POST")
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(pedido, timeout=5)
        self.assertEqual(ctx.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
