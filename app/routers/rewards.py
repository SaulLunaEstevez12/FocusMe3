from fastapi import APIRouter, HTTPException, Query, Path
from ..db import get_cursor
from ..schemas import RedeemRequest

router = APIRouter(tags=["catalog", "rewards"])

@router.get("/catalog/partners")
def list_partners():
    with get_cursor() as cur:
        cur.execute("SELECT id_partner, nombre, descripcion, activo FROM dbo.Partners WHERE activo=1;" )
        rows = cur.fetchall() or []
    return {"ok": True, "items": rows}

@router.get("/catalog/rewards")
def list_rewards(partner_id: int = Query(None)):
    with get_cursor() as cur:
        if partner_id:
            cur.execute("""SELECT r.id_reward, r.nombre, r.descripcion, r.cost_points, r.image_url, p.nombre AS partner
                            FROM dbo.Rewards r JOIN dbo.Partners p ON p.id_partner=r.id_partner
                            WHERE r.activo=1 AND r.id_partner=%s;""", (partner_id,))
        else:
            cur.execute("""SELECT r.id_reward, r.nombre, r.descripcion, r.cost_points, r.image_url, p.nombre AS partner
                            FROM dbo.Rewards r JOIN dbo.Partners p ON p.id_partner=r.id_partner
                            WHERE r.activo=1;""" )
        rows = cur.fetchall() or []
    return {"ok": True, "items": rows}

@router.post("/rewards/{reward_id}/redeem")
def redeem(reward_id: int = Path(...), body: RedeemRequest = None):
    with get_cursor(commit=True) as cur:
        cur.execute("SELECT id_partner, cost_points FROM dbo.Rewards WHERE id_reward=%s AND activo=1;", (reward_id,))
        rw = cur.fetchone()
        if not rw:
            raise HTTPException(status_code=404, detail="Reward not available")
        cost = int(rw["cost_points"])

        cur.execute("SELECT ISNULL(SUM(points),0) AS saldo FROM dbo.PuntosLedger WHERE id_usuario=%s;", (body.id_usuario,))
        saldo = int(cur.fetchone()["saldo"])

        if saldo < cost:
            raise HTTPException(status_code=400, detail="Insufficient points")

        import time, random
        token = f"QR-{reward_id}-{int(time.time())}-{random.randint(1000,9999)}"
        cur.execute("""INSERT INTO dbo.Redemptions(id_reward, id_usuario, id_sesion, token_code, expires_at)
                        VALUES (%s, %s, %s, %s, DATEADD(minute,10,SYSUTCDATETIME()));""", (reward_id, body.id_usuario, body.id_sesion, token))
        cur.execute("SELECT SCOPE_IDENTITY() AS id;" )
        rid = cur.fetchone()["id"]

        cur.execute("""INSERT INTO dbo.PuntosLedger(id_usuario, source_type, source_id, points, descripcion)
                        VALUES (%s, 'REDEEM', %s, %s, 'Canje de recompensa');""", (body.id_usuario, rid, -cost))

        cur.execute("SELECT CONVERT(varchar(19), expires_at, 126) AS expires_at FROM dbo.Redemptions WHERE id_redemption=%s;", (rid,))
        exp = cur.fetchone()["expires_at"]
    return {"ok": True, "id_redemption": rid, "token_code": token, "expires_at": exp, "saldo": saldo - cost}
