import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Assistente de Dados PB")

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2"


# Pydantic: define o formato dos dados que entram e saem da API
class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


class ChatResponse(BaseModel):
    answer: str
    model: str


@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": req.message}],
        "stream": False,
    }
    try:
        async with httpx.AsyncClient(timeout=120) as client:
            r = await client.post(OLLAMA_URL, json=payload)
            r.raise_for_status()
    except httpx.HTTPStatusError as e:
        # O Ollama respondeu, mas com erro: mostramos o motivo que ele deu
        raise HTTPException(status_code=502, detail=f"Ollama respondeu com erro: {e.response.text}")
    except httpx.HTTPError as e:
        # Nem conseguimos falar com o Ollama (desligado, timeout...)
        raise HTTPException(status_code=502, detail=f"Ollama indisponível: {e}")

    data = r.json()
    return ChatResponse(answer=data["message"]["content"], model=MODEL)