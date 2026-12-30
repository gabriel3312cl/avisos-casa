// Compara cada respuesta con lo esperado y decide si hay que avisar.
// Avisa cuando un sitio falla dos revisiones seguidas (10 minutos) y cuando
// vuelve. Con "Probar ahora" manda el estado completo.
const FALLAS_PARA_AVISAR = 2;
const sitios = $('Sitios').all();
const respuestas = $input.all();
// Solo es prueba si la ejecución partió del botón "Probar ahora".
let manual = false;
try { manual = $('Probar ahora').isExecuted; } catch (e) { manual = false; }
const memoria = $getWorkflowStaticData('global');
memoria.fallas = memoria.fallas || {};
const esc = (t) => String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const lineas = [];
for (let i = 0; i < sitios.length; i++) {
  const s = sitios[i].json;
  const r = (respuestas[i] || {}).json || {};
  const codigo = r.statusCode || 0;
  const bien = codigo === s.espera;
  const detalle = bien ? '' : (codigo ? 'respondió ' + codigo : 'sin respuesta' + (r.error ? ': ' + String(r.error.message || r.error).slice(0, 120) : ''));
  const antes = memoria.fallas[s.nombre] || 0;
  if (bien) {
    if (antes >= FALLAS_PARA_AVISAR) lineas.push('✅ ' + s.nombre + ' volvió a responder.');
    else if (manual) lineas.push('✅ ' + s.nombre);
    memoria.fallas[s.nombre] = 0;
  } else {
    memoria.fallas[s.nombre] = antes + 1;
    if (manual || antes + 1 === FALLAS_PARA_AVISAR) lineas.push('🔴 ' + s.nombre + ' no responde (' + esc(detalle) + ').');
  }
}
if (!lineas.length) return [];
return [{ json: { texto: (manual ? 'Estado del servidor (prueba):\n' : 'Servidor opendev:\n') + lineas.join('\n') } }];
