import httpx
import json
from database import execute_read_sql

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5"  # Sau "llama3.2"

async def ask_sql_agent(user_question: str, latest_data: dict) -> str:
    """Agent Text-to-SQL with Ollama"""
    info_schema = """
    Table name: 'telemetry' inside SQLite database:
    - id: INTEGER PRIMARY KEY AUTOINCREMENT
    - timestamp: TEXT -> timestamp formatted as 'YYYY-MM-DD HH:MM:SS'
    - temperature: REAL -> temperature in Celsius
    - light_level: INTEGER -> percentage of light level (0-100) 
    - motion: INTEGER -> 1 if motion is detected, 0 otherwise
    - sound: INTEGER -> 1 if sound is detected, 0 otherwise
    """
    
    sql_prompt = f"""
    You are an SQL expert. Write a single SQL SELECT query for table 'telemetry' based on this schema:
    {info_schema}
    
    Question: {user_question}
    Note: To filter for today's data, use DATE(timestamp) = DATE('now', 'localtime').
    Answer ONLY with the raw SQL query. Do not use markdown tags, explanations, or comments.
    """

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            res_sql = await client.post(OLLAMA_URL, json={
                "model": MODEL_NAME,
                "prompt": sql_prompt,
                "stream": False
            })
            generated_sql = res_sql.json().get("response", "").strip()
            
            # Curățăm eventualele blocuri de markdown ```sql ... ```
            generated_sql = generated_sql.replace("```sql", "").replace("```", "").strip()

            print(f"\n[Generated SQL]: {generated_sql}")

            # Executăm interogarea în SQLite
            query_result = execute_read_sql(generated_sql)
            print(f"[Query Result]: {query_result}")

            # Formulăm răspunsul în limbaj natural
            final_prompt = f"""
            The user asked: "{user_question}"
            Database query result: {json.dumps(query_result)}
            Live sensor reading: {latest_data.get('data', {})}

            Answer directly, short and natural in English language (1-2 sentences).
            """
            
            final_response = await client.post(OLLAMA_URL, json={
                "model": MODEL_NAME,
                "prompt": final_prompt,
                "stream": False
            })
            return final_response.json().get("response", "I could not generate a response.") #Nu am putut genera un răspuns
            
    except Exception as e:
        return f"Connection error with Ollama API: {e}. Ensure that Ollama is running."