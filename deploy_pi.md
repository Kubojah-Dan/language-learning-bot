# Raspberry Pi 4 Deployment Guide

This guide provides step-by-step instructions to set up and run the Language Learning Companion Bot on a Raspberry Pi 4 (4GB RAM) running Raspberry Pi OS.

## Prerequisites

1.  A Raspberry Pi 4 (4GB recommended) with Raspberry Pi OS (Legacy, 32-bit recommended for broader compatibility) installed.
2.  An internet connection for the initial setup.
3.  A USB microphone and a speaker connected to the Pi.

## Step 1: System Update and Dependencies

First, open a terminal on your Raspberry Pi and update the system packages. Then, install the essential libraries for audio processing and speech synthesis.

```bash
# Update package lists and upgrade existing packages
sudo apt-get update && sudo apt-get upgrade -y

# Install system dependencies
# python3-pip & python3-venv: For managing Python packages
# build-essential: For compiling some Python libraries from source
# libsndfile1, portaudio19-dev, libportaudio2: For audio I/O (sounddevice)
# espeak: The default text-to-speech engine for pyttsx3 on Linux
sudo apt-get install -y python3-pip python3-venv build-essential libsndfile1 portaudio19-dev libportaudio2 espeak