#!/usr/bin/env python3
"""Arma los flujos de n8n que avisan por Telegram: fallas, servidor y AdGuard.

Uso: armar.py <chat_id_de_telegram> <carpeta_de_salida>
Los flujos se importan con `n8n import:workflow` y se publican con
`n8n publish:workflow`. Si después se editan desde el panel de n8n, lo que vale
es lo que está en n8n; estos archivos son el punto de partida para rehacerlos.
"""
import json
import pathlib
import sys
import uuid

AQUI = pathlib.Path(__file__).parent
chat_id, salida = sys.argv[1], pathlib.Path(sys.argv[2])
CRED = {
    "telegramApi": {"id": "credTelegramNotic1", "name": "Telegram Noticias de la casa"},
    "httpBasicAuth": {"id": "credAdguardPanel1", "name": "AdGuard (panel)"},
}
ID_AVISO = "avisoFallasPodcast"  # flujo que avisa las fallas
HTTP = "n8n-nodes-base.httpRequest"
CODIGO = "n8n-nodes-base.code"


def nid(nombre):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "opendev-n8n/" + nombre))


def codigo(ruta, antes=""):
    return antes + (AQUI / ruta).read_text()


def nodo(nombre, tipo, version, x, y, parametros, **extra):
    return {"name": nombre, "type": tipo, "typeVersion": version, "position": [x, y], "parameters": parametros, **extra}


def telegram_texto(nombre, x, y, texto):
    return nodo(nombre, "n8n-nodes-base.telegram", 1.2, x, y,
                {"resource": "message", "operation": "sendMessage", "chatId": chat_id, "text": texto,
                 "additionalFields": {"appendAttribution": False, "parse_mode": "HTML", "disable_web_page_preview": True}},
                credentials={"telegramApi": CRED["telegramApi"]}, retryOnFail=True, maxTries=3, waitBetweenTries=5000)


def cerrar(id_, nombre, prefijo, nodos, conexiones, aviso=True):
    for x in nodos:
        x["id"] = nid(prefijo + "/" + x["name"])
    con = {}
    for a, b, *resto in conexiones:
        salida_n = resto[0] if resto else 0
        salidas = con.setdefault(a, {"main": [[]]})["main"]
        while len(salidas) <= salida_n:
            salidas.append([])
        salidas[salida_n].append({"node": b, "type": "main", "index": 0})
    ajustes = {"executionOrder": "v1", "timezone": "America/Santiago"}
    if aviso:
        ajustes["errorWorkflow"] = ID_AVISO
    return {"id": id_, "name": nombre, "nodes": nodos, "connections": con, "active": False, "settings": ajustes}


def diario(hora, minuto, nombre="Cada mañana", x=0, y=0):
    return nodo(nombre, "n8n-nodes-base.scheduleTrigger", 1.2, x, y,
                {"rule": {"interval": [{"field": "days", "daysInterval": 1, "triggerAtHour": hora, "triggerAtMinute": minuto}]}})


def aviso():
    limpio = "($json.execution.error.message || '').slice(0, 600).replace(/&/g, '&amp;').replace(/</g, '&lt;')"
    nodos = [
        nodo("Si un flujo falla", "n8n-nodes-base.errorTrigger", 1, 0, 0, {}),
        telegram_texto("Avisar por Telegram", 220, 0,
                       "=⚠️ Falló «{{ $json.workflow.name }}».\nPaso: {{ $json.execution.lastNodeExecuted }}\n{{ %s }}" % limpio),
    ]
    return cerrar(ID_AVISO, "Aviso de fallas", "aviso", nodos, [("Si un flujo falla", "Avisar por Telegram")], aviso=False)


def vigilancia():
    dominios = "return ['lucas.opendev.cl', 'opendev.cl', 'dns.opendev.cl'].map((host) => ({ json: { host } }));"
    nodos = [
        nodo("Cada 5 minutos", "n8n-nodes-base.scheduleTrigger", 1.2, 0, 0,
             {"rule": {"interval": [{"field": "minutes", "minutesInterval": 5}]}}),
        nodo("Probar ahora", "n8n-nodes-base.manualTrigger", 1, 0, 200, {}),
        diario(9, 10, "Cada día a las 9:10", 0, 400),
        nodo("Sitios", CODIGO, 2, 220, 0, {"jsCode": codigo("servidor/sitios.js")}),
        nodo("Revisar sitio", HTTP, 4.2, 440, 0, {
            "url": "={{ $json.url }}",
            "options": {"timeout": 15000,
                        "response": {"response": {"fullResponse": True, "neverError": True, "responseFormat": "text"}}},
        }, onError="continueRegularOutput"),
        nodo("Evaluar", CODIGO, 2, 660, 0, {"jsCode": codigo("servidor/evaluar.js")}),
        nodo("Dominios", CODIGO, 2, 220, 400, {"jsCode": "// Dominios con certificado que se revisan una vez al día.\n" + dominios}),
        nodo("Leer certificado", HTTP, 4.2, 440, 400, {
            "url": "=http://ayudante:8080/certificado?host={{ $json.host }}",
            "options": {"timeout": 20000, "response": {"response": {"neverError": True, "responseFormat": "json"}}},
        }, onError="continueRegularOutput"),
        nodo("Revisar certificados", CODIGO, 2, 660, 400, {"jsCode": codigo("servidor/certificados.js")}),
        telegram_texto("Avisar por Telegram", 900, 200, "={{ $json.texto }}"),
    ]
    con = [("Cada 5 minutos", "Sitios"), ("Probar ahora", "Sitios"), ("Probar ahora", "Dominios"),
           ("Cada día a las 9:10", "Dominios"), ("Sitios", "Revisar sitio"), ("Revisar sitio", "Evaluar"),
           ("Evaluar", "Avisar por Telegram"), ("Dominios", "Leer certificado"),
           ("Leer certificado", "Revisar certificados"), ("Revisar certificados", "Avisar por Telegram")]
    return cerrar("vigilanciaServidor", "Vigilancia del servidor", "vigilancia", nodos, con)


def adguard():
    nodos = [
        diario(8, 30, "Cada día a las 8:30"),
        nodo("Probar ahora", "n8n-nodes-base.manualTrigger", 1, 0, 200, {}),
        nodo("Leer estadísticas", HTTP, 4.2, 220, 100, {
            "url": "http://adguard/control/stats",
            "authentication": "genericCredentialType", "genericAuthType": "httpBasicAuth",
            "options": {"timeout": 20000},
        }, credentials={"httpBasicAuth": CRED["httpBasicAuth"]}, retryOnFail=True, maxTries=2, waitBetweenTries=5000),
        nodo("Armar resumen", CODIGO, 2, 440, 100, {"jsCode": codigo("servidor/adguard.js")}),
        telegram_texto("Enviar a Telegram", 660, 100, "={{ $json.texto }}"),
    ]
    con = [("Cada día a las 8:30", "Leer estadísticas"), ("Probar ahora", "Leer estadísticas"),
           ("Leer estadísticas", "Armar resumen"), ("Armar resumen", "Enviar a Telegram")]
    return cerrar("resumenAdguard", "Resumen diario de AdGuard", "adguard", nodos, con)


salida.mkdir(parents=True, exist_ok=True)
flujos = {"aviso": aviso(), "vigilancia": vigilancia(), "adguard": adguard()}
for k, f in flujos.items():
    (salida / (k + ".json")).write_text(json.dumps(f, ensure_ascii=False, indent=1))
    print(k, len(f["nodes"]), "nodos")
