from io import BytesIO

import numpy as np
from fastapi import (Depends, FastAPI, File, Header, HTTPException, Request, UploadFile)
from PIL import Image
from pydantic import BaseModel
from tensorflow.keras.models import load_model

app = FastAPI()

with open("tokens.txt", "r") as f:
    API_KEY = set(f.read().splitlines())

model = load_model("poop_detector.h5")

class Item(BaseModel):
    image: UploadFile

def verify_api_key(x_api_key: str = Header(None)):
    if x_api_key not in API_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")
    return x_api_key

def read_imagefile(file: UploadFile) -> Image.Image:
    """Read and open image from UploadFile."""
    image = Image.open(BytesIO(file.file.read()))
    return image

@app.post("/predict", dependencies=[Depends(verify_api_key)])
async def predict(image: UploadFile = File(...)):
    img = read_imagefile(image)
    img = img.resize((224, 224))

    img_array = np.array(img)
    img_array = img_array / 255.0
    img_array = img_array[np.newaxis, ...].astype('float32')

    prediction = model.predict(img_array)

    if prediction[0][0] < prediction[0][1]:
        response = "THERE IS POOP !"
    else:
        response = "No poop."

    return {
        "Poop or not ? ": response,
        "version": "2.0.0"
    }
