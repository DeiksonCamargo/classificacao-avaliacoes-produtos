import csv
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from avaliacao import dados


def arquivo(linhas):
    caminho = Path(tempfile.mkdtemp()) / "b.csv"
    with caminho.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, ["reviewer_id", "overall_rating", "review_title", "review_text", "polarity"])
        w.writeheader()
        for titulo, texto, polaridade in linhas:
            w.writerow({"reviewer_id": "x", "overall_rating": 5, "review_title": titulo,
                        "review_text": texto, "polarity": polaridade})
    return caminho


class TestCarga(unittest.TestCase):
    def test_le_so_texto_e_classe(self):
        r = dados.carregar(arquivo([("Ótimo", "gostei", "['POSITIVO']")]))
        self.assertEqual(r, [("Ótimo. gostei", "positivo")])

    def test_duas_polaridades_viram_misto(self):
        r = dados.carregar(arquivo([("a", "b", "['NEGATIVO', 'POSITIVO']")]))
        self.assertEqual(r[0][1], "misto")

    def test_texto_repetido_sai_mesmo_com_caixa_e_espacos_diferentes(self):
        r = dados.carregar(arquivo([("a", "Bom  produto", "['POSITIVO']"), ("A", "bom produto ", "['NEGATIVO']")]))
        self.assertEqual(len(r), 1)

    def test_classe_desconhecida_interrompe(self):
        with self.assertRaises(KeyError):
            dados.carregar(arquivo([("a", "b", "['OUTRA']")]))


class TestDivisao(unittest.TestCase):
    def setUp(self):
        self.base = [(f"t{i}", c) for i, c in enumerate(["positivo"] * 500 + ["negativo"] * 400 + ["neutro"] * 100)]

    def test_partes_nao_se_misturam_e_mantem_a_proporcao(self):
        d = dados.dividir(self.base, amostra=100, ajuste=50)
        treino, teste = {t for t, _ in d.treino}, {t for t, _ in d.teste}
        self.assertFalse(treino & teste)
        self.assertEqual((len(treino), len(teste)), (700, 300))
        self.assertTrue({t for t, _ in d.amostra} <= teste)
        self.assertTrue({t for t, _ in d.ajuste} <= treino)
        self.assertEqual(Counter(c for _, c in d.amostra), {"positivo": 50, "negativo": 40, "neutro": 10})

    def test_mesma_semente_mesma_divisao(self):
        self.assertEqual(dados.dividir(self.base, 100, 50), dados.dividir(self.base, 100, 50))


if __name__ == "__main__":
    unittest.main()
