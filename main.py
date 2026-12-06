from fastapi import FastAPI
from controllers.machines import router as MachinesRouter
from controllers.sensors_data import router as Sensors_dataRouter
from controllers.users import router as UserRouter
from controllers.vibration import router as VibrationRouter
from models.base import Base
from database import engine
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio
import os
from threading import Event, Lock, Thread

from services.vibration import collect_vibration
Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.vibration = {
        "reading": None,
        "last_seen": 0.0,
        "alarm_events": 0,
    }
    app.state.vibration_lock = Lock()
    port = os.getenv("VIBRATION_PORT")
    if not port:
        yield
        return

    stop_event = Event()
    reader = Thread(
        target=collect_vibration,
        args=(port, stop_event, app.state.vibration, app.state.vibration_lock),
    )
    reader.start()

    try:
        yield
    finally:
        stop_event.set()
        await asyncio.to_thread(reader.join)


app = FastAPI(lifespan=lifespan)
origins = [
    "http://127.0.0.1:5173",
    "http://localhost:5173"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(MachinesRouter, prefix="/api")
app.include_router(Sensors_dataRouter, prefix="/api")
app.include_router(UserRouter, prefix="/api")
app.include_router(VibrationRouter, prefix="/api")

@app.get('/')
def home():
    return 'Hello World!'

