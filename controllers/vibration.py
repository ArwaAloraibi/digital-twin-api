from fastapi import APIRouter, Request

router = APIRouter()

@router.get("/vibration/latest")
def get_latest_vibration(request: Request):
    state = request.app.state.vibration

    with request.app.state.vibration_lock:
        return {
            "reading": state["reading"],
            "alarm_events": state["alarm_events"],
        }
    
