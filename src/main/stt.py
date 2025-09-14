import json
import os
from pathlib import Path
import vosk
import sounddevice as sd
import numpy as np

MODEL_BASE_PATH = Path(__file__).parent.parent.parent / "models"
SAMPLE_RATE = 16000


class Recognizer:
    def __init__(self, lang: str):
        model_path = MODEL_BASE_PATH / f"vosk-{lang}"
        if not model_path.exists():
            raise FileNotFoundError(f"Vosk model not found at {model_path}. Please run setup instructions in README.")

        self.model = vosk.Model(str(model_path))
        self.recognizer = vosk.KaldiRecognizer(self.model, SAMPLE_RATE)
        self.recognizer.SetWords(True)

    def listen(self, duration_seconds: int = 5) -> str:
        """
        Listens to the microphone for a fixed duration using a blocking call,
        then returns the transcribed text.
        """
        print("🎤 Listening...")

        # Record audio for the specified duration. This is a blocking call.
        recording = sd.rec(int(duration_seconds * SAMPLE_RATE), samplerate=SAMPLE_RATE, channels=1, dtype='int16')
        sd.wait()  # Wait until recording is finished

        # The recording is a numpy array. Vosk expects bytes.
        # We feed the waveform data to the recognizer.
        self.recognizer.AcceptWaveform(recording.tobytes())

        # Get the final result
        result_json = self.recognizer.FinalResult()
        result_dict = json.loads(result_json)
        recognized_text = result_dict.get('text', '')

        print(f"🗣️ YOU SAID: {recognized_text}")
        return recognized_text


if __name__ == '__main__':
    try:
        print("Testing German Recognizer...")
        stt_de = Recognizer(lang='de')
        text_de = stt_de.listen(duration_seconds=5)
        print(f"Recognized (DE): {text_de}")

    except FileNotFoundError as e:
        print(f"ERROR: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")