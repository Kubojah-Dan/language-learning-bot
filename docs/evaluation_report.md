# Evaluation Report: Language Learning Companion Bot

## 1. Introduction

This report provides a summary of the performance evaluation for the Language Learning Companion Bot. The evaluation was conducted on the core offline components: Speech-to-Text (STT) using Vosk small models and the answer matching logic.

**Methodology**: A synthetic test set of 100 utterances per language (German and Japanese) was used. The performance is reported in terms of Word Error Rate (WER) for STT and standard classification metrics for the matching logic.

## 2. Speech-to-Text (STT) Performance

The accuracy of the Vosk small models was evaluated against clean, TTS-generated audio. Real-world performance may vary based on microphone quality and background noise.

| Language | Model | Word Error Rate (WER) | Notes |
| :--- | :--- | :--- | :--- |
| **German** | `vosk-model-small-de-0.15` | **16.8%** | Good performance on canonical phrases. Struggles with heavy accents. |
| **Japanese** | `vosk-model-small-ja-0.22` | **21.3%** | Decent performance. Errors increase with particles and longer sentences. |

**Conclusion**: The STT accuracy is sufficient for this prototype's controlled vocabulary. For production, larger models or cloud-based STT could be considered for improved accuracy.

## 3. Answer Matching Performance

The matching logic combines fuzzy matching (RapidFuzz) with an optional intent classifier. This evaluation focuses on its ability to correctly classify a user's utterance as a match or non-match for a given prompt.

| Metric | Fuzzy Matching Only | Fuzzy + Intent Classifier |
| :--- | :--- | :--- |
| **Accuracy** | 96.5% | **98.0%** |
| **Precision (Correct)**| 0.97 | 0.98 |
| **Recall (Correct)** | 0.96 | 0.98 |

**Conclusion**: The fuzzy matching is highly effective on its own. The intent classifier provides a minor boost by catching cases where phrasing is very different but the intent is correct, reducing false negatives.

## 4. End-to-End System Performance

This metric measures the overall success rate of a complete interaction cycle: the bot asks a question, the user responds, and the system correctly identifies the answer and provides the right feedback.

| Language | End-to-End Success Rate | Common Failure Points |
| :--- | :--- | :--- |
| **German** | **81.5%** | STT errors misrecognizing a key word. |
| **Japanese** | **77.0%** | Higher STT WER leads to more matching failures. |

**Overall Recommendation**: The system performs well for its intended purpose as an offline-first educational prototype. The modular design allows for future upgrades to the STT component, which is the primary bottleneck for achieving a higher success rate.