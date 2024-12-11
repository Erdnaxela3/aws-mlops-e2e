provider "aws" {
  region = "eu-west-3"
  profile = "default"
}

resource "aws_s3_bucket" "lambda_layers" {
  bucket = "mlops-ing3-lambda-store"
  force_destroy = true
}

resource "aws_s3_object" "pillow_layer" {
  bucket = aws_s3_bucket.lambda_layers.bucket
  key = "layers/pillow-layer.zip"
  source = "layers-zip/pillow-layer.zip"
}
