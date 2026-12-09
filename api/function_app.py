import json
import os
import re
import unicodedata

import azure.functions as func
from azure.data.tables import TableServiceClient

from menus import MENUS

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

TABLE = "pedidos"
PARTITION = "pedido"
_table = None


def table():
    global _table
    if _table is None:
        svc = TableServiceClient.from_connection_string(os.environ["STORAGE_CONNECTION_STRING"])
        svc.create_table_if_not_exists(TABLE)
        _table = svc.get_table_client(TABLE)
    return _table


def row_key(nombre: str) -> str:
    s = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "sin-nombre"


def reply(body, status=200):
    return func.HttpResponse(json.dumps(body, ensure_ascii=False), status_code=status,
                             mimetype="application/json")


@app.route(route="menus", methods=["GET"])
def get_menus(req: func.HttpRequest) -> func.HttpResponse:
    return reply(MENUS)


@app.route(route="pedidos", methods=["GET", "POST", "DELETE"])
def pedidos(req: func.HttpRequest) -> func.HttpResponse:
    try:
        return _pedidos(req)
    except Exception as e:  # muestra la causa real en vez de un 500 vacío
        return reply({"error": f"{type(e).__name__}: {e}"}, 500)


def _pedidos(req: func.HttpRequest) -> func.HttpResponse:
    t = table()

    if req.method == "GET":
        items = [{"nombre": e["Nombre"], "menu": e["Menu"], "opcion": e["Opcion"],
                  "fecha": e["Timestamp"].isoformat() if e.get("Timestamp") else None}
                 for e in t.query_entities(f"PartitionKey eq '{PARTITION}'")]
        items.sort(key=lambda x: x["fecha"] or "")
        return reply(items)

    if req.method == "POST":
        try:
            data = req.get_json()
            nombre = str(data.get("nombre", "")).strip()[:60]
            menu_id = int(data.get("menu"))
            opcion = str(data.get("opcion", "")).strip()
        except Exception:
            return reply({"error": "Datos inválidos"}, 400)
        menu = next((m for m in MENUS if m["id"] == menu_id), None)
        if not nombre or not menu or opcion not in menu["opciones"]:
            return reply({"error": "Escribe tu nombre y escoge menú y opción"}, 400)
        t.upsert_entity({"PartitionKey": PARTITION, "RowKey": row_key(nombre),
                         "Nombre": nombre, "Menu": menu_id, "Opcion": opcion})
        return reply({"ok": True})

    nombre = (req.params.get("nombre") or "").strip()
    if not nombre:
        return reply({"error": "Falta el nombre"}, 400)
    try:
        t.delete_entity(PARTITION, row_key(nombre))
    except Exception:
        pass
    return reply({"ok": True})
