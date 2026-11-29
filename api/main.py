from fastapi import FastAPI

from database.get_metrics import get_metrics

app = FastAPI()

@app.get("/")
def home():

    return {
        "message": "Investor Intelligence API Running"
    }

@app.get("/metrics")
def read_metrics():

    records = get_metrics()

    return {
        "data": records
    }
