# The same bug through retries: the tool call times out, the agent retries it.
ledger = {}
balance = 100

def debit(amount, key=None):
    global balance
    if key is not None and key in ledger:   # seen this request before: return the old result
        return ledger[key]
    if balance < amount:
        result = "refused"
    else:
        balance -= amount
        result = "ok"
    if key is not None:
        ledger[key] = result
    return result

debit(30); debit(30)                         # first try "timed out", agent retries
print("without key:", balance)
balance = 100
debit(30, key="order-17"); debit(30, key="order-17")
print("with key:", balance)
