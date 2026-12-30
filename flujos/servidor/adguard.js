// Arma el resumen diario de AdGuard (últimas 24 horas).
const d = $input.first().json;
const total = d.num_dns_queries || 0, bloqueadas = d.num_blocked_filtering || 0;
const n = (x) => Number(x).toLocaleString('es-CL');
const pct = total ? ((bloqueadas / total) * 100).toFixed(1).replace('.', ',') : '0';
const esc = (t) => String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const top = (d.top_blocked_domains || []).slice(0, 8).map((o) => { const k = Object.keys(o)[0]; return '• ' + esc(k) + ' — ' + n(o[k]); });
let texto = '<b>AdGuard, últimas 24 horas</b>\n' + n(total) + ' consultas, ' + n(bloqueadas) + ' bloqueadas (' + pct + '%).';
if (top.length) texto += '\n\nLo más bloqueado:\n' + top.join('\n');
if (!total) texto += '\n\n⚠️ No hubo consultas: revisa que la casa siga usando este DNS.';
return [{ json: { texto } }];
