from locust import HttpUser, task, between
import base64

class APILoadTest(HttpUser):
    # Wait time between tasks for each simulated user
    wait_time = between(1, 3)
    
    # curl -o google.png https://www.google.com/images/branding/googlelogo/2x/googlelogo_color_272x92dp.png
    with open("google.png", "rb") as f:
        image_data = f.read()
        image_base64 = base64.b64encode(image_data).decode("utf-8")

    # Sample payload for classification (adjust based on your actual API requirements)
    sample_payload = {
        "image": image_base64,
    }

    @task
    def test_tf_classify(self):
        headers = {
            'x-api-key': 'yourkey',
        }

        self.client.post(
            "/v1/predict", 
            json=self.sample_payload, 
            headers=headers, 
        )