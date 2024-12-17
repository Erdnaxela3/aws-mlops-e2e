import ast
import base64
import json

import boto3

ENDPOINT_NAME = "ImageClassificationDemo-TensorflowImageClassification-Endpoint"
sagemaker_runtime = boto3.client("runtime.sagemaker")


def lambda_handler(event, context):
    try:
        body = event.get("body", None)
        if body is None:
            return {"statusCode": 400, "body": json.dumps("No body provided")}

        data = ast.literal_eval(body)
        if "image" not in data:
            return {"statusCode": 400, "body": json.dumps("No image provided")}

        image_bytes = base64.b64decode(data["image"])

        response = sagemaker_runtime.invoke_endpoint(
            EndpointName=ENDPOINT_NAME,
            ContentType="application/x-image",
            Body=image_bytes,
            Accept="application/json;verbose",
        )

        response_payload = ast.literal_eval(response["Body"].read().decode("utf-8"))
        predicted_label = response_payload["predicted_label"]
        probabilities = response_payload["probabilities"]
        labels = response_payload["labels"]

        top_5_indices = sorted(range(len(probabilities)), key=lambda i: probabilities[i], reverse=True)[:5]
        top_5_predictions = [{"label": labels[i], "probability": probabilities[i]} for i in top_5_indices]

        return {
            "statusCode": 200,
            "body": json.dumps(
                {
                    "predicted_label": predicted_label,
                    "top_5_predictions": top_5_predictions,
                }
            ),
        }
    except Exception as e:
        return {"statusCode": 500, "body": json.dumps({"error": str(e)})}
