"""Looped transformer vs normal stack on in-context linear regression (small CPU run).

Each prompt holds n pairs (x_i, y_i = w.x_i) for a fresh random w, then a query x.
The model must predict w.x for the query from the examples alone.

Models:
  one_block   : 1 transformer block, run once
  looped      : the same 1 block run K times, input re-added every loop (input injection)
  stack_12    : 12 different blocks, run once (12x the parameters)

Usage: python looped.py            (full run, writes run_log.txt and loops.png)
       python looped.py --quick    (tiny smoke test)
"""
import argparse, json, math, sys, time
import torch
import torch.nn as nn

p = argparse.ArgumentParser()
p.add_argument("--quick", action="store_true")
args = p.parse_args()

torch.manual_seed(0)
torch.set_num_threads(2)

D = 5            # input dimension
N = 10           # in-context examples per prompt
WIDTH = 64       # model width
TRAIN_LOOPS = 12
STEPS = 100 if args.quick else 2500
BATCH = 128


def batch(bs, n=N):
    w = torch.randn(bs, D, 1)
    x = torch.randn(bs, n + 1, D)
    y = (x @ w).squeeze(-1)                      # (bs, n+1)
    tok = torch.cat([x, y.unsqueeze(-1)], -1)    # each token is [x, y]
    tok[:, -1, -1] = 0.0                         # hide the query's answer
    return tok, y[:, -1]


class Block(nn.Module):
    def __init__(self):
        super().__init__()
        self.ln1 = nn.LayerNorm(WIDTH)
        self.attn = nn.MultiheadAttention(WIDTH, 4, batch_first=True)
        self.ln2 = nn.LayerNorm(WIDTH)
        self.mlp = nn.Sequential(nn.Linear(WIDTH, 4 * WIDTH), nn.GELU(), nn.Linear(4 * WIDTH, WIDTH))

    def forward(self, h):
        a = self.ln1(h)
        h = h + self.attn(a, a, a, need_weights=False)[0]
        return h + self.mlp(self.ln2(h))


class Model(nn.Module):
    def __init__(self, n_blocks):
        super().__init__()
        self.read_in = nn.Linear(D + 1, WIDTH)
        self.blocks = nn.ModuleList([Block() for _ in range(n_blocks)])
        self.read_out = nn.Linear(WIDTH, 1)

    def forward(self, tok, loops=1, all_steps=False):
        p = self.read_in(tok)                    # the prompt, embedded once
        h = torch.zeros_like(p)
        outs = []
        for _ in range(loops):
            h = h + p                            # input injection: Y_{t+1} = M(Y_t + P)
            for b in self.blocks:
                h = b(h)
            outs.append(self.read_out(h[:, -1]).squeeze(-1))
        return outs if all_steps else outs[-1]


def n_params(m):
    return sum(t.numel() for t in m.parameters())


def train(name, model, loops):
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    t0 = time.time()
    for step in range(STEPS):
        tok, target = batch(BATCH)
        if loops > 1:
            # like Yang et al.: average the loss over the last loop iterations
            outs = model(tok, loops=loops, all_steps=True)[loops // 2:]
            loss = sum(((o - target) ** 2).mean() for o in outs) / len(outs)
        else:
            loss = ((model(tok) - target) ** 2).mean()
        opt.zero_grad(); loss.backward(); opt.step()
    return time.time() - t0


@torch.no_grad()
def evaluate(model, loops, tok, target):
    return (((model(tok, loops=loops) - target) ** 2).mean() / D).item()


@torch.no_grad()
def least_squares(tok, target):
    x, y = tok[:, :-1, :D], tok[:, :-1, D]
    w = torch.linalg.lstsq(x, y.unsqueeze(-1)).solution
    pred = (tok[:, -1:, :D] @ w).squeeze()
    return (((pred - target) ** 2).mean() / D).item()


torch.manual_seed(1)
models = {
    "one_block": (Model(1), 1),
    "looped": (Model(1), TRAIN_LOOPS),
    "stack_12": (Model(12), 1),
}
times = {}
for name, (m, loops) in models.items():
    torch.manual_seed(2)
    times[name] = train(name, m, loops)

torch.manual_seed(123)
test_tok, test_y = batch(2000)
zero_err = ((test_y ** 2).mean() / D).item()

lines = []
lines.append(f"task: in-context linear regression, d={D}, {N} examples per prompt, {STEPS} training steps, batch {BATCH}")
lines.append("error = mean squared error on 2000 test prompts / d (lower is better)")
lines.append(f"always predict 0      error {zero_err:.3f}")
lines.append(f"least squares         error {least_squares(test_tok, test_y):.3f}")
for name, (m, loops) in models.items():
    lines.append(f"{name:<10} params {n_params(m):>7,}  loops {loops:>2}  error {evaluate(m, loops, test_tok, test_y):.3f}  train {times[name]:.0f}s")

looped = models["looped"][0]
sweep = [1, 2, 4, 6, 8, 12, 16, 24, 32]
lines.append(f"looped model, trained with {TRAIN_LOOPS} loops, tested with more or fewer loops:")
curve = []
for k in sweep:
    e = evaluate(looped, k, test_tok, test_y)
    curve.append(e)
    lines.append(f"  loops {k:>2}  error {e:.3f}")

out = "\n".join(lines)
print(out)
if not args.quick:
    open("run_log.txt", "w").write(out + "\n")
    json.dump({"sweep": sweep, "curve": curve,
               "stack_12": evaluate(models["stack_12"][0], 1, test_tok, test_y),
               "one_block": evaluate(models["one_block"][0], 1, test_tok, test_y),
               "zero": zero_err}, open("results.json", "w"), indent=1)
