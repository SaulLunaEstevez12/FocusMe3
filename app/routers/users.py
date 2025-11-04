from fastapi import APIRouter, HTTPException, Path
from ..db import get_cursor
from ..schemas import UserCreate, UserSettings

router = APIRouter(tags=["users"])

@router.post("")
def create_user(body: UserCreate):
    with get_cursor(commit=True) as cur:
        try:
            cur.execute("""INSERT INTO dbo.Usuarios(username, correo, display_name, password_hash)
                            VALUES (%s, %s, %s, %s);""", (body.username, body.correo, body.display_name, body.password))
            cur.execute("SELECT SCOPE_IDENTITY() AS id;")
            rid = cur.fetchone()["id"]
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))
    return {"ok": True, "id_usuario": rid}

@router.get("/{id_usuario}/settings")
def get_settings(id_usuario: int = Path(...)):
    with get_cursor() as cur:
        cur.execute("SELECT umbral_cuello_deg, sensibilidad_seg FROM dbo.AjustesUsuario WHERE id_usuario=%s;", (id_usuario,))
        row = cur.fetchone()
    if not row:
        return {"ok": True, "umbral_cuello_deg": 20.0, "sensibilidad_seg": 3}
    return {"ok": True, **row}

@router.put("/{id_usuario}/settings")
def put_settings(body: UserSettings, id_usuario: int = Path(...)):
    with get_cursor(commit=True) as cur:
        cur.execute("""IF EXISTS(SELECT 1 FROM dbo.AjustesUsuario WHERE id_usuario=%s)
                           UPDATE dbo.AjustesUsuario
                              SET umbral_cuello_deg=%s, sensibilidad_seg=%s
                            WHERE id_usuario=%s
                         ELSE
                           INSERT INTO dbo.AjustesUsuario(id_usuario, umbral_cuello_deg, sensibilidad_seg)
                           VALUES(%s, %s, %s);""", (id_usuario, body.umbral_cuello_deg, body.sensibilidad_seg, id_usuario,
                                                       id_usuario, body.umbral_cuello_deg, body.sensibilidad_seg))
    return {"ok": True}
