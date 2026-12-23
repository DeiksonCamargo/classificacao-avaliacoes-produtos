"""Cliente que usa o Claude Code instalado no computador, com o login do plano, no lugar da API (decisão 0002).

Tem a mesma forma do SDK (`messages.create`), então a avaliação não muda. Cada pedido é um processo novo, sem
ferramentas, sem configurações do usuário e sem memória do pedido anterior.
"""
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from types import SimpleNamespace


class FalhaNoClaudeCode(RuntimeError):
    pass


def _executavel():
    padrao = Path.home() / ".local" / "bin" / ("claude.exe" if os.name == "nt" else "claude")
    return str(padrao) if padrao.exists() else shutil.which("claude") or "claude"


class ClienteClaudeCode:
    def __init__(self, executavel=None, rodar=subprocess.run):
        self._executavel, self._rodar, self.messages = executavel or _executavel(), rodar, self
        if self._executavel.lower().endswith((".cmd", ".bat", ".ps1")):
            raise FalhaNoClaudeCode("O atalho do npm corta instruções com mais de uma linha; use o claude.exe.")
        self._pasta = tempfile.gettempdir()  # fora do projeto, para não carregar arquivos dele

    def create(self, *, model, system, messages, output_config, max_tokens=None):
        # max_tokens não existe aqui: quem limita é o próprio Claude Code.
        comando = [self._executavel, "-p", "--model", model, "--effort", output_config["effort"],
                   "--system-prompt", system, "--json-schema", json.dumps(output_config["format"]["schema"]),
                   "--output-format", "json", "--tools", "", "--setting-sources", "", "--strict-mcp-config",
                   "--disable-slash-commands", "--no-session-persistence"]
        ambiente = {k: v for k, v in os.environ.items() if k not in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN")}
        r = self._rodar(comando, input=messages[0]["content"], capture_output=True, text=True, encoding="utf-8",
                        cwd=self._pasta, env=ambiente, timeout=300)
        try:
            d = json.loads(r.stdout)
        except json.JSONDecodeError as erro:
            raise FalhaNoClaudeCode(f"saída inesperada: {(r.stdout or r.stderr)[:200]}") from erro
        if r.returncode or d["is_error"]:
            raise FalhaNoClaudeCode(str(d.get("result") or r.stderr)[:300])
        if set(d["modelUsage"]) != {model}:
            raise FalhaNoClaudeCode(f"pedi {model} e respondeu {sorted(d['modelUsage'])}")
        dados, uso = d.get("structured_output"), d["usage"]
        parada = "end_turn" if dados is not None else d["stop_reason"]
        if dados is None and parada in ("end_turn", "tool_use"):
            parada = "sem_formato"
        entrada = sum(uso.get(c) or 0 for c in
                      ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
        return SimpleNamespace(
            stop_reason=parada,
            content=[SimpleNamespace(type="text", text=json.dumps(dados, ensure_ascii=False) if dados else "")],
            usage=SimpleNamespace(input_tokens=entrada, output_tokens=uso["output_tokens"]))
