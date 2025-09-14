import argparse
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import joblib


def train(data_path: str, output_path: str, test_split: float):
    """
    Trains a TF-IDF + Logistic Regression classifier on the utterance data.
    """
    print(f"Loading data from {data_path}...")
    df = pd.read_csv(data_path)

    # Combine canonical and variants into a single text column and target column
    texts = []
    labels = []
    for _, row in df.iterrows():
        intent_id = row['intent_id']
        # Add canonical
        texts.append(row['canonical'])
        labels.append(intent_id)
        # Add variants
        for i in range(1, 5):
            variant = row[f'variant_{i}']
            if pd.notna(variant):
                texts.append(variant)
                labels.append(intent_id)

    print(f"Total training examples: {len(texts)}")

    # Create the model pipeline
    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(max_features=2000, ngram_range=(1, 2))),
        ('clf', LogisticRegression(solver='liblinear', C=10, random_state=42))
    ])

    if test_split > 0:
        print(f"Splitting data for testing ({test_split * 100}% test set)...")
        X_train, X_test, y_train, y_test = train_test_split(
            texts, labels, test_size=test_split, random_state=42, stratify=labels
        )
        print("Training model...")
        pipeline.fit(X_train, y_train)

        print("\n--- Evaluation on Test Set ---")
        y_pred = pipeline.predict(X_test)
        print(classification_report(y_test, y_pred))
    else:
        print("Training model on all data...")
        pipeline.fit(texts, labels)

    print(f"Saving model to {output_path}...")
    joblib.dump(pipeline, output_path, compress=3)
    print("Model training complete.")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Train an intent classifier.")
    parser.add_argument("--data", required=True, help="Path to the input CSV utterance file.")
    parser.add_argument("--out", required=True, help="Path to save the trained model (.joblib).")
    parser.add_argument("--test-split", type=float, default=0.2, help="Fraction of data to use for testing.")
    args = parser.parse_args()

    train(args.data, args.out, args.test_split)