from fastapi import FastAPI

app = FastAPI(title="Assistente de Dados PB")

@app.get("/health")
def health():
    return {"status": "ok"}