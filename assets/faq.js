(function () {
  var PARADA = new Set("a al algo como con cual cuales cuanto de del el ella en es esta este la las lo los me mi mis o para por que se si su sus un una y yo hago puedo quiero tengo".split(" "));
  function tokenizar(t) {
    t = t.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
    return t.split(/[^a-z0-9]+/).filter(function (w) { return w && !PARADA.has(w); });
  }
  var cuadro = document.getElementById("faq-q"), salida = document.getElementById("faq-out"), idx;
  function vec(tokens) {
    var tf = {}, v = {}, n = 0, w;
    tokens.forEach(function (t) { if (idx.idf[t] !== undefined) tf[t] = (tf[t] || 0) + 1; });
    for (w in tf) { v[w] = tf[w] * idx.idf[w]; n += v[w] * v[w]; }
    n = Math.sqrt(n) || 1; for (w in v) v[w] /= n; return v;
  }
  function buscar(q) {
    var qv = vec(tokenizar(q)), res = idx.vectores.map(function (d, i) {
      var s = 0; for (var w in qv) if (d[w]) s += qv[w] * d[w]; return [s, i];
    }).sort(function (a, b) { return b[0] - a[0]; }).slice(0, 3).filter(function (r) { return r[0] >= 0.12; });
    return res;
  }
  function pintar() {
    var q = cuadro.value.trim(); salida.textContent = "";
    if (!q) { salida.textContent = "Escribe una pregunta, por ejemplo: «perdí mi tarjeta»."; return; }
    var r = buscar(q);
    if (!r.length) { salida.textContent = "No encontré una respuesta parecida. Este asistente solo conoce 10 preguntas de ejemplo."; return; }
    r.forEach(function (x, k) {
      var f = idx.faq[x[1]], d = document.createElement("div"); d.className = "card"; d.style.marginBottom = "10px";
      var h = document.createElement("h3"); h.textContent = f.pregunta; var p = document.createElement("p"); p.textContent = f.respuesta;
      var s = document.createElement("p"); s.className = "note"; s.textContent = "Parecido: " + x[0].toFixed(2).replace(".", ",") + (k === 0 ? " (mejor coincidencia)" : "");
      d.appendChild(h); d.appendChild(p); d.appendChild(s); salida.appendChild(d);
    });
  }
  fetch("assets/faq_indice.json").then(function (r) { return r.json(); }).then(function (j) { idx = j; cuadro.disabled = false; pintar(); cuadro.addEventListener("input", pintar); })
    .catch(function () { salida.textContent = "No se pudo cargar el índice."; });
})();
