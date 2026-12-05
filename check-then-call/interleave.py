# Two agents, one wallet. Both check before either one calls.
balance = 100
def check(amount): return balance >= amount
def call(amount):
    global balance
    balance -= amount

a_ok = check(70)   # agent A: "can I spend 70?" -> yes
b_ok = check(70)   # agent B: "can I spend 70?" -> yes, A has not spent yet
if a_ok: call(70)
if b_ok: call(70)
print("balance:", balance)
