"""Right once vs right every time.
pass^k estimator from tau-bench (sierra-research/tau-bench, tau_bench/run.py):
  with n samples of which c are correct, P(k fresh tries all correct) ~ C(c, k) / C(n, k)
A Humanity's First Exam style family = 4 variants, each needs 4 of 4 correct -> 16 answers."""
import random
from math import comb

def pass_hat_k(c, n, k):
    return comb(c, k) / comb(n, k)

def family_score(correct_counts, n=6, k=4):
    s = 1.0
    for c in correct_counts:
        s *= pass_hat_k(c, n, k)
    return s

print("one variant, 6 samples, k=4:")
for c in (6, 5, 4, 3):
    print(f"  {c}/6 correct -> pass^4 = {pass_hat_k(c, 6, 4):.3f}")

FAMILIES, VARIANTS, N = 136, 4, 6

def simulate(kind, seed=0):
    rng = random.Random(seed)
    fams = []
    for _ in range(FAMILIES):
        counts = []
        for v in range(VARIANTS):
            if kind == "independent":
                counts.append(sum(rng.random() < 0.978 for _ in range(N)))
            else:  # clustered: most families perfect, some have one weak variant
                weak = v == 0 and rng.random() < 0.2
                p = 0.56 if weak else 1.0
                counts.append(sum(rng.random() < p for _ in range(N)))
        fams.append(counts)
    single = sum(sum(f) for f in fams) / (FAMILIES * VARIANTS * N)
    fam = sum(family_score(f) for f in fams) / FAMILIES
    return single, fam

for kind in ("independent", "clustered"):
    single, fam = simulate(kind)
    print(f"{kind:11s}  single-answer accuracy={single:.3f}  family reliability={fam:.3f}")

print("if errors were independent, 16 answers at 0.978 each:", round(0.978 ** 16, 3))
print("an agent doing 50 steps at 0.978 each finishes clean:", round(0.978 ** 50, 3))
