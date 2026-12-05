# blogllm-labs

Runnable code behind articles on [blogllm.com](https://blogllm.com). One folder per post.
Every number in a post comes from running its folder; each folder keeps the output in `run_log.txt`.

Plain Python 3.10+, standard library plus numpy where noted. No API keys.

| Folder | Article | Run |
|---|---|---|
| [check-then-call](check-then-call) | [Check-Then-Call: The Race Condition Hiding in Agent Tools](https://blogllm.com/p/the-check-then-call-trap-in-ai-development) | `python race.py` |
| [eval-harness-scoring](eval-harness-scoring) | [acc vs acc_norm: Why One Model Gets Two Eval Scores](https://blogllm.com/p/misinterpreting-eval-harnesses-what-does-it-really-mean) | `python score.py` |
| [garak-encoding-probe](garak-encoding-probe) | [Red-Teaming an LLM Without an AI Judge: garak's Encoding Probe](https://blogllm.com/p/24-probe-ai-red-team-tool-achieves-24-better-results) | `python probe.py` |
