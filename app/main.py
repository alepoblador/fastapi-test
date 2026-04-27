"""
You are building a content moderation service. Wrap a HuggingFace
sentiment/classification model in a REST API that can classify text
as positive/negative (or toxic/non-toxic). The service should be
production-ready enough to deploy — containerised, documented, and
robust to bad inputs.
"""

from fastapi import FastAPI, Request
from contextlib import asynccontextmanager
import uvicorn
import uuid
import logging
from logging.config import dictConfig
from asgi_correlation_id import CorrelationIdMiddleware

from .schemas import *
from .classifier_pretrained import load_model, predict
from .log_config import LOGGING_CONFIG

dictConfig(LOGGING_CONFIG)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load the ML model
    app.state.ml_models = {}
    app.state.ml_models["classifier"] = load_model()
    app.state.request_count = 0
    yield
    # Clean up the ML models and release the resources
    app.state.ml_models.clear()

app = FastAPI(lifespan=lifespan)
app.add_middleware(CorrelationIdMiddleware)

@app.middleware("http")
async def increment_request_count(request: Request, call_next):
    app.state.request_count += 1
    response = await call_next(request)
    return response

# async def add_request_id(request: Request, call_next):
#     request.state.request_id = str(uuid.uuid4())
#     response = await call_next(request)
#     response.headers["X-Request-ID"] = request.state.request_id
#     return response

@app.get("/")  
def read_root(request: Request):
    # req_id = request.state.request_id
    # logger.info(f"Root endpoint accessed. Request id: {req_id}")
    logger.info("Root endpoint accessed")
    return {"message": "Welcome to the classifier service"}  

@app.get("/health")
def get_health():
    logger.info("Health endpoint accessed")
    return {"status": "ok"}

@app.get("/metrics")
def get_metrics():
    return {"count": app.state.request_count}

@app.post("/predict")
def post_predict(request: PredictRequest, response_model=PredictResponse):
    logger.info("Predict endpoint accessed")
    result = predict(
        [request.text],
        app.state.ml_models["classifier"]["tokenizer"],
        app.state.ml_models["classifier"]["model"]
    )
    return result

@app.post("/predict/batch")
def post_predict_batch(request: PredictBatchRequest, response_model=PredictResponse):
    logger.info("Predict batch endpoint accessed")
    result = predict(
        request.texts,
        app.state.ml_models["classifier"]["tokenizer"],
        app.state.ml_models["classifier"]["model"]
    )
    return result

# Check if the script is executed directly
if __name__ == "__main__":
    # Run the app with uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)



"""
class Item(BaseModel):
    name: str
    price: float
    is_offer: bool | None = None

@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.get("/items/{item_id}")
def read_item(item_id: int, q: str | None = None):
    return {"item_id": item_id, "q": q}


@app.put("/items/{item_id}")
def update_item(item_id: int, item: Item):
    return {"item_name": item.name, "item_id": item_id}
"""