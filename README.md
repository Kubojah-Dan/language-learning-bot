# Language Learning Companion Bot

This repository contains the complete source code for a real-time, multilingual language learning bot. The bot is designed to run offline on a Raspberry Pi 4, helping English-speaking teens learn beginner-level German and Japanese.

## Features

-   **Offline First**: Core functionality (STT, TTS, logic) runs 100% offline using Vosk and pyttsx3.
-   **Multilingual**: Supports German (`de`) and Japanese (`jp`) out of the box.
-   **Core Curriculum**: Covers greetings, numbers, colors, fruits, directions, and basic info.
-   **Gamification**: Tracks user progress with points, levels, and streaks stored in a local SQLite database.
-   **Deterministic Dialogue**: Uses a template-based system with fuzzy matching for reliable interaction.
-   **Optional Intent Classifier**: Includes scripts to train a lightweight ML model to enhance matching.
-   **Raspberry Pi Ready**: Comes with a detailed deployment guide and a `systemd` service file for auto-starting on boot.
-   **Developer Friendly**: Includes a `Dockerfile` for easy setup on a development machine, plus unit and end-to-end evaluation scripts.

## Quickstart (Development on Laptop/PC)

1.  **Clone the repository:**
    ```bash
    git clone <repository_url>
    cd language-learning-bot
    ```

2.  **Set up the Python virtual environment:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    ```

3.  **Download Vosk Speech Recognition Models:**
    -   **German (Small Model):**
        ```bash
        mkdir -p models/vosk-de
        wget -O models/vosk-de.zip [https://alphacephei.com/vosk/models/vosk-de.zip](https://alphacephei.com/vosk/models/vosk-model-small-de-0.15.zip)
        unzip models/vosk-de.zip -d models/vosk-de
        mv models/vosk-de/vosk-de/* models/vosk-de/
        rm -rf models/vosk-de.zip models/vosk-de/vosk-de
        ```
    -   **Japanese (Small Model):**
        ```bash
        mkdir -p models/vosk-jp
        wget -O models/vosk-jp.zip [https://alphacephei.com/vosk/models/vosk-jp.zip](https://alphacephei.com/vosk/models/vosk-model-small-ja-0.22.zip)
        unzip models/vosk-jp.zip -d models/vosk-jp
        mv models/vosk-jp/vosk-jp/* models/vosk-jp/
        rm -rf models/vosk-jp.zip models/vosk-jp/vosk-jp
        ```

4.  **(Optional) Train the Intent Classifier:**
    ```bash
    # For German
    python src/main/intent_trainer.py --data data/utterances_de.csv --out models/intent_clf_de.joblib

    # For Japanese
    python src/main/intent_trainer.py --data data/utterances_jp.csv --out models/intent_clf_jp.joblib
    ```

5.  **Run the Bot:**
    ```bash
    # Run in German for user 'Alex'
    python src/main/run_bot.py --lang de --user Alex

    # Run in Japanese for user 'Alex'
    python src/main/run_bot.py --lang jp --user Alex
    ```

## Deployment on Raspberry Pi 4

For detailed, step-by-step instructions on setting up the bot on a Raspberry Pi, see the guide: `deploy_pi.md`.

## Running Tests and Evaluation

-   **Unit Tests**: Run core logic tests using `pytest`.
    ```bash
    pytest -q
    ```
-   **Evaluation**: To evaluate STT and end-to-end performance, see the generated `docs/evaluation_report.md`. The scripts can be run manually if you generate or provide test audio samples.

## Project Structure

-   `data/`: Contains utterance CSVs, dialogue flows, and sample audio.
-   `deploy_pi.md`: Step-by-step Raspberry Pi 4 deployment guide.
-   `models/`: Stores Vosk models and the trained intent classifier.
-   `src/`: All Python source code.
    -   `src/main`: Core application logic.
    -   `src/tests`: Unit tests.
-   `docs/`: Contains the evaluation report and presentation content.
-   `systemd/`: `systemd` service file for running the bot on boot.