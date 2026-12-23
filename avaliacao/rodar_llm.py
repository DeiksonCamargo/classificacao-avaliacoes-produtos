"""LLM pelo Claude Code. Uso: python -m avaliacao.rodar_llm ajuste|teste

Guarda cada resposta (sem o texto) e não repete o que já foi respondido.
"""
import hashlib
import json
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from . import dados, llm, medidas
from .claude_code import ClienteClaudeCode

SAIDA = Path(__file__).parent / "resultados"


def chave(texto, instrucao):
    return hashlib.sha256(f"{llm.MODELO}\n{instrucao}\n{texto}".encode()).hexdigest()[:16]


def main(parte):
    d = dados.dividir(dados.carregar())
    exemplos = {"ajuste": d.ajuste, "teste": d.amostra}[parte]
    arquivo = SAIDA / f"llm_{parte}.jsonl"
    SAIDA.mkdir(exist_ok=True)
    feitas = {}
    if arquivo.exists():
        feitas = {r["chave"]: r for r in map(json.loads, arquivo.read_text(encoding="utf-8").splitlines())}
    cliente = ClienteClaudeCode()
    faltam = [t for t, _ in exemplos if chave(t, llm.INSTRUCAO) not in feitas]
    with ThreadPoolExecutor(4) as grupo, arquivo.open("a", encoding="utf-8") as f:
        pedidos = {grupo.submit(llm.classificar, cliente, t): t for t in faltam}
        for pedido in as_completed(pedidos):
            r = {"chave": chave(pedidos[pedido], llm.INSTRUCAO), **pedido.result()}
            feitas[r["chave"]] = r
            f.write(json.dumps(r) + "\n")
            f.flush()
    respostas = [feitas[chave(t, llm.INSTRUCAO)] for t, _ in exemplos]
    certas, dadas = [c for _, c in exemplos], [r["classe"] for r in respostas]
    print(medidas.f1(certas, dadas))
    print("fora:", dadas.count("fora"),
          "tokens médios:", sum(r["entrada"] for r in respostas) // len(respostas),
          sum(r["saida"] for r in respostas) // len(respostas),
          "segundos:", sorted(r["segundos"] for r in respostas)[len(respostas) // 2])
    if parte == "ajuste":  # só no ajuste os textos errados aparecem na tela
        for (t, c), r in zip(exemplos, dadas):
            if c != r:
                print(f"certo={c} llm={r} | {t[:140]}")


if __name__ == "__main__":
    main(sys.argv[1])
