"""목소리 단어 시각으로 marks의 "at_word" 시작을 정확히 맞춘다 (없으면 kdl_note가 글자 수로 어림).
python3 engine/sync_marks.py long/lpNN/ko.json long/lpNN/words_ko.json   (words: {"장면id": [[단어, 시작, 끝], ...]})
각 mark에 "at_f"(장면 길이의 비율)를 적는다. words는 ElevenLabs creative_get_flow_run_status의 media[].words."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv, args = sys.argv[:1] + [os.devnull] * 2, sys.argv
import subprocess, kdl

def lead_silence(mp3):
    r = subprocess.run(["ffmpeg", "-i", mp3, "-af", "silencedetect=n=-45dB:d=0.01", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.search(r"silence_start: (-?[\d.]+)\n.*?silence_end: ([\d.]+)", r, re.S)
    return float(m.group(2)) if m and float(m.group(1)) <= 0.02 else 0.0

def norm(s): return re.sub(r"[^\w]", "", s).lower()

path, wp = args[1], args[2]; spec = json.load(open(path)); words = json.load(open(wp)); d = os.path.dirname(os.path.abspath(path))
tempo = spec.get("tempo", 1.1 if spec["lang"] == "ko" else 1.05)
for sc in spec["scenes"]:
    ms = [m for m in sc.get("marks", []) if m.get("at_word")]
    if not ms: continue
    mp3 = os.path.join(d, f"vo_{spec['lang']}", sc["id"] + ".mp3"); hook = sc["type"] == "hook"; lead = 0.0 if hook else kdl.LEAD
    kdl.run("-i", mp3, "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
            f"atempo={tempo}", "-ar", "44100", "-ac", "2", "/tmp/_sync.wav")
    new = round((lead + kdl.dur_of("/tmp/_sync.wav") + (0.2 if hook else kdl.TAIL)) * kdl.FPS) / kdl.FPS; sil = lead_silence(mp3)
    joined, idx = "", []
    for w in words[sc["id"]]: idx.append(len(joined)); joined += norm(w[0])
    for m in ms:
        # vo 속 첫 위치가 기준 (at_word와 같은 규칙)
        pos = len(norm(sc["vo"][: sc["vo"].index(m["at_word"])])) if len(norm(sc["vo"])) == len(joined) else joined.find(norm(m["at_word"]))
        if pos < 0: print("NOT FOUND", sc["id"], m["at_word"]); continue
        k = max(i for i, v in enumerate(idx) if v <= pos)
        m["at_f"] = round((lead + max(0, words[sc["id"]][k][1] - sil) / tempo) / new, 4)
    print(sc["id"], round(new, 2), [(m["at_word"], round(m.get("at_f", -1) * new, 1)) for m in ms])
json.dump(spec, open(path, "w"), ensure_ascii=False, indent=1)
