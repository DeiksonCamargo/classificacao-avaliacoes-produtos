(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };
  var CLASSES = ["positivo", "negativo", "neutro", "misto"];
  function num(v, casas) { return v.toLocaleString("pt-BR", { minimumFractionDigits: casas, maximumFractionDigits: casas }); }
  function f(v) { return num(v, 2); }
  function tabela(cab, linhas) {
    return "<table><thead><tr>" + cab.map(function (c) { return '<th scope="col">' + c + "</th>"; }).join("") + "</tr></thead><tbody>" +
      linhas.map(function (l) { return "<tr>" + l.map(function (c) { return "<td>" + c + "</td>"; }).join("") + "</tr>"; }).join("") + "</tbody></table>";
  }

  function resposta(d) {
    var todos = d.curva[d.curva.length - 1], llm = d.llm.f1.macro, achou = d.curva.filter(function (p) { return p.n === d.alcanca; })[0];
    if (!achou) {
      return ["Nem com " + num(todos.n, 0) + " exemplos o modelo clássico alcançou o LLM.",
        "Numa nota de 0 a 1 que pesa as quatro classes por igual (F1 macro), o LLM fez " + f(llm) + " sem nenhum exemplo. O clássico, com todos, fez " + f(todos.media) + "." +
        (todos.diferenca[1] < 0 ? "" : " Nesta amostra, a diferença não é grande o bastante para separar os dois.")];
    }
    return ["Com " + num(achou.n, 0) + " exemplos etiquetados, o modelo clássico alcança o LLM.",
      "Numa nota de 0 a 1 que pesa as quatro classes por igual (F1 macro), o clássico fez " + f(achou.media) + " e o LLM, sem exemplos, " + f(llm) + "." +
      (achou.diferenca[0] <= 0 ? " Nesse tamanho, a diferença é pequena demais para separar os dois." : "")];
  }

  function desenhar(d) {
    var L = Math.max(280, Math.min(960, $("curva").clientWidth || 960)), estreito = L < 600, A = estreito ? 340 : 420, e = estreito ? 30 : 52, dir = estreito ? 8 : 24, folga = estreito ? 18 : 24, topo = 16, base = 56, regra = d.pisos.regra.macro, llm = d.llm.f1.macro;
    var menor = Math.floor(Math.min.apply(null, d.curva.map(function (p) { return p.menor; }).concat(regra)) * 10) / 10;
    var n0 = Math.log(d.curva[0].n), n1 = Math.log(d.curva[d.curva.length - 1].n);
    var x = function (n) { return e + folga + (L - e - dir - 2 * folga) * (Math.log(n) - n0) / (n1 - n0); };
    var y = function (v) { return topo + (A - topo - base) * (1 - v) / (1 - menor); };
    var s = "";
    for (var v = menor; v <= 1.001; v += 0.1) {
      s += '<line class="grade" x1="' + e + '" x2="' + (L - dir) + '" y1="' + y(v) + '" y2="' + y(v) + '"/><text x="' + (e - 10) + '" y="' + (y(v) + 4) + '" text-anchor="end">' + num(v, 1) + "</text>";
    }
    var pontos = function (campo) { return d.curva.map(function (p) { return x(p.n) + "," + y(p[campo]); }); };
    s += '<polygon class="faixa" points="' + pontos("maior").concat(pontos("menor").reverse()).join(" ") + '"/>';
    s += '<line class="regra" x1="' + e + '" x2="' + (L - dir) + '" y1="' + y(regra) + '" y2="' + y(regra) + '"/><text x="' + (L - dir) + '" y="' + (y(regra) - 7) + '" text-anchor="end">Lista de palavras ' + f(regra) + "</text>";
    s += '<line class="llm" x1="' + e + '" x2="' + (L - dir) + '" y1="' + y(llm) + '" y2="' + y(llm) + '"/><text class="valor" x="' + (e + 8) + '" y="' + (y(llm) - 8) + '">LLM sem exemplos ' + f(llm) + "</text>";
    s += '<polyline class="classico" points="' + pontos("media").join(" ") + '"/>';
    d.curva.forEach(function (p, i) {
      var dica = num(p.n, 0) + " exemplos\nF1 médio " + f(p.media) + "\nde " + f(p.menor) + " a " + f(p.maior);
      s += '<circle class="ponto" cx="' + x(p.n) + '" cy="' + y(p.media) + '" r="5"/><text class="valor" x="' + x(p.n) + '" y="' + (y(p.media) + 22) + '" text-anchor="middle">' + f(p.media) + "</text>" +
        '<text x="' + x(p.n) + '" y="' + (A - 30) + '" text-anchor="middle">' + num(p.n, 0) + "</text>" +
        '<circle class="alvo" tabindex="0" cx="' + x(p.n) + '" cy="' + y(p.media) + '" r="18" data-dica="' + dica + '" aria-label="' + dica.replace(/\n/g, ", ") + '"/>';
    });
    s += '<text x="' + (L / 2) + '" y="' + (A - 6) + '" text-anchor="middle">' + (estreito ? "Exemplos no treino (escala log.)" : "Exemplos etiquetados usados no treino (escala logarítmica)") + "</text>";
    $("curva").innerHTML = '<svg viewBox="0 0 ' + L + " " + A + '" role="group" aria-label="F1 do modelo clássico por número de exemplos, contra o LLM">' + s + "</svg>";
  }

  function ligarDica() {
    var dica = $("dica");
    var mostra = function (ev) {
      var alvo = ev.target.closest && ev.target.closest("[data-dica]");
      if (!alvo) { dica.hidden = true; return; }
      var r = alvo.getBoundingClientRect();
      dica.textContent = alvo.getAttribute("data-dica");
      dica.hidden = false;
      dica.style.left = Math.min(innerWidth - dica.offsetWidth - 8, r.left) + "px";
      dica.style.top = Math.max(8, r.top - dica.offsetHeight - 6) + "px";
    };
    ["pointerover", "focusin"].forEach(function (t) { $("curva").addEventListener(t, mostra); });
    ["pointerleave", "focusout"].forEach(function (t) { $("curva").addEventListener(t, function () { dica.hidden = true; }); });
    addEventListener("scroll", function () { dica.hidden = true; }, { passive: true });
  }

  function montar(d) {
    var todos = d.curva[d.curva.length - 1], r = resposta(d);
    $("resposta").textContent = r[0];
    $("detalhe").textContent = r[1];
    desenhar(d);
    var largura = $("curva").clientWidth;
    addEventListener("resize", function () {
      if ($("curva").clientWidth !== largura) { largura = $("curva").clientWidth; desenhar(d); }
    });
    ligarDica();
    $("nota-curva").textContent = "Os dois são medidos nas mesmas " + num(d.tamanhos.amostra, 0) + " avaliações, fora do treino. Cada tamanho menor que o total foi sorteado 5 vezes.";
    $("t-curva").innerHTML = tabela(["Exemplos", "F1 médio", "Pior", "Melhor", "Diferença para o LLM (95%)", "No teste inteiro"], d.curva.map(function (p) {
      return [num(p.n, 0), f(p.media), f(p.menor), f(p.maior), f(p.diferenca[0]) + " a " + f(p.diferenca[1]), f(p.teste_inteiro)];
    }));
    var piorClassico = CLASSES.slice().sort(function (a, b) { return todos.classes[a] - todos.classes[b]; })[0];
    var piorLlm = CLASSES.slice().sort(function (a, b) { return d.llm.f1[a] - d.llm.f1[b]; })[0];
    $("l-classes").textContent = piorClassico === piorLlm ? "Os dois têm mais dificuldade com a classe " + piorLlm + "."
      : "O clássico tem mais dificuldade com a classe " + piorClassico + "; o LLM, com a classe " + piorLlm + ".";
    $("t-por-classe").innerHTML = tabela(["Classe", "Avaliações na base", "Clássico com " + num(d.curva[2].n, 0), "Clássico com " + num(todos.n, 0), "LLM"], CLASSES.map(function (c) {
      return [c[0].toUpperCase() + c.slice(1), num(d.classes[c], 0), f(d.curva[2].classes[c]), f(todos.classes[c]), f(d.llm.f1[c])];
    }));
    $("l-custo").textContent = "O LLM sairia por cerca de US$ " + num(d.llm.dolares_por_mil, 2) + " a cada 1.000 avaliações. O clássico, depois de treinado, roda num computador comum e classifica 1.000 em " +
      num(Math.max(todos.segundos_por_texto * 1000, 0.1), 1) + " segundos. O caro dele é ter gente etiquetando.";
    var etiquetar = function () {
      var s = Math.max(1, +$("segundos").value || 30);
      $("t-etiquetar").innerHTML = tabela(["Exemplos", "Horas de etiquetagem", "F1 do clássico"], d.curva.map(function (p) { return [num(p.n, 0), num(p.n * s / 3600, 1), f(p.media)]; }));
    };
    $("segundos").addEventListener("input", etiquetar);
    etiquetar();
    $("l-como").textContent = "Separei " + num(d.tamanhos.teste, 0) + " avaliações para teste antes de qualquer ajuste. O clássico é TF-IDF com regressão logística. A instrução do LLM foi conferida em 100 avaliações do treino e fixada antes do teste.";
  }

  fetch("dados.json").then(function (r) {
    if (!r.ok) throw new Error(r.status);
    return r.json();
  }).then(function (d) {
    $("estado").hidden = true;
    $("conteudo").hidden = false;
    montar(d);
  }).catch(function () {
    $("estado").hidden = false;
    $("conteudo").hidden = true;
    $("estado").textContent = "Não foi possível carregar os dados. Recarregue a página para tentar de novo.";
  });
})();
