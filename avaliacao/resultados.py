"""Junta as duas rodadas no arquivo da página. Uso: python -m avaliacao.resultados"""
import json
from pathlib import Path

from . import dados, llm, medidas
from .rodar_llm import SAIDA, chave

PAGINA = Path(__file__).resolve().parents[1] / "site" / "dados.json"
PRECO = {"entrada": 0.10, "saida": 0.50}  # US$ por milhão de tokens, Claude Haiku 5.5, preço de lista


def media(valores):
    return round(sum(valores) / len(valores), 4)


def montar(classico, respostas, certas, voltas=2000):
    dadas = [r["classe"] for r in respostas]
    f1_llm = medidas.f1(certas, dadas)
    curva = []
    for ponto in classico["curva"]:
        rodadas = ponto["rodadas"]
        macros = [r["amostra"]["macro"] for r in rodadas]
        curva.append({
            "n": ponto["n"], "media": media(macros), "menor": min(macros), "maior": max(macros),
            "teste_inteiro": media([r["teste"]["macro"] for r in rodadas]),
            "classes": {c: media([r["amostra"][c] for r in rodadas]) for c in dados.CLASSES},
            "diferenca": medidas.intervalo(certas, [r["respostas"] for r in rodadas], dadas, voltas),
            "segundos_por_texto": sum(r["por_texto_s"] for r in rodadas) / len(rodadas)})
    n = len(respostas)
    entrada, saida = sum(r["entrada"] for r in respostas) / n, sum(r["saida"] for r in respostas) / n
    return {
        "tamanhos": classico["tamanhos"], "classes": classico["classes"], "pisos": classico["pisos"],
        "curva": curva, "alcanca": medidas.alcanca({p["n"]: p["media"] for p in curva}, f1_llm["macro"]),
        "llm": {"modelo": llm.MODELO, "f1": f1_llm, "fora": dadas.count("fora"),
                "tokens": [round(entrada), round(saida)],
                "dolares_por_mil": round((entrada * PRECO["entrada"] + saida * PRECO["saida"]) / 1000, 3),
                "segundos": sorted(r["segundos"] for r in respostas)[n // 2]}}


def main():
    d = dados.dividir(dados.carregar())
    guardadas = {r["chave"]: r for r in map(json.loads, (SAIDA / "llm_teste.jsonl").read_text("utf-8").splitlines())}
    respostas = [guardadas[chave(t, llm.INSTRUCAO)] for t, _ in d.amostra]
    classico = json.loads((SAIDA / "classico.json").read_text("utf-8"))
    saida = montar(classico, respostas, [c for _, c in d.amostra])
    PAGINA.parent.mkdir(exist_ok=True)
    PAGINA.write_text(json.dumps(saida, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: saida[k] for k in ("alcanca", "llm", "pisos")}, ensure_ascii=False))
    for p in saida["curva"]:
        print(p["n"], p["media"], p["menor"], p["maior"], p["teste_inteiro"], p["diferenca"], p["classes"])


if __name__ == "__main__":
    main()
