"""Vérifier les ressources publiées hors connexion avec Python 3."""
from construire import ROOT, cardset, write_app
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from html.parser import HTMLParser

data=cardset()
questions=[q for s in data for q in s["items"]]
assert len({q["text"] for q in questions})==354
assert set(q['id'] for q in questions)==set(range(1,355))
assert sum(len(q["options"])==4 for q in questions)==298
assert sum(len(q.get("reasons",[])) for q in questions)==1088
assert sum(len(s["cards"]) for s in data)==96
for s in data:
    file=ROOT/"series"/(s["key"]+".md")
    txt=file.read_text(encoding="utf-8")
    assert txt.count("<details>")==len(s["items"])
    for q in s["items"]:
        assert q['text'] in txt and q['options'][q['a']] in txt
        assert all(t in txt for t in q.get("reasons", [q["why"]]))
for md in [*ROOT.glob("*.md"),*ROOT.glob("series/*.md")]:
    for url in re.findall(r'\]\(([^)]+)\)',md.read_text(encoding="utf-8")):
        if not url.startswith(("https://","http://","#")):
            assert (md.parent/url.split("#")[0]).exists(), (md,url)
with TemporaryDirectory() as tmp:
    out=Path(tmp)/"test.html"
    write_app(data,out)
    assert out.read_bytes()==(ROOT/"entrainement.html").read_bytes()
    html=out.read_text(encoding="utf-8")
    assert "drive.google." not in html and "@@BANK@@" not in html
print("OK · 24 séries · 354 exercices · 96 cartes · liens et fichier autonome vérifiés")
