import pyttsx3
import platform


class TTS:
    """
    Text-to-Speech class.
    This class creates a new engine instance for each call to speak()
    as a robust workaround for driver instability issues in loops.
    """

    def __init__(self):
        # Initialization is now handled within the speak method.
        pass

    def speak(self, text: str, lang: str):
        """
        Speaks the given text by creating a new, temporary TTS engine instance.
        """
        print(f"🤖 BOT: {text}")
        try:
            # 1. Create a fresh TTS engine instance for this specific utterance
            driver_name = None
            if platform.system() == 'Windows':
                driver_name = 'sapi5'
            engine = pyttsx3.init(driverName=driver_name)

            # 2. Set properties for this instance
            engine.setProperty('rate', 150)

            # Attempt to find a language-specific voice
            voice_id = None
            if lang == 'de':
                for voice in engine.getProperty('voices'):
                    # Look for a common identifier for German voices
                    if 'german' in voice.name.lower() or 'hedda' in voice.name.lower():
                        voice_id = voice.id
                        break

            if voice_id:
                engine.setProperty('voice', voice_id)

            # 3. Queue the text and speak
            engine.say(text)
            engine.runAndWait()

            # 4. The engine instance is automatically destroyed when this method ends

        except Exception as e:
            print(f"Error in TTS: {e}. Could not play audio.")


if __name__ == '__main__':
    tts_engine = TTS()
    print("Testing German TTS...")
    tts_engine.speak("Hallo, wie geht es Ihnen?", "de")
    print("\nTesting English TTS...")
    tts_engine.speak("Hello, how are you?", "en")