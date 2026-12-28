from pydantic import BaseModel,  Field
from typing import List
class input_schema(BaseModel):
    text:str=Field(...,max_length=1000,min_length=2)



class prediction_format(BaseModel):
    text:str
    predict_emotion:str
    confidence:float
    emoji:str


class health_response(BaseModel):
    status:str
    model_load:bool



class BatchPredictionRequest(BaseModel):
    reviews: List[str]
