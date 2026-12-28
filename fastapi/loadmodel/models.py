import joblib 
from keras.models  import load_model
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent   # fast_api/
model_path=BASE_DIR / "models"/ "grumodel.keras"

tokenizer_path=BASE_DIR / "models"/ "tokenizer.pkl"

print("Okay yar ")
def load_model_dl():
   return  load_model(model_path)
def load_tokenizer():
   return joblib.load(tokenizer_path)

n