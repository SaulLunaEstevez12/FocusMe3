from fastapi import APIRouter, HTTPException, Query, Path
from ..db import get_cursor
from ..schemas import SessionStart, SessionFinish

router = APIRouter(tags=["sessions"])

@router.post("/start")
def start_session(body: SessionStart):
    with get_cursor(commit=True) as cur:
        cur.execute("""INSERT INTO dbo.Sesiones(id_usuario, validation_source, device_name, device_mac)
                        VALUES (%s, %s, %s, %s);""", (body.id_usuario, body.validation_source, body.device_name, body.device_mac))
        cur.execute("SELECT SCOPE_IDENTITY() AS id;")
        rid = cur.fetchone()["id"]
        cur.execute("SELECT CONVERT(varchar(19), fecha_inicio, 126) AS fecha_inicio FROM dbo.Sesiones WHERE id_sesion=%s;", (rid,))
        start_at = cur.fetchone()["fecha_inicio"]
    return {"ok": True, "id_sesion": rid, "fecha_inicio": start_at}

@router.post("/{id_sesion}/finish")
def finish_session(body: SessionFinish, id_sesion: int = Path(...)):
    with get_cursor(commit=True) as cur:
        cur.execute("""UPDATE dbo.Sesiones
                          SET fecha_fin = SYSUTCDATETIME(),
                              valid_minutes=%s,
                              alerts=%s,
                              ssid=%s,
                              estado='finished'
                        WHERE id_sesion=%s;""", (body.valid_minutes, body.alerts, body.ssid, id_sesion))

        cur.execute("SELECT id_usuario, valid_minutes FROM dbo.Sesiones WHERE id_sesion=%s;", (id_sesion,))
        row = cur.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="session not found")
        id_usuario = row["id_usuario"]
        base = int(row["valid_minutes"] or 0)

        bonus = 0
        if body.ssid:
            cur.execute("""SELECT TOP 1 bonus_multiplier FROM dbo.PartnerZones
                            WHERE %s LIKE ssid_pattern
                            ORDER BY bonus_multiplier DESC;""", (body.ssid,))
            z = cur.fetchone()
            if z and z.get("bonus_multiplier") and base > 0:
                m = float(z["bonus_multiplier"]) - 1.0
                if m > 0:
                    bonus = round(base * m)

        if base != 0:
            cur.execute("""INSERT INTO dbo.PuntosLedger(id_usuario, source_type, source_id, points, descripcion)
                            VALUES (%s, 'SESSION', %s, %s, 'Puntos por sesión válida');""", (id_usuario, id_sesion, base))
        if bonus != 0:
            cur.execute("""INSERT INTO dbo.PuntosLedger(id_usuario, source_type, source_id, points, descripcion)
                            VALUES (%s, 'BONUS', %s, %s, 'Bonus por zona partner/SSID');""", (id_usuario, id_sesion, bonus))

        cur.execute("SELECT ISNULL(SUM(points),0) AS saldo FROM dbo.PuntosLedger WHERE id_usuario=%s;", (id_usuario,))
        saldo = cur.fetchone()["saldo"]

    return {"ok": True, "valid_minutes": base, "alerts": body.alerts, "bonus_applied": bonus, "saldo": int(saldo)}

@router.get("")
def list_sessions(user: int = Query(...), limit: int = Query(20)):
    with get_cursor() as cur:
        cur.execute("""SELECT TOP %s id_sesion, fecha_inicio, fecha_fin, valid_minutes, alerts, ssid
                        FROM dbo.Sesiones
                        WHERE id_usuario=%s
                        ORDER BY fecha_inicio DESC;""" % (limit, "%s"), (user,))
        rows = cur.fetchall() or []
    return {"ok": True, "items": rows}
