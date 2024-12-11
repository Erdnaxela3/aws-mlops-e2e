#!/bin/bash

# Set the directory where the Dockerfile and requirements.txt are located
DIRECTORY="$1"
DIRECTORY=$(readlink -f "$DIRECTORY")

# Change it as per your requirement
LAYER_NAME="$2"

# Build the Docker image
docker build -t lambda-layer "$DIRECTORY"

# Run the Docker container to create the layer
docker run --name lambda-layer-container -v "$DIRECTORY:/app" lambda-layer

# create layers directory, if not created.
mkdir -p layers-zip

# Move the zip file in layers directory.
mv "$DIRECTORY/created-layer.zip" "layers-zip/$LAYER_NAME.zip"

# Stop the conainer
docker stop lambda-layer-container

# Remove the running conainer
docker rm lambda-layer-container

# Cleanup: remove the Docker image
docker rmi --force lambda-layer