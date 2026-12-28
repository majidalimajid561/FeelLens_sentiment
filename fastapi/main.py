
import re
from fastapi import FastAPI,HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from keras.models  import load_model
import joblib
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware
from loadmodel.models import load_model_dl,load_tokenizer
from schema.pydantic_model import input_schema , prediction_format, BatchPredictionRequest
from keras.preprocessing.sequence import pad_sequences


import numpy as np

# 1. Lifespan
# dl_model = {}
@asynccontextmanager
async def life_span(app: FastAPI):
    print("Loading models...")
    # dl_model['Bgru'] = load_model_dl()
    # dl_model['tokenizer'] = load_tokenizer()
    app.state.model=load_model_dl()
    app.state.tokenizer=load_tokenizer()
    print("Models loaded successfully")
    yield
    #dl_model.clear()
    app.state.model=None
    app.state.tokenizer=None
    print("Models cleared")


# 2.app setup
app=FastAPI(lifespan=life_span)


# 3. CORS Middleware
app.add_middleware(
   CORSMiddleware,
   allow_headers=['*'],
   allow_credentials=True,
   allow_methods=['*'],
   allow_origins=['*']
)

# 4. Global variables & helpers
max_sequence_length = 50
emotion = ['sadness', 'joy', 'love', 'anger', 'fear', 'surprise']
emotion_emoji = {
    "sadness": "😓", "joy": "☺️", "love": "😍",
    "anger": "😤", "fear": "😱", "surprise": "🫢"
}

def clean_text(text:str)->str:
    text = text.lower()                              # lowercase
    text = re.sub(r"http\S+", "", text)              # remove URLs
    text = re.sub(r"<.*?>", "", text)                # remove HTML tags
    text = re.sub(r"[^a-z\s]", "", text)             # keep only letters + spaces
    text = re.sub(r"\s+", " ", text).strip()         # collapse whitespace
    return text


# 2. Prediction Route
@app.post('/prediction',response_model=prediction_format)
def predict_emotion(payload: input_schema):
    # model = dl_model.get('Bgru')
    # tokenizer = dl_model.get('tokenizer')
    model =  app.state.model
    tokenizer =  app.state.tokenizer

    # 3. The safety check inside the route (NOT at the bottom of the file)
    if model is None or tokenizer is None:
        raise HTTPException(status_code=503, detail="Model not loaded yet")
    clean_sen=clean_text(payload.text)

    # 3. Tokenize & Pad
    sample_sequence=tokenizer.texts_to_sequences([clean_sen])
    sample_seq_pad=pad_sequences(sample_sequence,padding='post',maxlen=50,truncating='post')
    # 4. Predict
    probs = model.predict(sample_seq_pad)[0]
    top_idx = int(np.argmax(probs))

    # 5. Format Results
    text=payload.text
    predicted_emotion = emotion[top_idx]
    confidence = float(probs[top_idx])
    emoji = emotion_emoji.get(predicted_emotion, "")

    return {
        'text':payload.text,
        'predict_emotion':predicted_emotion,
        'confidence':round(confidence,2),
        "emoji":emoji
        }

@app.post('/batch_prediction')
def batch_predict(data: BatchPredictionRequest):
    model =  app.state.model
    tokenizer =  app.state.tokenizer

    if model is None or tokenizer is  None:
        raise HTTPException(status_code=503, detail="Model not loaded yet")
    
    sample_sequence =tokenizer.texts_to_sequences(data.reviews)
    padded_reviews  =pad_sequences(sample_sequence,padding='post',maxlen=50,truncating='post')
    predictions =model.predict(padded_reviews,batch_size=32,verbose=0)
    prediction_scores =np.max(predictions, axis=1)
    predicted_ids =np.argmax(predictions,axis=1)

    result=[]

    for index in range(len(predicted_ids)):
        result.append({
            'review':data.reviews[index],
            'emotion':emotion[predicted_ids[index]],
            'emoji':emotion_emoji[emotion[predicted_ids[index]]],
            'confidnece':round(float(prediction_scores[index]),2)
            })
    return {
        'total_reviews':len(data.reviews),
        'prediction':result
    }

    









     

    
app.mount("/", StaticFiles(directory="../frontend", html=True), name="frontend")


