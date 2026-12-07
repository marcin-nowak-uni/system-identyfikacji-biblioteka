from fastapi import FastAPI

app = FastAPI(
    title="System identyfikacji użytkowników biblioteki",
    description="Lokalne API systemu identyfikacji QR",
    version="0.1.0"
)


@app.get("/")
def home():
    return {
        "message": "System identyfikacji biblioteki działa!"
    }


@app.get("/health")
def health():
    return {
        "status": "ok"
    }
