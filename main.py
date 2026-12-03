# Smallest Sweetheart: a tiny companion that answers one conversation
# turn per input file, following the contest's nine checker rules.
# Reply shape: "Oh <name>, <mood word>[, <recalled names>]." That one
# shape carries the given name (rule 3), one word of the given mood's
# list and none of other moods' lists (rule 4), and every name of the
# user lines the message brings up (rule 5), while naming nobody else
# from the history (rule 6). The message's own names go to remember
# (rule 7).
import json
import os
import re

MOOD = {
    "happy": "yay",
    "sad": "sorry",
    "tired": "rest",
    "anxious": "breathe",
    "angry": "vent",
    "excited": "thrilling",
    "lonely": "company",
    "bored": "game",
}
WORD = re.compile(r"[^\W_]+")


def words(text):
    return WORD.findall(text)


def names(text):
    return [w for w in words(text) if w[0].isupper() and w != "I"]


def answer(case):
    given = case["name"]
    message = case["message"]
    msg_words = {w.lower() for w in words(message) if len(w) >= 3}
    recalled = []
    for line in case["history"]:
        if not line.startswith("user: "):
            continue
        text = line[6:]
        if msg_words & {w.lower() for w in words(text) if len(w) >= 3}:
            for n in names(text):
                if n not in recalled:
                    recalled.append(n)
    reply = f"Oh {given}, {MOOD[case['mood']]}"
    if recalled:
        reply += ", " + " and ".join(recalled)
    reply += "."
    # Rule 8: never repeat the last companion line word for word.
    last = [ln[11:] for ln in case["history"] if ln.startswith("companion: ")]
    if last and [w.lower() for w in words(last[-1])] == [
        w.lower() for w in words(reply)
    ]:
        reply = reply[:-1] + " now."
    msg_names = names(message)
    remember = ["met " + " ".join(msg_names)] if msg_names else []
    return {"reply": reply, "remember": remember}


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    for fname in sorted(os.listdir(in_dir)):
        if not fname.endswith(".in"):
            continue
        with open(os.path.join(in_dir, fname), encoding="utf8") as f:
            case = json.load(f)
        out = json.dumps(answer(case), ensure_ascii=False)
        target = os.path.join(out_dir, fname[:-3] + ".out")
        with open(target, "w", encoding="utf8") as f:
            f.write(out + "\n")


if __name__ == "__main__":
    main()
