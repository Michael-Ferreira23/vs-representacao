import unittest
from app import app


class TestAplicacao(unittest.TestCase):

    def setUp(self):
        self.cliente = app.test_client()

    def test_pagina_inicial(self):
        resposta = self.cliente.get("/")
        self.assertEqual(resposta.status_code, 200)

    def test_pesquisa_compradores(self):
        resposta = self.cliente.get("/?busca=teste")
        self.assertEqual(resposta.status_code, 200)


if __name__ == "__main__":
    unittest.main()
