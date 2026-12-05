import os
import tempfile
import unittest

from kruskal import carregar_rede, executar_kruskal


class TestConectaBrasil(unittest.TestCase):
    def rodar(self, texto):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as tmp:
            tmp.write(texto.strip() + "\n")
            caminho = tmp.name

        try:
            n, m, conexoes, custo_todas = carregar_rede(caminho)
            return executar_kruskal(n, m, conexoes, custo_todas)
        finally:
            os.remove(caminho)

    def test_exemplo_enunciado(self):
        entrada = """
        7 11
        1 2 8
        1 3 5
        2 3 9
        2 4 11
        3 4 7
        3 5 12
        4 5 6
        4 6 10
        5 6 4
        5 7 13
        6 7 3
        """
        res = self.rodar(entrada)

        self.assertTrue(res["viavel"])
        self.assertEqual(len(res["selecionadas"]), 6)
        self.assertEqual(res["custo_total"], 33)
        self.assertEqual(res["custo_todas"], 88)
        self.assertEqual(res["economia"], 55)
        self.assertAlmostEqual(res["economia_pct"], 62.50, places=2)
        self.assertEqual(res["uf"].grupos, 1)
        self.assertTrue(res["uf"].conectados(1, 7))

    def test_rede_desconectada(self):
        entrada = """
        6 3
        1 2 5
        2 3 4
        4 5 7
        """
        res = self.rodar(entrada)

        self.assertFalse(res["viavel"])
        self.assertEqual(res["uf"].grupos, 3)

        grupos = sorted(sorted(g) for g in res["uf"].obter_grupos())
        self.assertEqual(grupos, [[1, 2, 3], [4, 5], [6]])
        self.assertTrue(res["uf"].conectados(1, 3))
        self.assertFalse(res["uf"].conectados(1, 5))
        self.assertFalse(res["uf"].conectados(1, 6))

    def test_arestas_mesmo_custo(self):
        entrada = """
        4 6
        1 2 10
        2 3 10
        3 4 10
        4 1 10
        1 3 10
        2 4 10
        """
        res = self.rodar(entrada)

        self.assertTrue(res["viavel"])
        self.assertEqual(len(res["selecionadas"]), 3)
        self.assertEqual(res["custo_total"], 30)
        self.assertEqual(res["descartadas"], 3)

    def test_duplicadas_invertidas_e_lacos(self):
        entrada = """
        4 7
        1 1 2
        1 2 8
        1 2 6
        2 3 4
        3 2 5
        3 4 10
        4 3 3
        """
        res = self.rodar(entrada)

        self.assertTrue(res["viavel"])
        self.assertEqual(len(res["selecionadas"]), 3)
        self.assertEqual(res["custo_total"], 13)

    def test_municipio_unico(self):
        res = self.rodar("1 0")
        self.assertTrue(res["viavel"])
        self.assertEqual(len(res["selecionadas"]), 0)
        self.assertEqual(res["custo_total"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)