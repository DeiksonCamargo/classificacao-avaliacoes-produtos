"""Curva do modelo clássico. Não usa rede. Uso: python -m avaliacao.rodar_classico"""
import json
import time
from collections import Counter
from pathlib import Path

from . import classico, dados, medidas

SAIDA = Path(__file__).parent / "resultados"
TAMANHOS = [100, 300, 1000, 3000]
SORTEIOS = 5


def main():
    d = dados.dividir(dados.carregar())
    certas_amostra, certas_teste = [c for _, c in d.amostra], [c for _, c in d.teste]
    comum = Counter(c for _, c in d.treino).most_common(1)[0][0]
    saida = {"tamanhos": {"treino": len(d.treino), "teste": len(d.teste), "amostra": len(d.amostra)},
             "classes": dict(Counter(c for _, c in d.treino + d.teste)),
             "pisos": {nome: medidas.f1(certas_amostra, [f(t) for t, _ in d.amostra])
                       for nome, f in (("comum", lambda t: comum), ("regra", classico.regra))},
             "curva": []}
    for n in TAMANHOS + [len(d.treino)]:
        rodadas = []
        for semente in range(SORTEIOS if n < len(d.treino) else 1):
            inicio = time.perf_counter()
            modelo = classico.treinar(dados.sortear(d.treino, n, semente))
            treino_s = time.perf_counter() - inicio
            inicio = time.perf_counter()
            teste = list(modelo.predict([t for t, _ in d.teste]))
            por_texto = (time.perf_counter() - inicio) / len(d.teste)
            amostra = [str(x) for x in modelo.predict([t for t, _ in d.amostra])]
            rodadas.append({"amostra": medidas.f1(certas_amostra, amostra), "teste": medidas.f1(certas_teste, teste),
                            "respostas": amostra, "treino_s": round(treino_s, 1), "por_texto_s": por_texto})
            print(n, semente, rodadas[-1]["amostra"]["macro"], rodadas[-1]["teste"]["macro"], flush=True)
        saida["curva"].append({"n": n, "rodadas": rodadas})
    SAIDA.mkdir(exist_ok=True)
    (SAIDA / "classico.json").write_text(json.dumps(saida, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
