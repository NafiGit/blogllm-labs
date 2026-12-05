# blogllm-labs

Runnable code behind articles on [blogllm.com](https://blogllm.com). One folder per post.
Every number in a post comes from running its folder; each folder keeps the output in `run_log.txt`.

Plain Python 3.10+, standard library plus numpy where noted. No API keys.

| Folder | Article | Run |
|---|---|---|
| [check-then-call](check-then-call) | [Check-Then-Call: The Race Condition Hiding in Agent Tools](https://blogllm.com/p/the-check-then-call-trap-in-ai-development) | `python race.py` |
| [eval-harness-scoring](eval-harness-scoring) | [acc vs acc_norm: Why One Model Gets Two Eval Scores](https://blogllm.com/p/misinterpreting-eval-harnesses-what-does-it-really-mean) | `python score.py` |
| [garak-encoding-probe](garak-encoding-probe) | [Red-Teaming an LLM Without an AI Judge: garak's Encoding Probe](https://blogllm.com/p/24-probe-ai-red-team-tool-achieves-24-better-results) | `python probe.py` |
| [riemann-lean-check](riemann-lean-check) | [Claude's Riemann Proof: What Lean Checked, and What It Didn't](https://blogllm.com/p/claude-riemann-hypothesis-proof-17-million-lines) | `python zeros.py` (needs mpmath) |
| [gta6-game-ai](gta6-game-ai) | [GTA 6 Has No Generative AI. It Is Still Full of Game AI](https://blogllm.com/p/gta-6-zero-llms) | `python npc.py` |
| [hfe-family-reliability](hfe-family-reliability) | [Right Once vs Right Every Time: Google's Humanity's First Exam](https://blogllm.com/p/google-humanitys-first-exam-easy-questions-reliability-gap) | `python reliability.py` |
| [fable-5-2-effort](fable-5-2-effort) | [Fable 5.2: What 1,000 Agents Built, and Which Effort Level to Pay For](https://blogllm.com/p/fable-5-2-1000-agents-built-an-operating-system-in-8-days) | `python effort.py` |
| [on-device-kv-cache](on-device-kv-cache) | [When the KV Cache Outgrows the Model on Your Device](https://blogllm.com/p/on-device-llm-memory-is-a-kv-cache-problem-not-a-weights-problem) | `python kv_vs_weights.py` (downloads 4 config.json files) |
| [tts-context-heteronyms](tts-context-heteronyms) | [Why Text-to-Speech Needs the Whole Sentence](https://blogllm.com/p/context-is-key-in-ai-speech-generation) | `python heteronyms.py` (downloads CMUdict) |
| [college-board-reset-limits](college-board-reset-limits) | [The College Board Breach and the Password Reset Problem](https://blogllm.com/p/ai-agent-college-board-breach-artex) | `python reset_limits.py` |
| [denial-of-wallet](denial-of-wallet) | [Denial of Wallet: Why Request Limits Don't Protect Your LLM Bill](https://blogllm.com/p/unprotected-ai-endpoints-can-drain-your-startups-api-budget-overnight) | `python wallet.py` |
| [speclook-certified-exit](speclook-certified-exit) | [SpecLook: Make Visual Agents Fast by Guessing Where to Look](https://blogllm.com/p/speculating-where-to-look-for-fast-and-reliable-agentic-mllms) | `python speclook.py` |
| [looped-transformers](looped-transformers) | [Looped Transformers: More Depth Without More Parameters](https://blogllm.com/p/looped-transformers-more-depth-without-more-parameters) | `python looped.py` (needs torch, about 20 min on CPU) |
