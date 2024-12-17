#!/usr/bin/env python3
import aws_cdk as cdk

from stack.image_classification_vpc_network_stack import ImageClassificationVpcNetworkStack
from stack.image_classification_demo_web_stack import ImageClassificationDemoWebStack
from stack.image_classification_sagemaker_stack import ImageClassificationSagemakerStack

from script.sagemaker_uri import *
import boto3

region_name = boto3.Session().region_name
env = {"region": region_name}

IMG_CLASS_MODEL_ID = "tensorflow-ic-bit-m-r101x1-imagenet21k-classification-1"
IMG_CLASS_INFERENCE_INSTANCE_TYPE = "ml.m5.xlarge"
IMG_CLASS_MODEL_TASK_TYPE = "image-classification"
IMG_CLASS_MODEL_INFO = get_sagemaker_uris(
    model_id=IMG_CLASS_MODEL_ID,
    model_task_type=IMG_CLASS_MODEL_TASK_TYPE,
    instance_type=IMG_CLASS_INFERENCE_INSTANCE_TYPE,
    region_name=region_name,
)

app = cdk.App()

network_stack = ImageClassificationVpcNetworkStack(app, "ImageClassificationVpcNetworkStack", env=env)
web_stack = ImageClassificationDemoWebStack(app, "ImageClassificationDemoWebStack", vpc=network_stack.vpc, env=env)
sagemaker_stack = ImageClassificationSagemakerStack(
    app, "ImageClassificationSagemakerStack", env=env, model_info=IMG_CLASS_MODEL_INFO
)

app.synth()
