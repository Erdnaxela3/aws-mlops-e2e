import base64
import io
import json
import os

import boto3
import pytest
import requests
from PIL import Image

SAGEMAKER_ENDPOINT_NAME = "ImageClassificationDemo-TensorflowImageClassification-Endpoint"
API_NAME = "image_classification_apigw_endpoint"
TEST_API_KEY_NAME = "test"

@pytest.fixture(scope="session", autouse=True)
def create_delete_fake_image():
    # Create a fake image and save it to disk as fake_image.png
    image_path = "fake_image.jpg"
    image = Image.new("RGB", (80, 100), color="red")
    image.save(image_path)
    yield
    # Delete the fake image
    if os.path.exists(image_path):
        os.remove(image_path)


def get_lambda_function_name():
    # Get the lambda function that starts with ImageClassificationDemo
    client = boto3.client("lambda")
    response = client.list_functions()
    for function in response["Functions"]:
        if function["FunctionName"].startswith("ImageClassificationDemo"):
            return function["FunctionName"]
    else:
        raise ValueError("Lambda function not found")

LAMBDA_FUNCTION_NAME = get_lambda_function_name()

def get_api_id():
    api_name = API_NAME
    client = boto3.client("apigateway")
    response = client.get_rest_apis()
    for api in response["items"]:
        if api["name"] == api_name:
            api_id = api["id"]
            return api_id
    else:
        raise ValueError(f"API {api_name} not found")
    
API_ID = get_api_id()  

def get_deployment_url():
    return f"https://{API_ID}.execute-api.eu-west-3.amazonaws.com/v1/predict"

def get_api_key():
    # Get the API key from the deployment
    api_key_name = TEST_API_KEY_NAME
    client = boto3.client("apigateway")
    response = client.get_api_keys()
    for api_key in response["items"]:
        if api_key["name"] == api_key_name:
            return client.get_api_key(apiKey=api_key["id"], includeValue=True)["value"]
    else:
        raise ValueError(f"API key for {api_key_name} not found")


def fake_image_base64():
    # load "fake_image.png" and return it as base64
    with open("fake_image.jpg", "rb") as f:
        image_data = f.read()
        image_base64 = base64.b64encode(image_data).decode("utf-8")
    return image_base64


def test_sagemaker_endpoint():
    sagemaker_runtime = boto3.client("runtime.sagemaker")

    image_base64 = fake_image_base64()
    decode_bytes = base64.b64decode(image_base64)

    response = sagemaker_runtime.invoke_endpoint(
        EndpointName=SAGEMAKER_ENDPOINT_NAME,
        ContentType="application/x-image",
        Body=decode_bytes,
        Accept="application/json;verbose",
    )

    response_payload = json.loads(response["Body"].read().decode("utf-8"))
    assert "predicted_label" in response_payload, f"'predicted_label' not in response_payload: {response_payload}"
    assert "probabilities" in response_payload, f"'probabilities' not in response_payload: {response_payload}"
    assert "labels" in response_payload, f"'labels' not in response_payload: {response_payload}"

def test_lambda_function():
    image_base64 = fake_image_base64()
    event = {"body": json.dumps({"image": image_base64})}

    lambda_client = boto3.client("lambda")
    response = lambda_client.invoke(
        FunctionName=LAMBDA_FUNCTION_NAME,
        Payload=json.dumps(event),
    )

    payload = json.loads(response["Payload"].read().decode("utf-8"))
    assert response["StatusCode"] == 200, f"Expected 200, got {response['StatusCode']}"
    assert "body" in payload, f"'body' not in payload: {payload}"
    body = json.loads(payload["body"])
    assert "predicted_label" in body, f"'predicted_label' not in body: {body}"
    assert "top_5_predictions" in body, f"'top_5_predictions' not in body: {body}"
    assert (
        len(body["top_5_predictions"]) == 5
    ), f"Expected 5 predictions, got {len(body['top_5_predictions'])}"


def test_api_gateway():
    image_base64 = fake_image_base64()
    api_key = get_api_key()

    url = get_deployment_url()
    headers = {"x-api-key": api_key}
    req_body = {"image": image_base64}
    response = requests.post(
        url,
        json=req_body,
        headers=headers,
        verify=False,
    )

    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    body = response.json()
    assert "predicted_label" in body, f"'predicted_label' not in body: {body}"
    assert "top_5_predictions" in body, f"'top_5_predictions' not in body: {body}"
    assert (
        len(body["top_5_predictions"]) == 5
    ), f"Expected 5 predictions, got {len(body['top_5_predictions'])}"
    
def get_custom_domain():
    # Get the api gateway custom domain that points to the api gateway
    client = boto3.client("apigateway")
    response = client.get_domain_names()
    for domain in response["items"]:
        domain_name = domain["domainName"]
        mappings = client.get_base_path_mappings(domainName=domain_name)
        for mapping in mappings["items"]:
            if mapping["restApiId"] == API_ID:
                return f"https://{domain_name}"
    else:
        raise ValueError("Custom domain not found")

CUSTOM_DOMAIN = get_custom_domain()    

def test_api_gateway_custom_domain():
    image_base64 = fake_image_base64()
    api_key = get_api_key()

    url = CUSTOM_DOMAIN + "/v1/predict"
    headers = {"x-api-key": api_key}
    req_body = {"image": image_base64}
    response = requests.post(
        url,
        json=req_body,
        headers=headers,
        verify=False,
    )

    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    body = response.json()
    assert "predicted_label" in body, f"'predicted_label' not in body: {body}"
    assert "top_5_predictions" in body, f"'top_5_predictions' not in body: {body}"
    assert (
        len(body["top_5_predictions"]) == 5
    ), f"Expected 5 predictions, got {len(body['top_5_predictions'])}"
