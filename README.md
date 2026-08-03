# Smart Home AI Agent and Telemetry System

A full-stack, end-to-end Smart Home IoT solution integrating hardware sensor telemetry acquisition with a local AI-powered natural language query engine. 

The system leverages an **ESP32** microcontroller for real-time environment data acquisition, a robust **FastAPI** backend for data ingestion and orchestration, an **SQLite** database for persistent storage, a local **Ollama** framework hosting **Qwen2.5** for Text-to-SQL query synthesis, and an interactive **Streamlit** dashboard for live monitoring and conversational AI interaction.

---

## 🏗️ System Architecture & Data Flow

```
                     ┌──────────────────────────────┐
                     │ ESP32 / Sensors              │
                     │ (Temp, Light, Motion, Sound) │
                     └──────────────┬───────────────┘
                                    │
                                    │ HTTP POST (JSON)
                                    ▼
┌──────────────┐     Persist    ┌──────────────────┐   Orchestrate  ┌──────────────────┐
│ SQLite DB    │◄───────────────┤ FastAPI Backend  ├◄──────────────►│ Ollama Framework │
│ (telemetry)  │                │ (Port 8000)      │   LLM Query    │ (Qwen2.5)        │
└──────────────┘                └─────────▲────────┘                └──────────────────┘
                                          │
                                          │ HTTP / REST API
                                          ▼
                                ┌──────────────────┐
                                │ Streamlit UI     │
                                │ (Port 8501)      │
                                └──────────────────┘
```

---


## 💻 Tech Stack & Hardware Components

### Hardware
* **Microcontroller:** ESP32 (Wi-Fi enabled)
* **Sensors & Circuits:**
  * NTC Thermistor (Temperature measurement using custom 10kΩ voltage divider & Beta parameter calculation)
  * LDR (Light intensity sensor via 10kΩ resistor divider)
  * Digital Sound Detection Sensor
  * PIR Motion Sensor

### Software Stack
* **Backend:** FastAPI, Python 3.10+
* **Database:** SQLite
* **LLM Engine:** Ollama (`qwen2.5`)
* **Frontend:** Streamlit
* **HTTP Client (ESP32):** Arduino Core / ESP-IDF HTTP Client

---

## 📖 Section Descriptions

### Hardware Implementation
For data acquisition, I went with an ESP32 mainly for its built-in Wi-Fi support, which made sending HTTP payloads over the local network straightforward. The sensor suite includes an NTC thermistor, an LDR light sensor, a sound module, and a motion detector. To accurately read the analog sensors, I designed custom voltage dividers using 10kΩ resistors. For the thermistor, I implemented the Beta parameter equation in the firmware to convert raw voltage readings directly into degrees Celsius before bundling all readings into a JSON telemetry package.

### Backend & Database Orchestration
On the software side, FastAPI acts as the central ingestion pipeline and API gateway. The ESP32 periodically issues HTTP `POST` requests to a dedicated `/telemetry` endpoint, which validates the JSON payload and persists the readings into an SQLite database (`telemetry.db`). Additionally, FastAPI orchestrates the local AI capabilities by connecting to an Ollama server running the Qwen2.5 model. When a user submits a natural language question through the API, FastAPI formats the schema prompt, routes it to Qwen2.5 to generate the appropriate SQL query, executes it against SQLite, and returns the synthesized answer.

### Frontend & User Experience
From the frontend's perspective, I chose Streamlit because it allowed me to quickly build a complete, interactive web interface entirely in Python, eliminating the need for a separate frontend framework. The application is split into two primary components: an intuitive telemetry dashboard and an interactive AI chat interface. The dashboard displays real-time metrics, such as ambient temperature, light levels, motion status, and sound activity, using dynamic widgets and status indicators for immediate visual feedback. Right alongside it, the chat interface provides a conversational layout with message history where users can submit natural language queries. By isolating the background data streaming from the chat component, the UI maintains smooth live updates without flickering or disrupting user input during active conversations.

---

## 🚀 Getting Started

### 0. Firmware Configuration
Before flashing the ESP32, update your network credentials:
1. Navigate to the `include/` directory.
2. Create/edit `config.h` (or `secrets.h`) with your local environment settings:
   ```cpp
   #define WIFI_SSID "Your_WiFi_Name"
   #define WIFI_PASSWORD "Your_WiFi_Password"
   #define SERVER_URL "192.168.X.X:8000/api/data"
  


### 1. Prerequisites
* Python 3.10+ installed
* [Ollama](https://ollama.ai/) installed and running locally
* Pull the Qwen2.5 model:
  ```bash
  ollama pull qwen2.5
  ```

### 2. Environment Setup
Clone the repository and install dependencies:
```bash
git clone https://github.com/your-username/smart-home-telemetry-ai.git
cd smart-home-telemetry-ai
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Running the Backend
Start the FastAPI backend server:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 4. Running the Frontend
In a new terminal, launch the Streamlit app:
```bash
streamlit run app/streamlit_app.py --port 8501
```

---

## 🛡️ License
Distributed under the MIT License. See `LICENSE` for more information.