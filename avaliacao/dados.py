"""Carga e divisão da base RePro. Só título, texto e sentimento saem daqui."""
import ast
import csv
from collections import namedtuple
from pathlib import Path

from sklearn.model_selection import train_test_split

ARQUIVO = Path(__file__).resolve().parents[1] / "dados" / "bruto" / "RePro.csv"
CLASSES = ["positivo", "negativo", "neutro", "misto"]
ROTULOS = {("POSITIVO",): "positivo", ("NEGATIVO",): "negativo", ("NEUTRO",): "neutro",
           ("NEGATIVO", "POSITIVO"): "misto"}
SEMENTE = 2026
Divisao = namedtuple("Divisao", "treino teste amostra ajuste")


def carregar(arquivo=ARQUIVO):
    vistos, saida = set(), []
    with open(arquivo, encoding="utf-8-sig", newline="") as f:
        for linha in csv.DictReader(f):
            titulo, texto = linha["review_title"].strip(), linha["review_text"].strip()
            completo = f"{titulo}. {texto}" if titulo else texto
            chave = " ".join(completo.lower().split())
            if chave in vistos:
                continue
            vistos.add(chave)
            saida.append((completo, ROTULOS[tuple(sorted(ast.literal_eval(linha["polarity"])))]))
    return saida


def sortear(itens, quantos, semente=SEMENTE):
    """Amostra na proporção das classes."""
    if quantos >= len(itens):
        return list(itens)
    return train_test_split(itens, train_size=quantos, stratify=[c for _, c in itens], random_state=semente)[0]


def dividir(itens, amostra=500, ajuste=100):
    treino, teste = train_test_split(itens, test_size=0.3, stratify=[c for _, c in itens], random_state=SEMENTE)
    return Divisao(treino, teste, sortear(teste, amostra), sortear(treino, ajuste))
