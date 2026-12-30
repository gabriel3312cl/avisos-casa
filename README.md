# Avisos de la casa

Avisos por Telegram del servidor, de los flujos de n8n y de la red de la casa.

| Aviso | Dónde corre | Cuándo |
|---|---|---|
| Vigilancia del servidor (`vigilanciaServidor`) | n8n en el servidor | Cada 5 minutos; escribe solo si algo falla o se recupera. Certificados, una vez al día a las 9:10 |
| Aviso de fallas (`avisoFallasPodcast`) | n8n en el servidor | Cuando falla cualquier flujo que lo tenga como flujo de error |
| Resumen de AdGuard (`resumenAdguard`) | n8n en el servidor | Todos los días a las 8:30 |
| Equipo nuevo en la red (`equipo-nuevo`) | Raspberry Pi | Cada 5 minutos; escribe si ve una MAC desconocida |

Es un proyecto personal, hecho para una casa y publicado como respaldo. Los dominios, los nombres de contenedores y la red son los míos: para usarlo hay que [adaptarlo](#adaptarlo). Úsalo solo en redes y equipos tuyos.

## Estructura

    flujos/armar.py    arma los tres flujos de n8n como JSON
    flujos/servidor/   código de los nodos de esos flujos
    pi/                script, servicio y timer de equipo-nuevo

## Requisitos

- Python 3, sin paquetes adicionales.
- Un bot de Telegram y el id del chat que recibe los avisos.
- Para los flujos: n8n en Docker Compose, con una credencial de Telegram y otra HTTP Basic para el panel de AdGuard Home.
- Para `equipo-nuevo`: Linux con systemd e `ip`. Con `avahi-resolve` el aviso incluye además el nombre del equipo.

La vigilancia de certificados consulta un servicio propio, `ayudante`, que no está en este repositorio. Debe responder a `GET /certificado?host=<dominio>` con un JSON que tenga `host`, `dias` (días que quedan, como número) y `vence`, o `error` si no pudo leerlo.

## Adaptarlo

| Qué | Dónde |
|---|---|
| Sitios vigilados y código que deben responder | `flujos/servidor/sitios.js` |
| Dominios con certificado | `vigilancia()` en `flujos/armar.py` |
| Id y nombre de las credenciales de n8n | `CRED` en `flujos/armar.py` |
| Dirección de AdGuard Home | `adguard()` en `flujos/armar.py` |
| Zona horaria | `cerrar()` en `flujos/armar.py` |
| Red e interfaz que se revisan | `RED` e `INTERFAZ` en `pi/equipo-nuevo` |

## Publicar los flujos

En estos comandos, `aws` es el alias SSH del servidor y `/opt/opendev` la carpeta de su Docker Compose.

```bash
python3 -I flujos/armar.py "$(ssh aws 'sudo cat /opt/opendev/secretos/telegram_chat')" salida
```

```bash
tar -C salida -cf - . | ssh aws 'cd /opt/opendev && sudo docker compose exec -T n8n sh -c "rm -rf /tmp/imp; mkdir /tmp/imp; tar -C /tmp/imp -xf -; n8n import:workflow --separate --input=/tmp/imp; rm -rf /tmp/imp; for i in avisoFallasPodcast vigilanciaServidor resumenAdguard; do n8n publish:workflow --id=\$i; done"'
```

`salida/` lleva el id del chat y Git la ignora.

## Instalar en la Pi

`equipo-nuevo` va en `/usr/local/sbin/` (modo 755) y los otros dos en `/etc/systemd/system/`; después `systemctl daemon-reload` y `systemctl enable --now equipo-nuevo.timer`.

Configuración en `/etc/equipo-nuevo.env` (solo root, modo 600): `TOKEN=` y `CHAT=`. Los equipos conocidos quedan en `/var/lib/equipo-nuevo/conocidos.json`; borrar una entrada hace que vuelva a avisar.

## Licencia

[MIT](LICENSE).
