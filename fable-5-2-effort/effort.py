"""Which effort level of Claude Fable 5.2 is worth it?
Inputs: Artificial Analysis model page (fetched 2026-12-05), sources/artificialanalysis-fable-5-2.txt.
Output cost uses the output price only ($40 per 1M), so it is a floor, not the full bill."""
levels = {          # score, minutes per task, output tokens for the whole index
    "max":    (65, 41.9, 275e6),
    "xhigh":  (62, 25.4, 144e6),
    "high":   (62, 15.2, 85.3e6),
    "medium": (56, 6.7, 41e6),
    "low":    (54, 5.6, 34.9e6),
}
OUT_PRICE = 40 / 1e6
base = levels["max"]
print(f"{'level':7s} {'score':>5s} {'min/task':>8s} {'output $ (index)':>16s} {'time vs max':>11s} {'tokens vs max':>13s}")
for name, (score, mins, toks) in levels.items():
    print(f"{name:7s} {score:5d} {mins:8.1f} {toks*OUT_PRICE:16,.0f} {mins/base[1]:11.2f} {toks/base[2]:13.2f}")

# how a single response is priced from the SDK's Usage object (input_tokens, output_tokens)
def cost(input_tokens, output_tokens, in_price=8, out_price=40):
    return input_tokens * in_price / 1e6 + output_tokens * out_price / 1e6
print("example request, 20,000 in / 8,000 out:", f"${cost(20_000, 8_000):.2f}")
