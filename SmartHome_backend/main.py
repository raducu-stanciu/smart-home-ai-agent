from fastapi import FastAPI, status
from datetime import datetime
from schemas import SensorPayload

from pydantic import BaseModel
from database import initialize_database, insert_data
from agent import ask_sql_agent

app = FastAPI(
    title="Smart Home IoT",
    description="A simple API for receiving sensor data from an ESP32 device.",
    version="1.0.0",
)

@app.on_event("startup")
def startup():
    """Initialize the database when the application starts."""
    initialize_database()


latest_sensor_data = {
    "message": "Niciun pachet primit încă de la ESP32"
}

class UserQuery(BaseModel):
    question: str



@app.get("/")
def root():
    return {"status": "online", "message": "Smart Home IoT API is running."}


@app.get("/latest")
def get_latest_data():
    """Afișează în browser ultimul pachet transmis de ESP32."""
    return latest_sensor_data


@app.post("/api/data", status_code=status.HTTP_200_OK)
async def receive_sensor_data(payload: SensorPayload):
    global latest_sensor_data
    timestamp = datetime.now().strftime("%H:%M:%S")


    latest_sensor_data = {
        "received_at": timestamp,
        "data": payload.model_dump()
    }

    #print the received data to the console
    print(f"\n[{timestamp}] Received package from ESP32:")
    print(f"Temperature: {payload.Temperature:.2f} °C")
    print(f"Light Level: {payload.LightLevel} %")
    print(f"Motion Detected: {'Yes' if payload.Motion else 'No'}")
    print(f"Sound Detected: {'Yes' if payload.Sound else 'No'}")

    # Save the received data to the database
    insert_data(payload.model_dump())
    print(f"\n[{timestamp}] Data saved to database.")
    print(f"Temp: {payload.Temperature:.2f} °C, Light: {payload.LightLevel} %, Motion: {'Yes' if payload.Motion else 'No'}, Sound: {'Yes' if payload.Sound else 'No'}\n")

    return {
        "status": "success",
        "received_at": timestamp,
        "data": payload.model_dump()  # Use model_dump() to convert the Pydantic model to a dictionary
    }

@app.post("/api/ask")
async def ask_agent(user_query: UserQuery):
    """Endpoint to ask a question to the SQL agent."""
    answer = await ask_sql_agent(user_query.question, latest_sensor_data)
    return {"question": user_query.question, "answer": answer}