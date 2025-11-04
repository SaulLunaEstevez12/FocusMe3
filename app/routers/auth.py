from fastapi import APIRouter, HTTPException, Query
from ..db import get_cursor

router = APIRouter(tags=["auth"])

@router.get("/auth")
def auth(user: str = Query(...), pass_: str = Query(..., alias="pass")):
    with get_cursor() as cur:
        cur.execute(
            """SELECT TOP 1 id_usuario, display_name
                 FROM dbo.Usuarios
                 WHERE is_active=1
                   AND (username=%s OR correo=%s)
                   AND password_hash=%s""", (user, user, pass_))
        row = cur.fetchone()
    if not row:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"ok": True, "id_usuario": row["id_usuario"], "display_name": row.get("display_name")}
