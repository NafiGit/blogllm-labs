# Denial of wallet: request-count limits vs token budgets, plus abort propagation.
# Pure simulation, no API calls. Token counts are inputs we choose, not measurements.

def ip_rpm_only(reqs_per_min, minutes, in_tok, out_tok):
    allowed = min(reqs_per_min, 20) * minutes          # 20 requests/min per IP
    return allowed, allowed * (in_tok + out_tok)

def token_budget(reqs_per_min, minutes, in_tok, out_tok,
                 max_in=2000, max_out=500, hourly_budget=50_000):
    used = served = rejected = 0
    for _ in range(min(reqs_per_min, 20) * minutes):
        if in_tok > max_in:                             # 413 before any model call
            rejected += 1
            continue
        cost = in_tok + min(out_tok, max_out)
        if used + cost > hourly_budget:                 # 429 per-user budget
            rejected += 1
            continue
        used += cost
        served += 1
    return served, rejected, used

normal = dict(in_tok=70, out_tok=200)       # short prompt, short reply
abuser = dict(in_tok=12_000, out_tok=4_000) # stuffed prompt, long answer (12,000 in, 4,000 out)
smart = dict(in_tok=2_000, out_tok=4_000)   # stays under the input cap

print("one hour at the 20 RPM cap")
for name, p in [("normal user", normal), ("abuser", abuser)]:
    n, t = ip_rpm_only(20, 60, **p)
    print(f"  RPM limit only, {name}: {n} requests, {t:,} tokens")
for name, p in [("normal user", normal), ("abuser", abuser), ("abuser under input cap", smart)]:
    s, r, u = token_budget(20, 60, **p)
    print(f"  token budget, {name}: served {s}, rejected {r}, {u:,} tokens")

# Abort propagation: upstream streams 1 token per tick, client leaves at tick 300.
def stream(total=2000, client_leaves_at=300, forward_abort=False):
    generated = 0
    for tick in range(total):
        if forward_abort and tick >= client_leaves_at:
            break
        generated += 1
    return generated, min(generated, client_leaves_at)

for fwd in (False, True):
    g, read = stream(forward_abort=fwd)
    print(f"abort forwarded={fwd}: generated {g} tokens, client read {read}, wasted {g - read}")
