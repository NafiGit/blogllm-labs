"""Why a speech model needs context: words CMUdict spells one way but says two ways.
Data: cmusphinx/cmudict, cmudict.dict at commit 74790861f652b15e4ac49015a90074ad62a27690.
Run: python3 heteronyms.py path/to/cmudict.dict"""
import re, sys, urllib.request
from collections import defaultdict

URL = "https://raw.githubusercontent.com/cmusphinx/cmudict/74790861f652b15e4ac49015a90074ad62a27690/cmudict.dict"
path = sys.argv[1] if len(sys.argv) > 1 else None
text = open(path).read() if path else urllib.request.urlopen(URL).read().decode()

prons = defaultdict(list)
for line in text.splitlines():
    line = line.split("#")[0].strip()
    if not line:
        continue
    word, *phones = line.split()
    prons[re.sub(r"\(\d+\)$", "", word)].append(phones)

multi = {w: p for w, p in prons.items() if len(p) > 1}
def stress_pos(ph):
    marks = [p[-1] for p in ph if p[-1].isdigit()]
    return marks.index("1") if "1" in marks else -1
stress_shift = [w for w, p in multi.items()
                if all(stress_pos(x) >= 0 for x in p) and len({stress_pos(x) for x in p}) > 1]
print(f"words: {len(prons)}")
print(f"words with 2+ pronunciations: {len(multi)} ({len(multi)/len(prons):.1%})")
print(f"of those, stress moves between entries: {len(stress_shift)}")

# A lookup with no context always says entry 1.
# A toy context rule: after 'to', 'will', 'can', 'I', 'we', 'they', treat the word as a verb,
# and for stress-shift words pick the entry with stress on the second syllable.
VERB_CUES = {"to", "will", "can", "i", "we", "they", "please"}
def say(sentence, use_context):
    out, toks = [], sentence.lower().split()
    for i, w in enumerate(toks):
        p = prons.get(w)
        if not p:
            continue
        choice = p[0]
        if use_context and w in stress_shift:
            verb = i > 0 and toks[i - 1] in VERB_CUES
            want = 1 if verb else 0
            for cand in p:
                if stress_pos(cand) == want:
                    choice = cand
                    break
        if w in stress_shift:
            out.append(f"{w}=/{' '.join(choice)}/")
    return out

for s in ["they record a record", "I object to the object", "we present the present"]:
    print(s)
    print("  no context:", say(s, False))
    print("  context   :", say(s, True))
for w in ["read", "lead", "live", "wind", "tear", "bass"]:
    print(w, [" ".join(x) for x in prons[w]])

# How a real G2P library uses context: g2p_en (Kyubyong/g2p @ c6439c2) tags parts of speech,
# then picks PRONUNCIATION1 if the tag starts with POS, else PRONUNCIATION2.
import os
HURL = "https://raw.githubusercontent.com/Kyubyong/g2p/c6439c274c42b9724a7fee1dc07ca6a4c68a0538/g2p_en/homographs.en"
hpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sources", "g2p-homographs-c6439c2.en")
htext = open(hpath).read() if os.path.exists(hpath) else urllib.request.urlopen(HURL).read().decode()
rows = [l.strip().split("|") for l in htext.splitlines() if l.strip() and not l.startswith("#")]
print(f"g2p_en homograph entries: {len(rows)}")
by_pos = defaultdict(int)
for r in rows:
    by_pos[r[3]] += 1
print("entries by POS cue:", dict(sorted(by_pos.items(), key=lambda kv: -kv[1])))
# For two-syllable noun/verb pairs the verb usually has stress on the 2nd syllable.
# Flag V entries where the verb pronunciation has EARLIER stress than the other one.
odd = [r[0] for r in rows if r[3] == "V" and 0 <= stress_pos(r[1].split()) < stress_pos(r[2].split())]
print(f"V entries where the verb form has earlier stress: {len(odd)}", odd)
