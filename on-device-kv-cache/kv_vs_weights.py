"""Weights vs KV cache memory for real model configs (config.json from Hugging Face, pinned commits in sources/)."""
import glob, json, os, urllib.request

PINNED = {  # model id -> Hugging Face commit
    "Qwen/Qwen2.5-0.5B-Instruct": "7ae557604adf67be50417f59c2c2f167def9a775",
    "Qwen/Qwen2.5-1.5B-Instruct": "989aa7980e4cf806f80c7fef2b1adb7bc71aa306",
    "Qwen/Qwen2.5-7B-Instruct": "a09a35458c702b33eeacc393d103063234e8bc28",
    "HuggingFaceTB/SmolLM2-1.7B-Instruct": "31b70e2e869a7173562077fd711b654946d38674",
}
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sources")
os.makedirs(here, exist_ok=True)
for mid, sha in PINNED.items():
    f = os.path.join(here, f"{mid.replace('/', '_')}-{sha}.config.json")
    if not os.path.exists(f):
        urllib.request.urlretrieve(f"https://huggingface.co/{mid}/raw/{sha}/config.json", f)

def params(c):
    h, L, V, I = c["hidden_size"], c["num_hidden_layers"], c["vocab_size"], c["intermediate_size"]
    nh, kvh = c["num_attention_heads"], c["num_key_value_heads"]
    d = h // nh
    qwen = c.get("model_type") == "qwen2"          # Qwen2 has biases on q, k, v
    attn = h * h + 2 * h * kvh * d + h * h + (h + 2 * kvh * d if qwen else 0)
    mlp = 3 * h * I
    norms = 2 * h
    emb = V * h * (1 if c.get("tie_word_embeddings") else 2)
    return L * (attn + mlp + norms) + emb + h

def kv_bytes_per_token(c, bytes_per_val):
    d = c["hidden_size"] // c["num_attention_heads"]
    return 2 * c["num_hidden_layers"] * c["num_key_value_heads"] * d * bytes_per_val

GiB = 1024 ** 3
rows = []
for f in sorted(glob.glob(os.path.join(here, "*.config.json"))):
    c = json.load(open(f))
    name = os.path.basename(f).rsplit("-", 1)[0].split("_", 1)[1]
    p = params(c)
    print(f"{name}: {p/1e9:.2f}B params, layers={c['num_hidden_layers']}, "
          f"heads={c['num_attention_heads']}, kv_heads={c['num_key_value_heads']}")
    w4 = p * 0.5 / GiB
    kv16 = kv_bytes_per_token(c, 2)
    print(f"  weights at 4-bit: {w4:.2f} GiB | KV per token at fp16: {kv16/1024:.0f} KiB")
    for ctx in (4096, 8192, 32768):
        if ctx > c["max_position_embeddings"]:
            continue
        kv = kv16 * ctx / GiB
        print(f"  context {ctx}: KV fp16 {kv:.2f} GiB, KV 8-bit {kv/2:.2f} GiB, KV/weights(4-bit) = {kv/w4:.1f}x")
