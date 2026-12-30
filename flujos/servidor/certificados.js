// Avisa si a un certificado le quedan pocos días (se renuevan solos cerca de
// los 30 días; si baja de 15 es que la renovación está fallando).
const DIAS_MINIMOS = 15;
// Solo es prueba si la ejecución partió del botón "Probar ahora".
let manual = false;
try { manual = $('Probar ahora').isExecuted; } catch (e) { manual = false; }
const esc = (t) => String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const lineas = [];
for (const it of $input.all()) {
  const c = it.json;
  if (c.error || typeof c.dias !== 'number') lineas.push('🔴 Certificado de ' + (c.host || '?') + ': no se pudo leer (' + esc(String(c.error && (c.error.message || c.error)).slice(0, 120)) + ').');
  else if (c.dias < DIAS_MINIMOS) lineas.push('🟠 Al certificado de ' + c.host + ' le quedan ' + c.dias + ' días (vence el ' + c.vence + ').');
  else if (manual) lineas.push('✅ ' + c.host + ': ' + c.dias + ' días (vence el ' + c.vence + ')');
}
if (!lineas.length) return [];
return [{ json: { texto: (manual ? 'Certificados (prueba):\n' : 'Certificados del servidor:\n') + lineas.join('\n') } }];
