from fastapi import FastAPI
from .routers import auth, users, sessions, posture, rewards, partners, points, events

app = FastAPI(title="FocusMe API", version="1.0.0")

app.include_router(auth.router, prefix="")
app.include_router(users.router, prefix="/users")
app.include_router(sessions.router, prefix="/sessions")
app.include_router(posture.router, prefix="/posture")
app.include_router(rewards.router, prefix="")
app.include_router(partners.router, prefix="/partners")
app.include_router(points.router, prefix="/users")
app.include_router(events.router, prefix="/events")

@app.get("/", tags=["root"])
def root():
    return {"ok": True, "service": "FocusMe API"}
