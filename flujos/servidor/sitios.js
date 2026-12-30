// SITIOS QUE SE VIGILAN cada cinco minutos. "espera" es el código que debe
// responder. Los que parten con http://nombre son contenedores del servidor.
const sitios = [
  ['Lucas (web pública)',      'https://lucas.opendev.cl/', 200],
  ['Web opendev.cl',           'https://opendev.cl/', 200],
  ['DNS cifrado (AdGuard)',    'https://dns.opendev.cl/dns-query?dns=AAABAAABAAAAAAAAB2V4YW1wbGUDY29tAAABAAE', 200],
  ['Lucas (contenedor)',       'http://lucas:8080/', 200],
  ['AdGuard (contenedor)',     'http://adguard/login.html', 200],
];
return sitios.map(([nombre, url, espera]) => ({ json: { nombre, url, espera } }));
