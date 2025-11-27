from fastapi import APIRouter, Path, Query
from ..db import get_cursor

router = APIRouter(tags=["points"])

@router.get("/{id_usuario}/points")
def points_balance(id_usuario: int = Path(...)):
    with get_cursor() as cur:
        cur.execute("SELECT ISNULL(SUM(points),0) AS saldo FROM dbo.PuntosLedger WHERE id_usuario=%s;", (id_usuario,))
        row = cur.fetchone()
    return {"ok": True, "saldo": int(row["saldo"]) if row else 0}

@router.get("/{id_usuario}/points/ledger")
def points_ledger(id_usuario: int = Path(...), limit: int = Query(50)):
    with get_cursor() as cur:
        cur.execute("""SELECT TOP %s ts, source_type, source_id, points, descripcion
                        FROM dbo.PuntosLedger
                        WHERE id_usuario=%s
                        ORDER BY ts DESC;""" % (limit, "%s"), (id_usuario,))
        rows = cur.fetchall() or []
    return {"ok": True, "items": rows}


@router.get("/{id_usuario}/redemptions")
def redemptions_history(
    id_usuario: int = Path(...),
    limit: int = Query(50),
):
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT TOP %s
                   r.id_redemption,
                   r.created_at,
                   r.status,
                   rw.nombre      AS reward_name,
                   p.nombre       AS partner_name,
                   rw.cost_points AS cost_points
            FROM dbo.Redemptions r
            JOIN dbo.Rewards   rw ON rw.id_reward  = r.id_reward
            JOIN dbo.Partners  p  ON p.id_partner = rw.id_partner
            WHERE r.id_usuario = %s
            ORDER BY r.created_at DESC;
            """ % (limit, "%s"),
            (id_usuario,),
        )
        rows = cur.fetchall() or []
    return {"ok": True, "items": rows}