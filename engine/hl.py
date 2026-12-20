"""Compute bar highlight timings from ElevenLabs word timestamps.
python3 engine/hl.py long/lpNN/ko.json long/lpNN/words_ko.json
Scenes with "hl_words": [[bar_index, "spoken phrase"], ...] get "hl": [{"i","f0","f1"}] as fractions of scene time,
matching kdl.render timing (silence trim, tempo, LEAD/TAIL)."""
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__)); import kdl

def lead_silence(mp3):
    r = subprocess.run(["ffmpeg", "-i", mp3, "-af", "silencedetect=n=-45dB:d=0.01", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.search(r"silence_start: (-?[\d.]+)\n.*?silence_end: ([\d.]+)", r, re.S)
    return float(m.group(2)) if m and float(m.group(1)) <= 0.02 else 0.0

def trimmed_dur(mp3, tempo):
    out = "/tmp/_hl.wav"
    kdl.run("-i", mp3, "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
            f"atempo={tempo}", "-ar", "44100", "-ac", "2", out)
    return kdl.dur_of(out)

def norm(s): return re.sub(r"[^\w]", "", s).lower()

spec_p, words_p = sys.argv[1], sys.argv[2]
spec = json.load(open(spec_p)); words = json.load(open(words_p)); d = os.path.dirname(os.path.abspath(spec_p))
tempo = spec.get("tempo", 1.1 if spec["lang"] == "ko" else 1.05)
for sc in spec["scenes"]:
    if not sc.get("hl_words"): continue
    ws = words[sc["id"]]; mp3 = os.path.join(d, f"vo_{spec['lang']}", sc["id"] + ".mp3")
    lead = lead_silence(mp3); new = round((kdl.LEAD + trimmed_dur(mp3, tempo) + kdl.TAIL) * kdl.FPS) / kdl.FPS
    joined = ""; idx = []
    for k, (txt, a, b) in enumerate(ws):
        idx.append(len(joined)); joined += norm(txt)
    pos = 0; sc["hl"] = []
    for bar, phrase in sc["hl_words"]:
        j = joined.find(norm(phrase), pos)
        if j < 0: j = joined.find(norm(phrase))  # same phrase reused for another bar
        if j < 0: print("NOT FOUND", sc["id"], phrase); continue
        k = max(i for i, v in enumerate(idx) if v <= j); pos = j + 1
        a = (ws[k][1] - lead) / tempo + kdl.LEAD
        sc["hl"].append({"i": bar, "f0": round(a / new, 4), "f1": round((a + 1.6) / new, 4)})
    print(sc["id"], round(new, 2), sc["hl"])
json.dump(spec, open(spec_p, "w"), ensure_ascii=False, indent=1)
