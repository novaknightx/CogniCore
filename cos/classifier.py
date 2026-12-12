"""Multinomial Logistic Regression (Softmax + Cross-Entropy + L2) trained on sentence embeddings."""
import hashlib, json, math, os

CLASSES = ["greeting", "chat", "plan", "answer"]

TRAIN_DATA = [
    # greeting (14)
    ("hi", "greeting"), ("hello", "greeting"), ("hey", "greeting"), ("hi there", "greeting"),
    ("hello buddy", "greeting"), ("good morning", "greeting"), ("good afternoon", "greeting"),
    ("good evening", "greeting"), ("good night", "greeting"), ("hey friend", "greeting"),
    ("hola", "greeting"), ("sup", "greeting"), ("namaste", "greeting"), ("greetings", "greeting"),
    # chat (16)
    ("how are you", "chat"), ("how are you doing", "chat"), ("what's up", "chat"),
    ("thank you so much", "chat"), ("thanks for your help", "chat"), ("thanks", "chat"),
    ("okay got it", "chat"), ("sounds good to me", "chat"), ("nice job", "chat"),
    ("cool thanks", "chat"), ("great", "chat"), ("bye", "chat"), ("see you soon", "chat"),
    ("who are you", "chat"), ("what can you do", "chat"), ("tell me about yourself", "chat"),
    # plan (17)
    ("give me a roadmap to learn machine learning", "plan"),
    ("create a study plan for Python", "plan"),
    ("make a 30 day schedule for interview prep", "plan"),
    ("step by step guide to build a web app", "plan"),
    ("what steps should I follow to get an AI job", "plan"),
    ("outline a strategy to learn deep learning", "plan"),
    ("plan my weekly DSA practice", "plan"),
    ("how should I start learning data science", "plan"),
    ("roadmap for becoming a backend developer", "plan"),
    ("help me structure my final year project timeline", "plan"),
    ("give me a checklist to prepare for placements", "plan"),
    ("how can I transition into NLP engineering", "plan"),
    ("build a revision timetable for physics exams", "plan"),
    ("show me the steps to deploy a Flask app", "plan"),
    ("what is the best sequence to learn PyTorch", "plan"),
    ("suggest a 2 week sprint plan for coding", "plan"),
    ("layout a path for mastering SQL and databases", "plan"),
    # answer (21)
    ("what is overfitting", "answer"),
    ("explain Newton's first law", "answer"),
    ("what is a Python list", "answer"),
    ("how does gradient descent work", "answer"),
    ("define supervised learning", "answer"),
    ("what is momentum in physics", "answer"),
    ("what does GPU stand for", "answer"),
    ("explain neural networks simply", "answer"),
    ("what is a dictionary in Python", "answer"),
    ("how does backpropagation compute gradients", "answer"),
    ("what is the difference between speed and velocity", "answer"),
    ("why does regularization prevent overfitting", "answer"),
    ("what is transfer learning", "answer"),
    ("explain kinetic energy with a formula", "answer"),
    ("my name is Aman and I study computer science", "answer"),
    ("I am a third year engineering student", "answer"),
    ("I prefer concise bulleted answers", "answer"),
    ("what is my name", "answer"),
    ("what is my goal", "answer"),
    ("where do I study", "answer"),
    ("what backup skill do I prefer", "answer"),
]


def _normalize(v):
    norm = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / norm for x in v]


def _softmax(logits):
    m = max(logits)
    exps = [math.exp(z - m) for z in logits]
    s = sum(exps) or 1.0
    return [e / s for e in exps]


class SoftmaxClassifier:
    """Pure-Python Multinomial Logistic Regression over embedding vectors."""

    def __init__(self, classes=CLASSES):
        self.classes = list(classes)
        self.W = []
        self.b = []
        self.loss_history = []
        self.train_acc = 0.0

    def fit(self, X, y_labels, epochs=220, lr=0.9, l2=1e-3):
        n = len(X)
        d = len(X[0])
        c = len(self.classes)
        idx_map = {lbl: i for i, lbl in enumerate(self.classes)}
        Y = [idx_map[lbl] for lbl in y_labels]
        Xn = [_normalize(v) for v in X]

        self.W = [[0.0] * d for _ in range(c)]
        self.b = [0.0] * c
        self.loss_history = []

        for ep in range(epochs):
            gW = [[0.0] * d for _ in range(c)]
            gb = [0.0] * c
            loss = 0.0
            correct = 0

            for x, yi in zip(Xn, Y):
                logits = [sum(w * xj for w, xj in zip(self.W[k], x)) + self.b[k] for k in range(c)]
                probs = _softmax(logits)
                loss -= math.log(max(probs[yi], 1e-12))
                if max(range(c), key=lambda k: probs[k]) == yi:
                    correct += 1
                for k in range(c):
                    err = probs[k] - (1.0 if k == yi else 0.0)
                    gb[k] += err
                    wk = gW[k]
                    for j in range(d):
                        wk[j] += err * x[j]

            reg = 0.5 * l2 * sum(w * w for row in self.W for w in row)
            loss = loss / n + reg
            if ep == 0 or (ep + 1) % 25 == 0 or ep == epochs - 1:
                self.loss_history.append(round(loss, 4))
            self.train_acc = round(correct / n, 4)

            step = lr / n
            for k in range(c):
                self.b[k] -= step * gb[k]
                for j in range(d):
                    self.W[k][j] -= step * gW[k][j] + lr * l2 * self.W[k][j]
        return self

    def predict(self, vec):
        x = _normalize(vec)
        logits = [sum(w * xj for w, xj in zip(row, x)) + bi for row, bi in zip(self.W, self.b)]
        probs = _softmax(logits)
        best = max(range(len(self.classes)), key=lambda k: probs[k])
        return self.classes[best], probs[best]

    def to_dict(self, sig=""):
        return {
            "sig": sig,
            "classes": self.classes,
            "W": self.W,
            "b": self.b,
            "loss_history": self.loss_history,
            "train_acc": self.train_acc,
        }

    @classmethod
    def from_dict(cls, data):
        obj = cls(classes=data["classes"])
        obj.W = data["W"]
        obj.b = data["b"]
        obj.loss_history = data.get("loss_history", [])
        obj.train_acc = data.get("train_acc", 0.0)
        return obj


def dataset_signature():
    raw = json.dumps(TRAIN_DATA, sort_keys=True).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:16]


def load_or_train(embed, model_path="data/intent_model.json"):
    sig = dataset_signature()
    if model_path and os.path.exists(model_path):
        try:
            with open(model_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if data.get("sig") == sig and data.get("W"):
                return SoftmaxClassifier.from_dict(data)
        except Exception:
            pass

    X, y = [], []
    for text, label in TRAIN_DATA:
        vec = embed(text)
        if not vec:
            return None
        X.append(vec)
        y.append(label)
    clf = SoftmaxClassifier().fit(X, y)
    if model_path:
        try:
            d = os.path.dirname(model_path)
            if d:
                os.makedirs(d, exist_ok=True)
            with open(model_path, "w", encoding="utf-8") as f:
                json.dump(clf.to_dict(sig=sig), f)
        except Exception:
            pass
    return clf
