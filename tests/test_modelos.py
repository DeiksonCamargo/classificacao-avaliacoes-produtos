import json
import unittest
from types import SimpleNamespace

from avaliacao import classico, llm, medidas


class TestRegra(unittest.TestCase):
    def test_quatro_saidas(self):
        casos = {"adorei, ótimo": "positivo", "veio quebrado": "negativo", "ótimo mas veio quebrado": "misto",
                 "serve em qual modelo?": "neutro", "não gostei": "negativo"}
        for texto, classe in casos.items():
            self.assertEqual(classico.regra(texto), classe, texto)


class TestMedidas(unittest.TestCase):
    def test_f1_macro_conta_resposta_fora_como_erro(self):
        r = medidas.f1(["positivo", "negativo", "neutro", "misto"], ["positivo", "negativo", "neutro", "fora"])
        self.assertEqual(r["macro"], 0.75)
        self.assertEqual(r["misto"], 0.0)

    def test_alcanca_no_primeiro_tamanho_que_iguala(self):
        self.assertEqual(medidas.alcanca({100: 0.5, 300: 0.7, 1000: 0.8}, 0.7), 300)
        self.assertIsNone(medidas.alcanca({100: 0.5}, 0.7))

    def test_intervalo_da_diferenca_de_respostas_iguais_e_zero(self):
        v = ["positivo", "negativo"] * 20
        self.assertEqual(medidas.intervalo(v, v, v, voltas=50), (0.0, 0.0))


    def test_conta_rapida_igual_a_do_sklearn(self):
        certas = ["positivo", "negativo", "neutro", "misto", "misto", "positivo"]
        dadas = ["positivo", "misto", "fora", "misto", "negativo", "positivo"]
        indice = {c: i for i, c in enumerate(medidas.CLASSES)}
        em_numeros = lambda v: medidas.np.array([indice.get(x, 4) for x in v])
        self.assertAlmostEqual(medidas._macro(em_numeros(certas), em_numeros(dadas)),
                               medidas.f1(certas, dadas)["macro"], places=4)


class Cliente:
    def __init__(self, texto, parada="end_turn"):
        self.messages, self.texto, self.parada, self.pedidos = self, texto, parada, []

    def create(self, **pedido):
        self.pedidos.append(pedido)
        return SimpleNamespace(stop_reason=self.parada, content=[SimpleNamespace(type="text", text=self.texto)],
                               usage=SimpleNamespace(input_tokens=10, output_tokens=2))


class TestLlm(unittest.TestCase):
    def test_manda_so_o_texto(self):
        c = Cliente(json.dumps({"classe": "misto"}))
        self.assertEqual(llm.classificar(c, "bom mas caro")["classe"], "misto")
        self.assertEqual(c.pedidos[0]["messages"][0]["content"], "<avaliacao>\nbom mas caro\n</avaliacao>")

    def test_resposta_fora_do_formato_vira_fora(self):
        for texto, parada in (("", "sem_formato"), ('{"classe": "talvez"}', "end_turn"), ("", "refusal")):
            self.assertEqual(llm.classificar(Cliente(texto, parada), "x")["classe"], "fora")


if __name__ == "__main__":
    unittest.main()
