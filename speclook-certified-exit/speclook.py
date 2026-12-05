# The decision rules of SpecLook (arXiv:2611.23483), Eqs. 2, 3 and 5, on toy numbers.
# The probabilities below are made up to show how the rules behave; they are not model outputs.
import math

TAU = 0.98   # exit threshold used for every benchmark in the paper
DELTA = 1.0  # glimpse check: reject if the Overseer's "yes" log-odds < delta

def certified_exit(a0, c0, a1, c1, tau=TAU):
    """Eq. 2: accept the Scout's draft only if zooming did not change it and both views are confident."""
    return a0 == a1 and min(c0, c1) >= tau

def glimpse_ok(yes_logodds, delta=DELTA):
    return yes_logodds >= delta

def fuse(dists):
    """Eq. 3: product of experts, argmax of summed log-probabilities."""
    answers = dists[0].keys()
    score = {a: sum(math.log(d[a]) for d in dists) for a in answers}
    return max(score, key=score.get)

def pooled(dists, a):
    """Normalized geometric mean of the pairs, used as the escalated reliability score (Eq. 5)."""
    n = len(dists)
    raw = {b: math.exp(sum(math.log(d[b]) for d in dists) / n) for b in dists[0]}
    return raw[a] / sum(raw.values())

print(f"glimpse check passes when P(yes) >= sigmoid({DELTA}) = {1/(1+math.exp(-DELTA)):.3f}")

# Case 1: confident and stable after zooming -> certified exit, reliability 1 + min(c0, c1)
print("case 1 exit:", certified_exit("blue", 0.991, "blue", 0.993),
      "reliability:", round(1 + min(0.991, 0.993), 3))

# Case 2: the paper's Figure 3 pattern: confident on the whole image, answer changes after zoom
print("case 2 exit:", certified_exit("blue", 0.986, "silver", 0.95))
print("case 2 plain confidence rule would accept:", 0.986 >= TAU)

# Case 2 escalates: fuse Scout on the zoomed view with Overseer on the whole image
scout_zoom = {"blue": 0.03, "silver": 0.95, "white": 0.02}
overseer_whole = {"blue": 0.40, "silver": 0.45, "white": 0.15}
ans = fuse([scout_zoom, overseer_whole])
print("case 2 fused answer:", ans, "reliability:", round(pooled([scout_zoom, overseer_whole], ans), 3))

# Speed: seconds per question from the paper's Figure 1 (DeepEyes-7B as the expert)
agent, speclook, fast = 9.92, 1.28, 1.00
print(f"speedup SpecLook: {agent/speclook:.1f}x, SpecLook-Fast: {agent/fast:.1f}x")
