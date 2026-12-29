"""Générer le portail à partir des séries, des cartes et du formulaire."""
from html import escape as esc
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = 'entrainement.html'
MENU = [
 ('01-Cours', '📘 Cours', 'Revoir les notions clés par thème, de l’écologie au climat.'),
 ('02-Exercices','📝 Exercices','Choisir parmi 24 séries de vrai ou faux, de QCM et de calculs.'),
 ('03-Corriges','✅ Corrigés','Consulter les réponses expliquées de chaque série.'),
 ('04-Fiches','📑 Fiches de révision','Revoir les 96 questions de rappel avec leurs réponses.'),
 ('05-Examens','🎓 Examens','Composer un examen blanc et régler le chronomètre.'),
 (APP,'📱 Entraînement interactif','Reprendre sa progression et retravailler ses erreurs.'),
 ('07-Cartes','🧠 Flashcards','Répondre de mémoire puis retourner chaque carte.'),
 ('08-Formulaire','🧮 Formulaire','Retrouver les relations, les unités et les exemples de calcul.')
]

def page(folder, title, subtitle, body):
    root = '../' if folder else './'
    nav = f'<a href="{root}">← Accueil TED001</a>' if folder else '<div class="eyebrow">CNAM · TED001</div>'
    dest = ROOT / folder
    dest.mkdir(exist_ok=True)
    (dest/'index.html').write_text(f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · TED001</title><link rel="stylesheet" href="{root}style.css"></head>
<body><main class="wrap"><header>{nav}<h1>{title}</h1><p>{subtitle}</p></header>
{body}
<footer><a href="{root}{APP}" download="TED001.html">Télécharger pour réviser hors connexion</a>
<br>Support de révision indépendant · CNAM TED001</footer></main></body></html>
""",encoding='utf-8')

def build(sets):
    links = ''.join(f'<a class="card" href="./{p}{"" if p==APP else "/"}"><h2>{t}</h2><p>{d}</p></a>\n' for p,t,d in MENU)
    page('', 'Transition écologique', '354 exercices corrigés · 24 séries · 96 cartes de rappel',
         '<nav class="grid" aria-label="Ressources TED001">'+links+'</nav>')
    for i,(folder,title,desc) in enumerate(MENU):
        if folder==APP:
            continue
        rows=[]
        for s in sets:
            key=s['key']
            name=key+' · '+esc(s['name'])
            def link(mode,label):
                return f'<a href="../{APP}?mode={mode}&amp;serie={key}">{label}</a>'
            if i in (1,2,6):
                mode={1:'exercices',2:'corriges',6:'cartes'}[i]
                count='4 cartes' if i==6 else str(len(s['items']))+' questions'
                rows.append(f'<a class="card" href="../{APP}?mode={mode}&amp;serie={key}"><div class="eyebrow">{key} · {count}</div><h2>{esc(s["name"])}</h2></a>')
            if i in (0,3):
                body=''.join(f'<h3>{esc(a if i==0 else q)}</h3><p>{esc(b if i==0 else a+" — "+b)}</p>' for q,a,b in s['cards'])
                if i==0:
                    rows.append(f'<details><summary>{name}</summary>{body}'+link('exercices','S’exercer')+link('cartes','Tester sa mémoire')+'</details>')
                else:
                    rows.append(f'<article><h2>{name}</h2>{body}'+link('cartes','Réviser avec les cartes')+'</article>')
        if i==0:
            desc='Synthèse des notions tirées des 24 séries. Ouvrez un thème pour le réviser.'
        if i==4:
            rows=['<article><h2>Examen blanc personnalisable</h2><p>Choisissez le programme, le nombre de questions et la durée. La correction apparaît en fin d’épreuve. Pour travailler sans limite de temps, indiquez 0 minute.</p><a href="../entrainement.html?mode=examen">Configurer mon examen →</a></article>']
        if i==7:
            for line in (ROOT/'FORMULES.md').read_text(encoding='utf-8').splitlines():
                if line.startswith('## '):
                    rows.append('<h2>'+esc(line[3:])+'</h2>')
                elif line.startswith('| ') and not line.startswith('| À calculer'):
                    a,b,c=map(str.strip,line.strip('|').split('|'))
                    rows.append(f'<article><b>{esc(a)}</b><p>{esc(b)}</p>{esc(c)}</article>')
                elif line and line[0] not in '#[|':
                    rows.append('<p>'+esc(line)+'</p>')
            rows.append('<a href="../02-Exercices/">S’entraîner avec les séries CAL1 et CAL2</a>')
        body='\n'.join(rows)
        if i in (1,2,6):
            body='<nav class="grid">'+body+'</nav>'
        page(folder,title,desc,body)
