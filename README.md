# 🏠 Smart Home IoT Agent: Real-Time Telemetry & Text-to-SQL AI Assistant

An end-to-end, fully decoupled Smart Home IoT system featuring real-time sensor data ingestion, a high-performance backend, an interactive dashboard, and a local **Text-to-SQL AI Agent** powered by LLMs (Qwen2.5 via Ollama) for natural language telemetry querying.

---

## 📐 System Architecture

The project follows a modular, microservice-inspired architecture separating hardware ingestion, backend processing, database persistence, AI orchestration, and frontend visualization.

```text
                                +-----------------------+
                                |  ESP32 Sensors Node   |
                                | (Temp, Light, Motion, |
                                |        Sound)         |
                                +-----------+-----------+
                                            |
                                   HTTP POST (JSON)
                                            |
                                            v
                                +-----------------------+
                                |   FastAPI Backend     |
                                |     (Port 8000)       |
                                +---+---------------+---+
                                    |               |
                    Persist Data    |               | Orchestrate LLM Query
                                    v               v
                        +---------------+   +-------------------+
                        | SQLite DB     |   | Ollama Framework  |
                        | (telemetry.db)|   | (Qwen2.5 Local)   |
                        +---------------+   +-------------------+
                                ^                   |
                                | Direct SQL Query  | Raw SQL / Answer
                                |                   v
                                +-------------------+
                                         ^
                                  HTTP / REST API
                                         |
                                +--------+--------------+
                                |  Streamlit Dashboard  |
                                |     (Port 8501)       |
                                +-----------------------+