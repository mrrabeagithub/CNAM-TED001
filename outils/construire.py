"""Construire les quiz et les fiches avec la bibliothèque standard Python."""
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"


def groups(filename):
    topic = None
    chunk = []
    for line in (SRC / filename).read_text(encoding="utf-8").splitlines() + [""]:
        if line.startswith("[") or not line:
            if chunk:
                yield topic, chunk
            chunk = []
            if line:
                topic = line[1:-1]
        else:
            chunk.append(line.split("|"))


def cardset():
    info = json.loads((SRC / "fiches.json").read_text(encoding="utf-8"))
    by_key = {s["key"]: s for s in info}
    for s in info:
        s["items"] = []
    rng = random.Random(2026)
    def add(key, stem, options, answer, reason, reasons=None):
        item = dict(text=stem, options=options, a=answer, why=reason, note=False)
        if reasons:
            item["reasons"] = reasons
        by_key[key]["items"].append(item)

    for key, batch in groups("affirmations.txt"):
        for val, stmt, explanation in batch:
            assert val in ("V", "F")
            add(key, stmt, ["Vrai", "Faux"], 0 if val == "V" else 1, explanation)
    for key, batch in groups("notions.txt"):
        assert len(batch) >= 4
        for label, example in batch:
            choices = rng.sample([x for x in batch if x[0] != label], 3)
            answer = rng.randrange(4)
            choices.insert(answer, [label, example])
            add(key, example + " Quelle notion correspond le mieux à ce cas ?",
                [opt for opt, _ in choices], answer, label + " — " + example,
                [definition for _, definition in choices])
    for key, batch in groups("calculs.txt"):
        for stem, right, second, third, fourth, reason in batch:
            opts = [second, third, fourth]
            answer = rng.randrange(4)
            opts.insert(answer, right)
            add(key, stem, opts, answer, reason)
    seq = 0
    positions = {}
    for s in info:
        tag = s["tag"]
        assert len(s["cards"]) == 4
        expected = {"VF": 14, "CAL": 13}.get(tag, 16 if s["key"] in ("A3", "B3") else 15)
        assert len(s["items"]) == expected, (s["key"], len(s["items"]))
        for item in s["items"]:
            seq += 1
            positions[tag] = positions.get(tag, 0) + 1
            item.update(id=seq, position=positions[tag])
            assert len(set(item["options"])) == len(item["options"])
            assert item["options"][item["a"]] and item["why"]
    assert len(info) == 24 and seq == 354
    assert positions == {"VF":56, "A":91, "B":91, "C":90, "CAL":26}
    return info


def write_app(sets, path, personal=False):
    data = json.dumps(sets, ensure_ascii=False, separators=(",", ":")).replace("<",r"\u003c")
    page = (SRC / "application.html").read_text(encoding="utf-8")
    page = page.replace("@@PERSONAL@@", json.dumps(personal)).replace("@@BANK@@", data)
    path.write_text(page, encoding="utf-8")


def write_lessons(info):
    out = ROOT / "series"
    out.mkdir(exist_ok=True)
    for n, s in enumerate(info):
        lines = [f"# {s['key']} · {s['name']}", "", "[Sommaire](../README.md) · [Cartes de rappel](../FICHES.md#"+s["key"].lower()+")", ""]
        for q in s["items"]:
            lines.extend([f"### {q['position']}. {q['text']}", ""])
            for i, opt in enumerate(q["options"]):
                lines.extend(["- **"+"ABCD"[i]+"** · "+opt])
            lines.extend(["","<details>","<summary>Voir la correction</summary>","",
                          "**Réponse "+ "ABCD"[q["a"]]+" · "+q["options"][q["a"]]+"**",""])
            if "reasons" in q:
                for opt, explanation in zip(q["options"],q["reasons"]):
                    lines.append("- **"+opt+"** — "+explanation)
            else:
                lines.append(q["why"])
            lines.extend(["","</details>",""])
        if n+1 < len(info):
            lines.append("[Série suivante · "+info[n+1]["name"]+"]("+info[n+1]["key"]+".md)")
        else:
            lines.append("[Fin du parcours · Retour au sommaire](../README.md)")
        (out / (s["key"]+".md")).write_text("\n".join(lines)+"\n",encoding="utf-8")


if __name__ == "__main__":
    cards = cardset()
    write_lessons(cards)
    write_app(cards, ROOT / "entrainement.html")
    print("24 séries, 354 exercices, 96 rappels")

    from portail import build
    build(cards)
