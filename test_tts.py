import pyttsx3

try:
    print("Attempting to initialize TTS engine...")
    engine = pyttsx3.init()

    print("TTS engine initialized successfully.")
    engine.say("Text to speech is working.")

    print("Attempting to speak...")
    engine.runAndWait()

    print("Test complete. If you heard the audio, TTS is working correctly.")

except Exception as e:
    print(f"An error occurred: {e}")