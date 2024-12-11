import base64
import io
import json

from PIL import Image


def lambda_handler(event, context):
    try:
        body = event.get("body", None)
        if body is None:
            return {"statusCode": 400, "body": json.dumps("No body provided")}

        data = json.loads(body)
        if "image" not in data:
            return {"statusCode": 400, "body": json.dumps("No image provided")}

        image_data = base64.b64decode(data["image"])
        image = Image.open(io.BytesIO(image_data))

        return {
            "statusCode": 200,
            "body": json.dumps({"width": image.width, "height": image.height}),
        }
    except Exception as e:
        return {"statusCode": 500, "body": json.dumps({"error": str(e)})}
