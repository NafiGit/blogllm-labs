"""How a multiple-choice eval scores a model, the way lm-evaluation-harness does it.

The "model" here is a tiny character trigram language model, so everything runs on a laptop
in under a second. The scoring code mirrors lm_eval/api/task.py (multiple_choice):
  acc      -> argmax of summed log-likelihood of each answer
  acc_norm -> argmax of log-likelihood divided by the answer's length in characters
Run: python score.py
"""
import math, collections

CORPUS = """
water boils at one hundred degrees. ice melts when it gets warm. the sun is a star.
plants need light and water to grow. the moon goes around the earth. the earth goes around the sun.
a magnet pulls on iron. sound travels through air. light travels faster than sound.
animals need food and water. fish breathe with gills. birds have feathers and lay eggs.
rain falls from clouds. wind is moving air. rocks can break into sand over a long time.
heat moves from hot things to cold things. metal spoons get hot in soup. wood floats on water.
""" * 3

def train(text, n=3):
    counts = collections.defaultdict(collections.Counter)
    pad = "~" * (n - 1)
    t = pad + text
    for i in range(n - 1, len(t)):
        counts[t[i - n + 1:i]][t[i]] += 1
    vocab = set(text) | {"?"}
    return counts, vocab, n

def loglik(model, context, continuation, k=0.1):
    """log P(continuation | context), summed over characters, add-k smoothing"""
    counts, vocab, n = model
    t = ("~" * (n - 1) + context)[-(n - 1):] + continuation
    ll = 0.0
    for i in range(n - 1, len(t)):
        c = counts[t[i - n + 1:i]]
        ll += math.log((c[t[i]] + k) / (sum(c.values()) + k * len(vocab)))
    return ll

QUESTIONS = [  # written for this demo: (question, choices, index of the right answer)
    ("what do plants need to grow?", ["rocks", "light and water", "iron", "sand"], 1),
    ("what does a magnet pull on?", ["iron", "wood", "the water in a river", "feathers"], 0),
    ("what do fish breathe with?", ["air", "gills", "the leaves on trees", "sand"], 1),
    ("what is the sun?", ["a star", "a moon", "a big rock that floats on water", "ice"], 0),
    ("which travels faster?", ["sound", "light", "wind", "rain"], 1),
    ("what falls from clouds?", ["rain", "fish", "the moon and the earth", "iron"], 0),
    ("what lays eggs?", ["rocks", "birds", "metal spoons", "sand"], 1),
    ("where does heat move?", ["from cold to hot", "from hot things to cold things", "up only", "nowhere"], 1),
]

def evaluate(model, template):
    acc = acc_norm = 0
    for q, choices, gold in QUESTIONS:
        ctx = template.format(q=q)
        lls = [loglik(model, ctx, " " + c) for c in choices]
        pred = max(range(len(choices)), key=lambda i: lls[i])
        pred_norm = max(range(len(choices)), key=lambda i: lls[i] / len(choices[i]))
        acc += pred == gold; acc_norm += pred_norm == gold
    n = len(QUESTIONS)
    return acc / n, acc_norm / n

if __name__ == "__main__":
    m = train(CORPUS)
    a, an = evaluate(m, "Question: {q}\nAnswer:")
    print(f"acc={a:.3f}  acc_norm={an:.3f}  ({len(QUESTIONS)} questions)")
    q, choices, gold = QUESTIONS[2]
    ctx = "Question: " + q + "\nAnswer:"
    print("\nexample:", q)
    for c in choices:
        ll = loglik(m, ctx, " " + c)
        print(f"  {c!r:24} loglik={ll:7.2f}  per_char={ll/len(c):6.2f}")
