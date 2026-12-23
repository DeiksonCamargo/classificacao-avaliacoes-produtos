"""Baixa a base RePro numa versão fixa e confere o arquivo. Uso: python dados/baixar.py"""
import hashlib
import sys
import urllib.request
from pathlib import Path

REVISAO = "cb93d9cc1183d4a594317a5188d325bcaa04cda4"
ENDERECO = f"https://huggingface.co/datasets/lucasnil/repro/resolve/{REVISAO}/RePro.csv"
SHA256 = "c962653565593795ef849c5a92a1ec73a990a9045b5481cd185404ab390046cb"
DESTINO = Path(__file__).parent / "bruto" / "RePro.csv"


def main():
    if DESTINO.exists():
        conteudo = DESTINO.read_bytes()
    else:
        with urllib.request.urlopen(ENDERECO, timeout=120) as resposta:
            conteudo = resposta.read()
    if hashlib.sha256(conteudo).hexdigest() != SHA256:
        sys.exit("O arquivo não é o esperado. Nada foi gravado.")
    DESTINO.parent.mkdir(exist_ok=True)
    DESTINO.write_bytes(conteudo)
    print(f"Base conferida em {DESTINO}")


if __name__ == "__main__":
    main()
