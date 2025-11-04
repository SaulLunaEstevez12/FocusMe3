from fastapi import APIRouter, Path
from ..db import get_cursor
from ..schemas import Reading

router = APIRouter(tags=["posture"])

@router.post("/{session_id}/reading")
def add_reading(session_id: int = Path(...), body: Reading = None):
    with get_cursor(commit=True) as cur:
        cur.execute("""INSERT INTO dbo.LecturasPostura(id_sesion, neck_angle_deg, shoulder_angle_deg, alert)
                        VALUES (%s, %s, %s, %s);""", (session_id, body.neck_angle, body.shoulder_angle, int(body.alert)))
    return {"ok": True}
