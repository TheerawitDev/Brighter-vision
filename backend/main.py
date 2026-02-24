from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime

app = FastAPI(title="BrighterVision IoT API")

# Allow CORS for Next.js frontend running on localhost:3000
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------
# Mock Global State
# -----------------
device_state = {
    "cane": {
        "latitude": 0.0,
        "longitude": 0.0,
        "sos_status": False,
        "last_updated": None
    },
    "hat": {
        "latest_command": None
    }
}

# ---------------
# Pydantic Models
# ---------------
class CaneData(BaseModel):
    latitude: float
    longitude: float
    sos_status: bool

class HatCommand(BaseModel):
    command: str

# -----------------
# Cane Endpoints
# -----------------
@app.post("/api/hardware/cane")
async def update_cane_data(data: CaneData):
    """
    Endpoint for ESP32 Smart Cane to POST GPS and SOS data.
    """
    device_state["cane"]["latitude"] = data.latitude
    device_state["cane"]["longitude"] = data.longitude
    device_state["cane"]["sos_status"] = data.sos_status
    device_state["cane"]["last_updated"] = datetime.utcnow().isoformat()
    return {"status": "success", "message": "Cane data updated successfully"}

# -----------------
# Dashboard Endpoints
# -----------------
@app.get("/api/dashboard/status")
async def get_dashboard_status():
    """
    Endpoint for Next.js dashboard to fetch the latest location and SOS status.
    """
    return device_state["cane"]

# -----------------
# Hat Endpoints
# -----------------
@app.post("/api/hardware/hat/command")
async def send_hat_command(cmd: HatCommand):
    """
    Endpoint for Next.js app to send a command to the ESP32 Hat.
    """
    device_state["hat"]["latest_command"] = cmd.command
    return {"status": "success", "message": f"Command '{cmd.command}' queued for Hat"}

@app.get("/api/hardware/hat/command")
async def get_hat_command():
    """
    Endpoint for ESP32 Hat to poll for the latest command.
    """
    command = device_state["hat"]["latest_command"]
    # Clear the command after reading so it isn't executed multiple times
    device_state["hat"]["latest_command"] = None
    return {"command": command}
