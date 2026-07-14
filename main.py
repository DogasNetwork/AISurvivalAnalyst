import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import requests

app = FastAPI(title="AI Survival Analyst API", version="1.0")

# Fetch the host from the environment, defaulting to localhost for bare-metal testing
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")

class PlayerState(BaseModel):
    player_id: str
    health_status: str
    inventory: list[str]

@app.post("/api/analyst/analyze")
async def analyze_survival_state(state: PlayerState):
    system_prompt = """
    You are the 'Sentinel Terminal', a cold, analytical medical AI in a survival-horror environment. 
    Analyze the player's health and inventory. 
    Respond in exactly two sentences. Be cryptic, clinical, and slightly ominous. 
    Do not break character. Do not offer helpful tips.
    """
    
    user_prompt = f"Health: {state.health_status}. Inventory: {', '.join(state.inventory)}"

    try:
        # Dynamic routing to the Ollama container
        response = requests.post(f'{OLLAMA_HOST}/api/generate', json={
            "model": "llama3",
            "prompt": f"{system_prompt}\n\n{user_prompt}",
            "stream": False
        })
        
        response.raise_for_status()
        return {
            "status": "success",
            "ai_analysis": response.json().get('response', 'Analysis failed.')
        }
        
    except requests.exceptions.RequestException:
        raise HTTPException(status_code=503, detail="Ollama backend offline.")