# Simulates a password-reset endpoint hit by an automated client.
# Compares no limit vs a per-email + per-IP sliding window.
from collections import defaultdict, deque

class Window:
    def __init__(self, limit, seconds):
        self.limit, self.seconds = limit, seconds
        self.hits = defaultdict(deque)
    def allow(self, key, now):
        q = self.hits[key]
        while q and now - q[0] >= self.seconds:
            q.popleft()
        if len(q) >= self.limit:
            return False
        q.append(now)
        return True

def run(limited, n_ips=5):
    per_email = Window(3, 3600)   # 3 resets per email per hour
    per_ip = Window(20, 3600)     # 20 resets per IP per hour
    sent = 0
    # bot: n_ips IPs, 200 target emails, one request every 2 seconds for an hour
    for i in range(1800):
        now = i * 2
        ip = f"10.0.{i % n_ips // 256}.{i % n_ips % 256}"
        email = f"user{i % 200}@example.com"
        if not limited or (per_email.allow(email, now) and per_ip.allow(ip, now)):
            sent += 1
    return sent

print("requests in one hour:", 1800)
print("reset emails sent, no limit:", run(False))
print("reset emails sent, 3/email + 20/IP per hour:", run(True))
print("same limits, bot spread over 100 IPs:", run(True, 100))
