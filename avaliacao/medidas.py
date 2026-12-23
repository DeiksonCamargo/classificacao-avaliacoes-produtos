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


def intervalo(certas, a, b, voltas=2000, semente=0):
    """Intervalo de 95% de F1 macro(a) - F1 macro(b), nas mesmas avaliações."""
    certas, a, b = np.array(certas), np.array(a), np.array(b)
    sorteio = np.random.default_rng(semente)
    difs = []
    for _ in range(voltas):
        i = sorteio.integers(0, len(certas), len(certas))
        difs.append(f1(certas[i], a[i])["macro"] - f1(certas[i], b[i])["macro"])
    baixo, alto = np.percentile(difs, [2.5, 97.5])
    return round(float(baixo), 4), round(float(alto), 4)
