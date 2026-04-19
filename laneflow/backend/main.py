from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import asyncio
import json

from simulation.environment import Environment

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

environment = Environment()
environment.simulator.env = environment

connected_clients = set()

async def broadcast_state():
    state = environment.get_state()
    state_json = json.dumps(state)
    # Snapshot the set to avoid "Set changed size during iteration"
    for ws in list(connected_clients):
        try:
            await ws.send_text(state_json)
        except Exception:
            connected_clients.discard(ws)

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(environment.simulator.run(update_callback=broadcast_state))

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    connected_clients.add(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Handle commands from frontend
            try:
                cmd = json.loads(data)
                if cmd.get("action") == "pause":
                    environment.simulator.pause()
                elif cmd.get("action") == "resume":
                    environment.simulator.resume()
                elif cmd.get("action") == "set_speed":
                    environment.simulator.set_speed(cmd.get("value", 1.0))
            except Exception:
                pass
    except WebSocketDisconnect:
        connected_clients.discard(websocket)

# REST endpoints (alternative to WS commands)
class SpeedBody(BaseModel):
    value: float

@app.post("/pause")
def pause(): environment.simulator.pause(); return {"status": "paused"}

@app.post("/resume")
def resume(): environment.simulator.resume(); return {"status": "running"}

@app.post("/speed")
def set_speed(body: SpeedBody):
    environment.simulator.set_speed(body.value)
    return {"status": "ok", "speed_multiplier": environment.simulator.speed_multiplier}

@app.get("/debug_metrics")
def debug_metrics():
    state = environment.get_state()
    return state["metrics"]

@app.get("/status")
def get_status():
    return {
        "paused": environment.simulator.is_paused,
        "speed_multiplier": environment.simulator.speed_multiplier,
        "total_tasks": environment.total_tasks
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
