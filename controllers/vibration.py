from fastapi import APIRouter, Request
from time import monotonic

router = APIRouter()

@router.get("/vibration/latest")
def get_latest_vibration(request: Request):
    state = request.app.state.vibration

    with request.app.state.vibration_lock:
        reading = state["reading"]
        if monotonic() - state["last_seen"] >= 2:
            reading = None

        return {
            "reading": reading,
            "alarm_events": state["alarm_events"],
        }
    
