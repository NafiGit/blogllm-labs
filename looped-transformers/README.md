# Looped transformer vs normal stack

One transformer block run 12 times (shared weights, prompt re-added every loop) against 12 different blocks run once, on in-context linear regression. CPU only.

```bash
pip install -r requirements.txt
python looped.py --quick   # smoke test
python looped.py           # full run: run_log.txt, results.json
python figure.py           # loops.png
```

`run_log.txt` is the output of our full run. Train times depend on your machine.

Based on Yang, Lee, Nowak, Papailiopoulos, "Looped Transformers are Better at Learning Learning Algorithms" (ICLR 2024), code at https://github.com/Leiay/looped_transformer.
