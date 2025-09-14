import argparse
import json
import time
import random
import pandas as pd
from pathlib import Path

from src.main.stt import Recognizer
from src.main.tts import TTS
from src.main.matcher import Matcher
from src.main.gamification import GameState
from src.main import db

DATA_PATH = Path(__file__).parent.parent.parent / "data"


class LanguageBot:
    def __init__(self, user: str, lang: str = None, headless: bool = False):
        self.user = user
        self.headless = headless
        self.lang = lang

        print("Initializing Language Learning Bot...")
        db.initialize_db()
        self.tts = TTS()  # Init TTS early for language selection

        # If language is not provided, ask the user.
        if not self.lang:
            self.lang = self._select_language_interactive()

        if self.lang not in ['de', 'jp']:
            raise ValueError("Language must be 'de' (German) or 'jp' (Japanese)")

        # Now initialize language-specific components
        self.game_state = GameState(self.user)
        self.stt = Recognizer(self.lang)
        self.matcher = Matcher(self.lang)

        dialogue_path = DATA_PATH / "dialogue_flows.json"
        with open(dialogue_path, 'r', encoding='utf-8') as f:
            self.dialogues = json.load(f)[self.lang]

        self.prompt_keys = list(self.dialogues.keys())
        random.shuffle(self.prompt_keys)  # Randomize lesson order
        self.prompt_idx = 0

        # New logic to get un-mastered prompts
        all_prompt_keys = list(self.dialogues.keys())
        mastered_keys = db.get_mastered_intents(self.game_state.user_id)

        unseen_prompt_keys = [key for key in all_prompt_keys if key not in mastered_keys]

        if not unseen_prompt_keys:
            print("🎉 You've mastered all phrases! Starting a review session. 🎉")
            self.prompt_keys = all_prompt_keys  # Review all if everything is mastered
        else:
            self.prompt_keys = unseen_prompt_keys

        random.shuffle(self.prompt_keys)  # Randomize lesson order
        self.prompt_idx = 0

        self.translation_dict = {}
        df = pd.read_csv(DATA_PATH / f"utterances_{self.lang}.csv")
        for _, row in df.iterrows():
            english_phrase = row['english_translation'].lower().strip()
            foreign_phrase = row['canonical'].strip()
            self.translation_dict[english_phrase] = foreign_phrase

    def _select_language_interactive(self) -> str:
        """Asks the user to select a language and listens for the response."""
        prompt = "Welcome! Which language would you like to practice today? German, or Japanese?"
        print(f"🤖 BOT: {prompt}")
        if not self.headless:
            self.tts.speak(prompt, 'en')

        # Use an English recognizer just for this question
        stt_en = Recognizer('en')

        while True:
            response = stt_en.listen(duration_seconds=5).lower()
            if "german" in response or "germany" in response:
                selected_lang_msg = "Great, let's practice German."
                print(f"🤖 BOT: {selected_lang_msg}")
                if not self.headless:
                    self.tts.speak(selected_lang_msg, 'en')
                return 'de'
            elif "japan" in response or "japanese" in response:
                selected_lang_msg = "Okay, let's practice Japanese."
                print(f"🤖 BOT: {selected_lang_msg}")
                if not self.headless:
                    self.tts.speak(selected_lang_msg, 'en')
                return 'jp'
            else:
                retry_prompt = "I'm sorry, I didn't catch that. Please say German, or Japanese."
                print(f"🤖 BOT: {retry_prompt}")
                if not self.headless:
                    self.tts.speak(retry_prompt, 'en')

    def run_loop(self):
        """The main interaction loop for the bot."""
        print("\n--- Starting New Session ---")
        if not self.headless:
            lang_name = "German" if self.lang == 'de' else "Japanese"
            self.tts.speak(f"Welcome back, {self.user}! Let's continue with {lang_name}.", 'en')

        try:
            while self.prompt_idx < len(self.prompt_keys):
                print("\n" + "=" * 40)
                print(self.game_state.get_status_message())
                print("=" * 40)

                intent_id = self.prompt_keys[self.prompt_idx]
                prompt_data = self.dialogues[intent_id]
                prompt_text_english = prompt_data['prompt']

                print(f"💡 PROMPT: {prompt_text_english}")
                if not self.headless:
                    self.tts.speak(prompt_text_english, 'en')
                    time.sleep(0.5)

                recognized_text = self.stt.listen(duration_seconds=6)
                if "how do you say" in recognized_text.lower():
                    self.handle_user_question(recognized_text)
                    # Skip the rest of the loop for this turn
                    continue
                is_correct, _ = self.matcher.match_answer(recognized_text, prompt_data['expected'], intent_id)

                if is_correct:
                    db.mark_as_mastered(self.game_state.user_id, intent_id)

                feedback_text = prompt_data['feedback_correct'] if is_correct else prompt_data['feedback_incorrect']

                if not self.headless:
                    self.tts.speak(feedback_text, self.lang)
                else:
                    print(f"🤖 BOT: {feedback_text}")

                points_delta = self.game_state.update_score(is_correct)
                db.log_interaction(
                    user_id=self.game_state.user_id, lang=self.lang, prompt=prompt_text_english,
                    recognized=recognized_text, expected=json.dumps(prompt_data['expected']),
                    correct=is_correct, points=points_delta
                )

                self.prompt_idx += 1
                time.sleep(1)

            print("\n🎉 Lesson complete! Well done! 🎉")
            if not self.headless:
                self.tts.speak("You have completed the lesson. Great job!", 'en')

        except KeyboardInterrupt:
            print("\nExiting session. Goodbye!")
            if not self.headless:
                self.tts.speak("Goodbye!", 'en')
        except Exception as e:
            print(f"\nAn unexpected error occurred: {e}")

    def handle_user_question(self, text: str):
        """Handles when the user asks 'how do you say X'."""
        text = text.lower()
        # Find the english word the user wants to translate
        try:
            # Simple parsing: assumes the phrase after "say" is what needs translating
            phrase_to_translate = text.split("say")[1].strip()
            if phrase_to_translate in self.translation_dict:
                translation = self.translation_dict[phrase_to_translate]
                response = f"'{phrase_to_translate}' in {'German' if self.lang == 'de' else 'Japanese'} is '{translation}'."
                self.tts.speak(response, 'en')  # Speak the answer in English
                self.tts.speak(translation, self.lang)  # Say the word in the target language
            else:
                response = f"I'm sorry, I don't know how to say '{phrase_to_translate}' yet."
                self.tts.speak(response, 'en')
        except IndexError:
            response = "I'm sorry, I didn't understand your question. Try saying 'how do you say apple'."
            self.tts.speak(response, 'en')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Run the Language Learning Bot.")
    # --lang is now optional!
    parser.add_argument("--lang", required=False, choices=['de', 'jp'], help="Language to practice ('de' or 'jp').")
    parser.add_argument("--user", required=True, help="Username for the session.")
    parser.add_argument("--headless", action='store_true', help="Run in headless mode (no audio output).")
    args = parser.parse_args()

    bot = LanguageBot(user=args.user, lang=args.lang, headless=args.headless)
    bot.run_loop()