#!/usr/bin/env python3
"""Drehbuch-Prüfung: ohne Freigabe startet keine Stimme und kein Rendern.
Aufruf im Videoordner:  python3 ../studio/drehbuch.py [pruefe|laenge|start]"""
import json,re,sys,os,hashlib,importlib.util
S=os.path.dirname(os.path.abspath(__file__));KRIT=['Hook','Originalität','Inhalt','Emotion','Charaktere','Spannung','Bindung','Unvorhersehbarkeit','Glaubwürdigkeit','Twist','Ende','Serie']
MODI=['True Story','Reality-Fiction Hybrid','Original Fiction']
ENDEN=['Mindblowing Plot Twist','Emotionales Ende','Verstörende Enthüllung','Unerwartete Auflösung','Offenes Geheimnis','Perspektivwechsel','Cliffhanger für Part 2','Loop zum Anfang']
FLOSKEL=['doch dann geschah','niemand ahnte','was dann passierte','du wirst nicht glauben','eines tages','in einer welt','nichts war mehr wie','plötzlich änderte sich alles','herzlich willkommen','hallo leute','in diesem video','stell dir vor','bleib dran','wusstest du']
n=lambda q:re.sub(r'\W+',' ',q.lower()).strip()
def lade():
    s=importlib.util.spec_from_file_location('text','text.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m.L
hs=lambda:hashlib.sha256(open('text.py','rb').read()).hexdigest()
def schaetz(L): return sum(len(a.replace(' ',''))*.0643+b for a,b,_ in L)
def pruefe():
    L=lade();J=json.load(open('story.json'));F=[];W=[];T=n(' '.join(a for a,_,_ in L));d=schaetz(L)
    if not 63<=d<=72: F.append(f'Länge geschätzt {d:.0f} s, Ziel 65 bis 70')
    if J.get('modus') not in MODI: F.append('Modus fehlt: '+' / '.join(MODI))
    if J.get('modus')!='True Story' and not J.get('kennzeichnung'): F.append('Kennzeichnung als erfunden oder inspiriert fehlt')
    if J.get('modus')!='Original Fiction' and not J.get('quellen'): F.append('Quellen für den echten Teil fehlen')
    H=J.get('hooks',[])
    if len(set(map(n,H)))<5: F.append(f'nur {len(H)} Hooks, mindestens 5 verschiedene')
    elif not n(L[0][0]).startswith(n(H[J.get('hook_wahl',0)])): F.append('gewählter Hook steht nicht am Anfang des Textes')
    if not J.get('hook_grund'): F.append('Begründung für den gewählten Hook fehlt')
    if len(re.split(r'(?<=[.?!])\s',L[0][0])[0].split())>14: W.append('erster Satz über 14 Wörter')
    for f in FLOSKEL:
        if f in T: F.append(f'Floskel: "{f}"')
    if J.get('endtyp') not in ENDEN: F.append('Endtyp fehlt: '+' / '.join(ENDEN))
    A=json.load(open(S+'/archiv.json'))
    A=[a for a in A if a['titel']!=J.get('titel')]
    if A and A[-1]['endtyp']==J.get('endtyp'): F.append('gleicher Endtyp wie beim letzten Video')
    if J.get('muster') in [a['muster'] for a in A[-3:]]: F.append(f'Muster "{J.get("muster")}" war in den letzten 3 Videos schon dran')
    if not J.get('muster'): F.append('Muster (Kern der Wendung in wenigen Worten) fehlt')
    if len(J.get('hinweise',[]))<2: F.append('mindestens 2 versteckte Hinweise fürs zweite Ansehen nötig')
    if len(J.get('kritik',[]))<3: F.append('Kritiker-Runde fehlt (mindestens 3 konkrete Einwände mit Lösung)')
    if len(J.get('regie',[]))<3: F.append('Regie-Runde fehlt (mindestens 3 Punkte zu Bild, Betonung, Stille)')
    if J.get('runden',0)>2: W.append('mehr als 2 Überarbeitungsrunden, jetzt entscheiden')
    P=J.get('punkte',{});schwach=[]
    for k in KRIT:
        if k not in P: F.append(f'Bewertung fehlt: {k}');continue
        z,b,g=P[k]
        if n(b) not in T: F.append(f'{k}: Beleg steht nicht im Text: "{b}"')
        if z<90: schwach.append(f'{k} {z}: {g}')
    if schwach and J.get('runden',0)<2: F+=['unter 90 → '+x for x in schwach]
    elif schwach: W+=['ehrlich unter 90 geblieben → '+x for x in schwach]
    if J.get('endtyp')=='Cliffhanger für Part 2' or J.get('serie'):
        s=J.get('serie') or {}
        for k in('teile','figuren','orte','ablauf','geheimnisse','offene_fragen','naechster_teil','ende','stimme','stil'):
            if not s.get(k): F.append(f'Serienplan unvollständig: {k}')
    print(f'Länge geschätzt {d:.1f} s');[print('HINWEIS',w) for w in W];[print('FEHLER',f) for f in F]
    if F: os.path.exists('freigabe.json') and os.remove('freigabe.json');sys.exit(1)
    json.dump(dict(text=hs(),titel=J['titel']),open('freigabe.json','w'));print('DREHBUCH FREIGEGEBEN')
def frei():
    if not os.path.exists('freigabe.json') or json.load(open('freigabe.json'))['text']!=hs(): print('GESPERRT: Drehbuch nicht geprüft oder danach geändert');sys.exit(1)
def laenge():
    frei();d=json.load(open('zeit.json'))['sc'][-1]['bis'];ok=64.5<=d<=70.6;print(f'Länge {d:.1f} s',"ok" if ok else 'außerhalb 65 bis 70');sys.exit(0 if ok else 1)
if __name__=='__main__': {'pruefe':pruefe,'laenge':laenge,'start':frei}[sys.argv[1] if len(sys.argv)>1 else 'pruefe']()
