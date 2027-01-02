
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.predictor import TicketPredictor
from app.database import init_db, create_ticket, get_tickets


predictor = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global predictor
    init_db()
    predictor = TicketPredictor()
    yield


app = FastAPI(
    title="TicketRouter-FDE API",
    description="AI-powered customer support ticket classification",
    version="1.0.0",
    lifespan=lifespan
)


class TicketRequest(BaseModel):
    text: str = Field(..., min_length=1)


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "TicketRouter-FDE",
        "model_loaded": predictor is not None
    }


@app.post("/api/tickets")
def submit_ticket(ticket: TicketRequest):
    if predictor is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    try:
        result = predictor.predict(ticket.text)

        ticket_id = create_ticket(
            ticket.text,
            result["queue"],
            result["confidence"]
        )

        return {
            "ticket_id": ticket_id,
            "ticket_text": ticket.text,
            "predicted_queue": result["queue"],
            "confidence": result["confidence"],
            "top_k": result["top_k"]
        }

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/api/tickets")
def list_tickets():
    return get_tickets()
