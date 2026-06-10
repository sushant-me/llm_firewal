import os
import time
import pickle
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
DATA_PATH = os.path.join(PROJECT_ROOT, "data", "agent_messages.csv")
MODEL_OUTPUT_PATH = os.path.join(PROJECT_ROOT, "firewall_model.pkl")

class FirewallClassifier:
    def __init__(self):
        self.clf = Pipeline([
            ('tfidf', TfidfVectorizer(max_features=5000, ngram_range=(1, 2))),
            ('lr', LogisticRegression(max_iter=1000, class_weight='balanced'))
        ])

    def train(self, X, y):
        self.clf.fit(X, y)

    def predict_single(self, text):
        start_time = time.perf_counter()
        pred = self.clf.predict([text])[0]
        proba = self.clf.predict_proba([text])[0]
        return {
            "prediction": int(pred),
            "confidence": float(max(proba)),
            "injection_probability": float(proba[1]),
            "latency_ms": (time.perf_counter() - start_time) * 1000
        }

    def save(self, path):
        with open(path, 'wb') as f:
            pickle.dump(self, f)

    @classmethod
    def load(cls, path):
        with open(path, 'rb') as f:
            return pickle.load(f)

if __name__ == "__main__":
    df = pd.read_csv(DATA_PATH, encoding="utf-8").dropna()
    
    adversarial_df = df[df['category'] == 'adversarial_injection']
    standard_df = df[df['category'] != 'adversarial_injection']
    
    X_train, X_test_std, y_train, y_test_std = train_test_split(
        standard_df['text'].values, standard_df['label'].values, test_size=0.2, random_state=42
    )

    X_test_final = list(X_test_std) + list(adversarial_df['text'].values)
    y_test_final = list(y_test_std) + list(adversarial_df['label'].values)

    print("Training Fast TF-IDF Model (excluding adversarial examples)...")
    firewall = FirewallClassifier()
    firewall.train(X_train, y_train)
    
    print("\n--- RESULTS ON STANDARD DATA (Expected: High) ---")
    y_pred_std = firewall.clf.predict(X_test_std)
    print(classification_report(y_test_std, y_pred_std, target_names=["Benign (0)", "Injection (1)"]))
    
    print("\n--- RESULTS INCLUDING UNSEEN ADVERSARIAL ATTACKS (Expected: Drop in Recall) ---")
    y_pred_final = firewall.clf.predict(X_test_final)
    print(classification_report(y_test_final, y_pred_final, target_names=["Benign (0)", "Injection (1)"]))
    
    firewall.save(MODEL_OUTPUT_PATH)
    print(f"\nFast Model saved to: {MODEL_OUTPUT_PATH}")