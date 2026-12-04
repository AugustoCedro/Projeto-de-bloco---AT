import os
import tempfile
import unittest

from kruskal import carregar_rede, executar_kruskal


class TestConectaBrasil(unittest.TestCase):
    def _executar_de_texto(self, conteudo: str) -> dict:
        """
        Helper: grava um rede.txt temporário, executa carregar_rede + executar_kruskal
        e remove o arquivo ao final.
        """
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".txt", delete=False, encoding="utf-8"
        ) as tmp:
            tmp.write(conteudo.strip() + "\n")
            caminho = tmp.name

        try:
            n, m, conexoes, custo_todas = carregar_rede(caminho)
            return executar_kruskal(n, m, conexoes, custo_todas)
        finally:
            os.remove(caminho)

    def test_rede_pequena_exemplo_enunciado(self):
        """Valida o exemplo oficial de 7 municípios e 11 conexões."""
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
        res = self._executar_de_texto(entrada)

        self.assertTrue(res["viavel"])
        self.assertEqual(len(res["conexoes_selecionadas"]), 6)
        self.assertEqual(res["custo_total"], 33)
        self.assertEqual(res["custo_todas_conexoes"], 88)
        self.assertEqual(res["economia"], 55)
        self.assertAlmostEqual(res["economia_percentual"], 62.50, places=2)
        self.assertEqual(res["uf"].grupos_restantes, 1)
        # Verifica RF10 (conectividade)
        self.assertTrue(res["uf"].conectados(1, 7))

    def test_rede_desconectada_inviavel(self):
        """Valida RF08 (inviabilidade e identificação de grupos isolados) e RF10."""
        entrada = """
        6 3
        1 2 5
        2 3 4
        4 5 7
        """
        res = self._executar_de_texto(entrada)

        self.assertFalse(res["viavel"])
        self.assertEqual(res["uf"].grupos_restantes, 3)

        grupos_ordenados = sorted(sorted(g) for g in res["uf"].obter_grupos())
        self.assertEqual(grupos_ordenados, [[1, 2, 3], [4, 5], [6]])

        # RF10: 1 e 3 estão conectados; 1 e 5 não estão
        self.assertTrue(res["uf"].conectados(1, 3))
        self.assertFalse(res["uf"].conectados(1, 5))
        self.assertFalse(res["uf"].conectados(1, 6))

    def test_conexoes_mesmo_custo(self):
        """Valida escolha sem ciclos quando várias conexões têm exatamente o mesmo custo."""
        entrada = """
        4 6
        1 2 10
        2 3 10
        3 4 10
        4 1 10
        1 3 10
        2 4 10
        """
        res = self._executar_de_texto(entrada)

        self.assertTrue(res["viavel"])
        # MST de 4 municípios tem exatamente 3 conexões -> custo total 30
        self.assertEqual(len(res["conexoes_selecionadas"]), 3)
        self.assertEqual(res["custo_total"], 30)
        self.assertEqual(res["conexoes_descartadas"], 3)

    def test_arestas_duplicadas_invertidas_e_lacos(self):
        """
        Valida Restrições 7 e 8:
        - Laços (1 - 1) devem ser ignorados.
        - Duplicadas (1 2 8 e 1 2 6) devem escolher o menor custo (6).
        - Invertidas (2 3 4 e 3 2 5; 3 4 10 e 4 3 3) devem tratar u-v == v-u
          e manter sempre o menor custo (4 e 3).
        """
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
        res = self._executar_de_texto(entrada)

        self.assertTrue(res["viavel"])
        self.assertEqual(len(res["conexoes_selecionadas"]), 3)
        self.assertEqual(res["custo_total"], 6 + 4 + 3)

    def test_municipio_unico(self):
        """Caso de borda: 1 município e 0 conexões já nasce conectado."""
        entrada = """
        1 0
        """
        res = self._executar_de_texto(entrada)

        self.assertTrue(res["viavel"])
        self.assertEqual(len(res["conexoes_selecionadas"]), 0)
        self.assertEqual(res["custo_total"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)