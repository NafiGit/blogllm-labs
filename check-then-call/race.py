"""Check-then-call (TOCTOU) in an agent tool, and two fixes.

A wallet starts with 100 credits. Ten agent workers each try to spend 30 credits
at the same time through a tool that first CHECKS the balance, then CALLS the debit.
Run: python race.py
"""
import sqlite3, threading, time, os, tempfile

START, SPEND, WORKERS, TRIALS = 100, 30, 10, 200

def naive_tool(state, lock=None):
    # check
    if state["balance"] >= SPEND:
        time.sleep(0.0005)          # the gap: a network call, a model turn, a log write
        # call
        state["balance"] -= SPEND
        return True
    return False

def locked_tool(state, lock):
    with lock:                      # check and call happen as one step
        if state["balance"] >= SPEND:
            time.sleep(0.0005)
            state["balance"] -= SPEND
            return True
    return False

def run(tool):
    overspent = 0; worst = START
    for _ in range(TRIALS):
        state = {"balance": START}; lock = threading.Lock()
        ts = [threading.Thread(target=tool, args=(state, lock)) for _ in range(WORKERS)]
        [t.start() for t in ts]; [t.join() for t in ts]
        if state["balance"] < 0: overspent += 1
        worst = min(worst, state["balance"])
    return overspent, worst

def sqlite_atomic():
    """The database does check and call in one statement: UPDATE ... WHERE balance >= ?"""
    path = os.path.join(tempfile.mkdtemp(), "w.db")
    overspent = 0; worst = START
    for _ in range(TRIALS // 10):
        con = sqlite3.connect(path); con.execute("DROP TABLE IF EXISTS w"); con.execute("CREATE TABLE w(balance INT)")
        con.execute("INSERT INTO w VALUES (?)", (START,)); con.commit(); con.close()
        def spend():
            c = sqlite3.connect(path, timeout=10)
            c.execute("UPDATE w SET balance = balance - ? WHERE balance >= ?", (SPEND, SPEND)); c.commit(); c.close()
        ts = [threading.Thread(target=spend) for _ in range(WORKERS)]
        [t.start() for t in ts]; [t.join() for t in ts]
        c = sqlite3.connect(path); b = c.execute("SELECT balance FROM w").fetchone()[0]; c.close()
        if b < 0: overspent += 1
        worst = min(worst, b)
    return overspent, worst, TRIALS // 10

if __name__ == "__main__":
    o, w = run(naive_tool)
    print(f"naive check-then-call: overspent in {o}/{TRIALS} trials, lowest balance {w}")
    o, w = run(locked_tool)
    print(f"lock around check+call: overspent in {o}/{TRIALS} trials, lowest balance {w}")
    o, w, n = sqlite_atomic()
    print(f"atomic UPDATE ... WHERE: overspent in {o}/{n} trials, lowest balance {w}")
