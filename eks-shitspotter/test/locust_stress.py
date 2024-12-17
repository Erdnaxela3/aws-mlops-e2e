from locust import HttpUser, task, between

IMAGE_PATH = "poop_test.jpg"
API_KEY = "yourkey"

class APILoadTest(HttpUser):
    wait_time = between(1, 3)

    @task
    def test_tf_classify(self):
        with open(IMAGE_PATH, "rb") as image_file:
            files = {"image": (IMAGE_PATH, image_file, "multipart/form-data")}
            headers = {"x-api-key": API_KEY}
            self.client.post("/predict", headers=headers, files=files)