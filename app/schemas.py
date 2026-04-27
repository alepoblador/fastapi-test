from typing import List, Annotated
from pydantic import BaseModel, Field

# (e.g. reject empty strings, cap text length at 512 chars)
ValidString = Annotated[str, Field(min_length=1, max_length=512)]

class PredictRequest(BaseModel):
    text: ValidString

class Prediction(BaseModel):
    label: str
    score: float

class PredictBatchRequest(BaseModel):
    texts: Annotated[List[ValidString], Field(min_length=1, max_length=5)]

class PredictResponse(BaseModel):
    texts: List[Prediction]