# Use a standard Python 3.9 slim base image for development
FROM python:3.9-slim

# Set the working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libsndfile1 \
    libportaudio2 \
    portaudio19-dev \
    espeak \
    wget \
    unzip \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements file and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY src/ ./src
COPY data/ ./data
COPY models/ ./models

# Download and set up Vosk models (if not copied from host)
# Note: For faster builds, you can copy the models folder directly
# instead of downloading them every time.
RUN mkdir -p models/vosk-de && \
    wget https://alphacephei.com/vosk/models/vosk-model-small-de-0.15.zip -O model.zip && \
    unzip model.zip -d models/vosk-de && \
    mv models/vosk-de/vosk-model-small-de-0.15/* models/vosk-de/ && \
    rm -rf models/vosk-de/vosk-model-small-de-0.15 model.zip

RUN mkdir -p models/vosk-jp && \
    wget https://alphacephei.com/vosk/models/vosk-model-small-ja-0.22.zip -O model.zip && \
    unzip model.zip -d models/vosk-jp && \
    mv models/vosk-jp/vosk-model-small-ja-0.22/* models/vosk-jp/ && \
    rm -rf models/vosk-jp/vosk-model-small-ja-0.22 model.zip

# Default command to run when the container starts
CMD ["python", "-m", "src.main.run_bot", "--user", "DockerUser", "--headless"]