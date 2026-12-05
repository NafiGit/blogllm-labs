"""Rule-based NPC reactions, the kind of 'game AI' that needs no language model.
Each pedestrian has traits (temperament, aggression) and memory of what it has seen.
A rule table picks a reaction; no text is generated, an authored animation is chosen."""
import random, time

random.seed(6)
REACTIONS = ["ignore", "stare", "film_on_phone", "flee", "call_police", "confront"]

def pick(npc, event):
    seen = npc["seen"]
    if event == "weapon_drawn":
        if npc["aggression"] > 0.8: return "confront"
        if "crime" in seen or npc["temperament"] < 0.3: return "call_police"
        return "flee"
    if event == "car_crash":
        return "film_on_phone" if npc["temperament"] > 0.5 else "stare"
    if event == "player_passes":
        return "stare" if "crime" in seen else "ignore"
    return "ignore"

def make(n):
    return [{"temperament": random.random(), "aggression": random.random(),
             "seen": {"crime"} if random.random() < 0.1 else set()} for _ in range(n)]

crowd = make(8)
for event in ("player_passes", "weapon_drawn"):
    print(event, [pick(p, event) for p in crowd])

frame_ms = 1000 / 30
print(f"frame budget at 30 fps: {frame_ms:.1f} ms")
for n in (1_000, 33_000):
    crowd = make(n)
    t = time.perf_counter()
    for p in crowd: pick(p, "weapon_drawn")
    ms = (time.perf_counter() - t) * 1000
    print(f"{n} NPCs decided in plain Python: {ms:.1f} ms")
