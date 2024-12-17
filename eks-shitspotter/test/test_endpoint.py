import requests
import pytest
import os
import pytest

pytest_plugins = ('pytest_asyncio',)


RANDOM_IMAGE_URL = "https://upload.wikimedia.org/wikipedia/commons/4/47/PNG_transparency_demonstration_1.png"
API_URL = "http://api.example.com/predict"
IMAGE_PATH = "test.jpg"
API_KEY = "yourkey"

@pytest.fixture(scope="session", autouse=True)
def download_test_image():
    response = requests.get(RANDOM_IMAGE_URL)
    with open(IMAGE_PATH, "wb") as f:
        f.write(response.content)
    
    yield

    os.remove(IMAGE_PATH)

@pytest.mark.asyncio
async def test_predict_api():
    with open(IMAGE_PATH, "rb") as image_file:
        files = {"image": (IMAGE_PATH, image_file, "multipart/form-data")}
        headers = {"x-api-key": API_KEY}

        response = requests.post(API_URL, headers=headers, files=files)

    if response.status_code == 200:
        print("Success:", response.json())