(async function () {
  const raiz = document.getElementById('simulador');
  if (!raiz) return;
  let datos;
  try { datos = await (await fetch('assets/curva_revision.json')).json(); }
  catch (e) { raiz.querySelector('.salida').textContent = 'No se pudieron cargar los datos del simulador.'; return; }
  const sup = datos.modelos.supervisado, nosup = datos.modelos.no_supervisado;
  const rango = raiz.querySelector('input[type=range]');
  rango.max = sup.length - 1; rango.value = sup.findIndex(p => p.fraccion === 0.01);
  const fmt = n => n.toLocaleString('es-ES');
  function fila(nombre, p, clase) {
    return '<div class="kv"><strong>' + nombre + '</strong><span>' + p.fraudes + ' de ' + datos.fraudes_prueba +
      ' fraudes hallados · precisión ' + (p.precision * 100).toFixed(1).replace('.', ',') + ' %</span></div>' +
      '<div class="bar ' + clase + '" role="img" aria-label="' + nombre + ': ' + (p.recall * 100).toFixed(0) + ' por ciento de los fraudes">' +
      '<div style="width:' + Math.max(p.recall * 100, 4) + '%">' + (p.recall * 100).toFixed(0) + ' %</div></div>';
  }
  function pintar() {
    const i = +rango.value, a = sup[i], b = nosup[i];
    raiz.querySelector('.salida').innerHTML =
      '<p><strong>Si el equipo revisa el ' + (a.fraccion * 100).toFixed(2).replace('.', ',') + ' % de las transacciones (' +
      fmt(a.revisados) + ' casos de ' + fmt(datos.transacciones_prueba) + '):</strong></p>' +
      fila('Modelo supervisado', a, '') + fila('Modelo no supervisado', b, 'b2');
  }
  rango.addEventListener('input', pintar); pintar();
})();
