from fastapi import APIRouter
from ..db import get_cursor
from ..schemas import ValidateReq

router = APIRouter(tags=["partners"])

@router.post("/validate")
def validate(body: ValidateReq):
    with get_cursor(commit=True) as cur:
        cur.execute("""SELECT TOP 1 r.id_redemption, r.id_reward, r.expires_at, r.status
                        FROM dbo.Redemptions r
                        WHERE r.token_code=%s;""", (body.token_code,))
        red = cur.fetchone()
        if not red:
            return {"ok": False, "error": "Token inválido"}

        if red["status"] != "generated":
            return {"ok": False, "error": "Token ya utilizado o inválido"}

        cur.execute("SELECT id_partner FROM dbo.Rewards WHERE id_reward=%s;", (red["id_reward"],))
        own = cur.fetchone()
        if not own or own["id_partner"] != body.id_partner:
            return {"ok": False, "error": "Token no corresponde a este partner"}

        cur.execute("SELECT CASE WHEN expires_at < SYSUTCDATETIME() THEN 1 ELSE 0 END AS exp FROM dbo.Redemptions WHERE id_redemption=%s;", (red["id_redemption"],))
        is_exp = cur.fetchone()["exp"]
        if is_exp:
            cur.execute("UPDATE dbo.Redemptions SET status='expired' WHERE id_redemption=%s;", (red["id_redemption"],))
            return {"ok": False, "error": "Token expirado"}

        cur.execute("UPDATE dbo.Redemptions SET status='redeemed', redeemed_at=SYSUTCDATETIME(), validated_by_partner=%s WHERE id_redemption=%s;", (body.id_partner, red["id_redemption"]))

    return {"ok": True, "id_redemption": red["id_redemption"]}
