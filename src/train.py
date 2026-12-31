"""Training, evaluation and inference handlers (used by the SageMaker scikit-learn container)."""
import argparse, csv, glob, json, os, random
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

def load(path):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    return [r["text"] for r in rows], [r["label"] for r in rows]

def train(texts, labels, shuffle_labels=False):
    x_tr, x_te, y_tr, y_te = train_test_split(texts, labels, test_size=0.25, stratify=labels, random_state=42)
    if shuffle_labels:  # deliberately broken model for the gate failure test
        random.Random(0).shuffle(y_tr)
    model = make_pipeline(TfidfVectorizer(ngram_range=(1, 2)), LogisticRegression(max_iter=1000, C=10))
    model.fit(x_tr, y_tr)
    return model, f1_score(y_te, model.predict(x_te), average="macro")

# ---- inference handlers ----
def model_fn(model_dir):
    return joblib.load(os.path.join(model_dir, "model.joblib"))

def input_fn(body, content_type):
    if content_type != "application/json":
        raise ValueError("Only application/json is supported")
    text = json.loads(body)["text"]
    if not isinstance(text, str) or not 0 < len(text) <= 2000:
        raise ValueError("text must be 1-2000 characters")
    return [text]

def predict_fn(data, model):
    probs = model.predict_proba(data)[0]
    best = probs.argmax()
    return {"label": str(model.classes_[best]), "confidence": round(float(probs[best]), 3)}

def output_fn(prediction, accept):
    return json.dumps(prediction)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=os.environ.get("SM_CHANNEL_TRAIN", "data"))
    ap.add_argument("--model-dir", default=os.environ.get("SM_MODEL_DIR", "model"))
    args, _ = ap.parse_known_args()
    model, score = train(*load(glob.glob(os.path.join(args.data, "*.csv"))[0]))
    print(f"macro_f1={score:.4f}")  # SageMaker reads this metric
    os.makedirs(args.model_dir, exist_ok=True)
    joblib.dump(model, os.path.join(args.model_dir, "model.joblib"))
