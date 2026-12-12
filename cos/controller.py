"""Controller: Trained Softmax intent classifier over embeddings with regex fallback."""
import re
from dataclasses import dataclass
from .classifier import load_or_train

GREET = {"hi", "hii", "hiii", "hello", "hey", "heya", "hola", "yo", "sup",
         "good morning", "good afternoon", "good evening", "good night"}
CASUAL = re.compile(r"^(how are (you|u)|how r u|what'?s up|thanks?|thank you|ok(ay)?|cool|nice|great|bye|good ?bye|who are you|what are you|what can you do)\b[\s?!.]*$")
PLAN = re.compile(r"\b(plan|roadmap|road map|schedule|timetable|steps to|step by step|study plan|strategy|"
                  r"how (do|can|should) i (start|begin|learn|become|prepare|build|crack|get)|"
                  r"want to (learn|become|build|start|crack|get))\b")

REASONS = {
    "greeting": "instant greeting, no model call",
    "chat": "short conversational reply",
    "plan": "tailored numbered plan",
    "answer": "direct answer with relevant memory/notes",
}


@dataclass
class Route:
    mode: str          # greeting | chat | answer | plan
    reason: str
    confidence: float = 1.0
    method: str = "rule"


def _regex_route(text):
    t = text.lower().strip().rstrip("!.? ")
    if t in GREET:
        return Route("greeting", f"greeting -> {REASONS['greeting']}", 1.0, "fast-path")
    if CASUAL.match(text.lower().strip()):
        return Route("chat", f"casual talk -> {REASONS['chat']}", 1.0, "rule")
    if PLAN.search(t):
        return Route("plan", f"planning request -> {REASONS['plan']}", 1.0, "rule")
    return Route("answer", f"question -> {REASONS['answer']}", 1.0, "rule")


def route(text):
    return _regex_route(text)


class Controller:
    """Routes user input using trained Softmax classifier, falling back to regex when offline."""

    def __init__(self, embed=None, model_path="data/intent_model.json", min_conf=0.38):
        self.embed = embed
        self.model_path = model_path
        self.min_conf = min_conf
        self._clf = None
        self._disabled = embed is None

    def _ensure_model(self):
        if self._clf is not None or self._disabled:
            return self._clf is not None
        clf = load_or_train(self.embed, model_path=self.model_path)
        if clf is None:
            self._disabled = True
            return False
        self._clf = clf
        return True

    def classify(self, text):
        t = text.lower().strip().rstrip("!.? ")
        if t in GREET:
            return Route("greeting", f"greeting -> {REASONS['greeting']}", 1.0, "fast-path")
        if not self._ensure_model():
            return _regex_route(text)
        qv = self.embed(text)
        if not qv:
            self._disabled = True
            return _regex_route(text)
        mode, prob = self._clf.predict(qv)
        if prob < self.min_conf:
            return _regex_route(text)
        return Route(
            mode,
            f"softmax ML ({mode}, conf={prob:.2f}) -> {REASONS[mode]}",
            round(prob, 2),
            "softmax-ml",
        )
