from pydantic import BaseModel, Field
from typing import Optional

# Users
class UserCreate(BaseModel):
    username: str
    password: str
    correo: Optional[str] = None
    display_name: Optional[str] = None

class UserSettings(BaseModel):
    umbral_cuello_deg: float = 20.0
    sensibilidad_seg: int = 3

# Sessions
class SessionStart(BaseModel):
    id_usuario: int
    device_name: Optional[str] = None
    device_mac: Optional[str] = None
    validation_source: str = "BLE"

class SessionFinish(BaseModel):
    valid_minutes: int
    alerts: int
    ssid: Optional[str] = None

# Posture
class Reading(BaseModel):
    ts: Optional[str] = None
    neck_angle: float
    shoulder_angle: Optional[float] = None
    alert: bool = False

# Rewards
class RedeemRequest(BaseModel):
    id_usuario: int
    id_sesion: Optional[int] = None

class ValidateReq(BaseModel):
    token_code: str
    id_partner: int
