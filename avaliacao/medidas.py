"""F1, regra do "alcança" e intervalo por reamostragem."""
import numpy as np
from sklearn.metrics import f1_score

from .dados import CLASSES


def f1(certas, dadas):
    por_classe = f1_score(certas, dadas, labels=CLASSES, average=None, zero_division=0)
    return {"macro": round(float(por_classe.mean()), 4),
            **{c: round(float(v), 4) for c, v in zip(CLASSES, por_classe)}}


def alcanca(medias, alvo):
    """Menor tamanho de treino cuja média iguala ou passa o alvo."""
    return next((n for n in sorted(medias) if medias[n] >= alvo), None)


def _macro(certas, dadas):
    """F1 macro a partir dos índices das classes (o mesmo valor de `f1`, muito mais rápido)."""
    k = len(CLASSES)
    matriz = np.bincount(certas * (k + 1) + dadas, minlength=k * (k + 1)).reshape(k, k + 1)
    acertos = matriz[:, :k].diagonal()
    total = matriz.sum(axis=1) + matriz[:, :k].sum(axis=0)
    return float(np.mean(np.divide(2 * acertos, total, out=np.zeros(k), where=total > 0)))


def intervalo(certas, a, b, voltas=2000, semente=0):
    """Intervalo de 95% de F1 macro(a) - F1 macro(b), nas mesmas avaliações.

    `a` pode ser uma lista de respostas ou várias (um sorteio de treino por linha): aí vale a média delas.
    """
    indice = {c: i for i, c in enumerate(CLASSES)}  # resposta fora das classes vira a coluna extra
    em_numeros = lambda v: np.array([indice.get(x, len(CLASSES)) for x in v])
    certas, b = em_numeros(certas), em_numeros(b)
    a = np.array([em_numeros(linha) for linha in (a if isinstance(a[0], list) else [a])])
    sorteio = np.random.default_rng(semente)
    difs = []
    for _ in range(voltas):
        i = sorteio.integers(0, len(certas), len(certas))
        difs.append(np.mean([_macro(certas[i], linha[i]) for linha in a]) - _macro(certas[i], b[i]))
    baixo, alto = np.percentile(difs, [2.5, 97.5])
    return round(float(baixo), 4), round(float(alto), 4)
