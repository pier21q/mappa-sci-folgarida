"""Legge da ski.it quali piste e impianti sono aperti e scrive stato.json.

Uso: python3 strumenti/stato.py uscita.json
Se la pagina non si legge come previsto non scrive nulla: la mappa tiene l'ultimo stato e ne mostra l'ora.
Modificare questo file fa partire subito un aggiornamento, se quello a orario non parte.
"""
import datetime, html.parser, json, re, sys, unicodedata, urllib.request, zoneinfo

PAGINE = {"p": "https://www.ski.it/it/live/piste", "i": "https://www.ski.it/it/live/impianti-aperti"}
ZONE = {"f": "dati.json", "c": "c/dati.json"}


class Tabelle(html.parser.HTMLParser):
    """Raccoglie le righe di tutte le tabelle: per ogni cella il testo e gli alt delle immagini."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.righe, self.riga, self.cella = [], None, None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.riga = []
        elif tag in ("td", "th") and self.riga is not None:
            self.cella = []
        elif tag == "img" and self.cella is not None:
            self.cella.append(dict(attrs).get("alt") or "")

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cella is not None:
            self.riga.append(" ".join(" ".join(self.cella).split()))
            self.cella = None
        elif tag == "tr" and self.riga is not None:
            self.righe.append(self.riga)
            self.riga = None

    def handle_data(self, d):
        if self.cella is not None:
            self.cella.append(d)


def norma(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return re.sub(r"[^a-z0-9]", "", s)


def stato(celle):
    t = " " + " ".join(celle).lower() + " "
    if re.search(r"\b(chius[oa]|closed)\b", t):
        return 0
    if re.search(r"\b(apert[oa]|open)\b", t):
        return 1
    return None


def finestre(nota):
    """'28/12 13.00-16.30 CHIUSA PER ALLENAMENTO' -> [['28/12', 780, 990]]"""
    if "chius" not in nota.lower():
        return []
    out, giorno = [], None
    for m in re.finditer(r"(\d{1,2})/(\d{1,2})|(\d{1,2})[.:](\d{2})\s*-\s*(\d{1,2})[.:](\d{2})", nota):
        if m[1]:
            giorno = f"{int(m[1]):02d}/{int(m[2]):02d}"
        elif giorno:
            out.append([giorno, int(m[3]) * 60 + int(m[4]), int(m[5]) * 60 + int(m[6])])
    return out


def voci(testo):
    """Righe con numero, nome, stato; la riga 'Nota' vale per la voce che la precede."""
    p = Tabelle()
    p.feed(testo)
    out = []
    for r in p.righe:
        if len(r) >= 5 and r[2] and stato(r[3:4]) is not None or (len(r) >= 5 and r[0] and r[0] != "N."):
            ore = next((m[0] for c in r[4:] if (m := re.search(r"\d{1,2}:\d{2} - \d{1,2}:\d{2}", c))), "")
            out.append({"n": r[0], "nome": norma(r[2]), "st": stato(r[3:4]), "txt": r[3], "ore": ore, "nota": ""})
        elif out and len(r) <= 3 and any("nota" in c.lower() for c in r):
            out[-1]["nota"] = re.sub(r"^\s*(nota\s*)+", "", " ".join(c for c in r if c), flags=re.I).strip()
    return out


def leggi(u):
    q = urllib.request.Request(u, headers={"User-Agent": "mappa-sci-folgarida (uso personale; github.com/pier21q/mappa-sci-folgarida)", "Accept-Language": "it"})
    with urllib.request.urlopen(q, timeout=40) as r:
        return r.read().decode("utf-8", "replace")


def componi(pagine, adesso):
    S = {"agg": adesso.strftime("%Y-%m-%dT%H:%M"), "fonte": "https://www.ski.it"}
    lette = {k: voci(t) for k, t in pagine.items()}
    for z, f in ZONE.items():
        D = json.load(open(f, encoding="utf-8"))
        S[z] = {"p": {}, "i": {}}
        for k, elenco in (("p", D["piste"]), ("i", D["impianti"])):
            attesi = mancano = 0
            for o in elenco:
                if z == "c" and k == "i" and o["n"] == "6":
                    continue  # la Malghette sta nell'elenco di Folgarida
                attesi += 1
                nome = norma(o["nome"])
                v = [x for x in lette[k] if x["n"] == o["n"] and (x["nome"] == nome or nome in x["nome"] or x["nome"] in nome)]
                if not v:
                    print(f"  non trovata: {z}/{k} {o['n']} {o['nome']}")
                    mancano += 1
                    avviso = "Stato non trovato su ski.it"  # nel dubbio la mappa non ci fa passare
                    S[z][k][o["n"]] = [0, avviso, []] if k == "p" else [0, "", avviso]
                    continue
                v = v[0]
                st = v["st"] if v["st"] is not None else 0
                nota = v["nota"] or ("" if v["st"] is not None else v["txt"])
                if re.search(r"early ups|scia prima", nota, re.I):
                    nota = ""
                S[z][k][o["n"]] = [st, nota.capitalize(), finestre(nota)] if k == "p" else [st, v["ore"], nota.capitalize()]
            print(f"{z}/{k}: {attesi - mancano} su {attesi}, aperte {sum(x[0] for x in S[z][k].values())}")
            if mancano > attesi * 0.2:
                raise ValueError(f"lettura incompleta di {z}/{k}: la pagina di ski.it potrebbe essere cambiata")
    return S


if __name__ == "__main__":
    ora = datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Rome"))
    try:
        S = componi({k: leggi(u) for k, u in PAGINE.items()}, ora)
    except Exception as e:  # rete o pagina cambiata: resta l'ultimo stato buono
        print(f"::warning::Stato non aggiornato: {e}")
        sys.exit(0)
    json.dump(S, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("scritto", sys.argv[1], S["agg"])
