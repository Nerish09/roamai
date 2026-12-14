from fastapi import FastAPI

app = FastAPI(title="RoamAI API")


@app.get("/health")
def health():
    return {"status": "ok"}
