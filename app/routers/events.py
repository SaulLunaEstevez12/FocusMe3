from fastapi import APIRouter
from ..db import get_cursor

router = APIRouter(tags=["events"])

@router.post("")
def add_event(payload: dict):
    with get_cursor(commit=True) as cur:
        cur.execute("""INSERT INTO dbo.Eventos(id_sesion, id_usuario, tipo, payload_json)
                        VALUES (%s, %s, %s, %s);""", (
                          payload.get("id_sesion"),
                          payload.get("id_usuario"),
                          payload.get("tipo", "LOG"),
                          payload.get("payload_json")))
    return {"ok": True}
