"""Regra de palavras e modelo clássico (TF-IDF com regressão logística)."""
import re
from collections import Counter

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import FeatureUnion, Pipeline

BOAS = r"\b(bom|boa|[óo]tim[oa]|excelente|adorei|amei|gostei|recomendo|perfeit[oa]|maravilhos[oa]|satisfeit[oa]|lind[oa])\b"
RUINS = (r"\b(ruim|p[ée]ssim[oa]|horr[íi]vel|quebrad[oa]|defeito|atras(o|ou|ado)|decepcionad[oa]|frágil|"
         r"n[ãa]o (gostei|recomendo|recebi|funciona|chegou|veio))\b")


def regra(texto):
    texto = texto.lower()
    negadas = re.sub(r"\bn[ãa]o (gostei|recomendo)\b", " ", texto)  # para o "gostei" negado não contar como elogio
    boa, ruim = bool(re.search(BOAS, negadas)), bool(re.search(RUINS, texto))
    return {(True, True): "misto", (True, False): "positivo", (False, True): "negativo"}.get((boa, ruim), "neutro")


def treinar(exemplos):
    textos, classes = [t for t, _ in exemplos], [c for _, c in exemplos]
    modelo = Pipeline([
        ("texto", FeatureUnion([
            ("palavras", TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)),
            ("pedacos", TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True))])),
        ("classe", LogisticRegression(class_weight="balanced", max_iter=3000))])
    dobras = StratifiedKFold(min(5, min(Counter(classes).values())), shuffle=True, random_state=0)
    busca = GridSearchCV(modelo, {"classe__alpha": [1 / 0.3, 1.0, 1 / 3, 0.1]}, cv=dobras, scoring="f1_macro", n_jobs=4)
    return busca.fit(textos, classes).best_estimator_
