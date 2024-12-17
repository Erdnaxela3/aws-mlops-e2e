# Poop Detection FastAPI

## Overview

This section hosts a FastAPI application running a deep learning model, MobileNet, that detects whether there is poop in an image. The data used to fine-tune the model was collected from the [shitspotter repository](https://github.com/Erotemic/shitspotter) and consists of images of poop and non-poop items.
The motivation behind this project is simple: when walking my cat outside, he occasionally poops, and while I grab a bag to clean it up, I sometimes lose sight of it. This can be particularly challenging in grassy areas. This tool leverages AI to make finding poop easier and faster!

---

## Features

- **Image classification**: Detects whether there is poop in an image.
- **API endpoint**: Interact with the model through FastAPI.

---

## Getting Started

### Prerequisites

- [Docker](https://www.docker.com/) installed on your machine.

---

### Launching the FastAPI Application

1. **Build the Docker container**:
   ```bash
   docker compose build
   ```
2. **Run the application**:

   ```bash
   docker compose up
   ```

3. Once the application is running, access the FastAPI docs to test the endpoints:
   - Navigate to: [http://127.0.0.1:7026/docs](http://127.0.0.1:7026/docs)

---

## Example Use Case

1. Take a photo of the area where your cat pooped but you lost sight of it.
2. Upload the image to the API using the `/predict` endpoint.
3. The model will analyze the image and let you know whether it detects poop.
