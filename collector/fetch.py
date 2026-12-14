"""Descarga torneos nuevos y los guarda normalizados en data/raw/<fuente>/<id>.json.

Formato normalizado de un evento:
{
  "source", "id", "name", "date" (YYYY-MM-DD), "players", "regulation" ("M-C", "M-D"...),
  "url",
  "teams": {player_id: {"name", "record": [w, l, t], "placing", "mons": [{"species", "item", "ability", "moves"}]}},
  "matches": [[player_a, player_b, resultado]]   # 1 = gana A, 0 = gana B, 0.5 = empate. Vacío si la fuente no tiene rondas.
}
"""
import datetime as dt
import json
import pathlib
import re
import sys
import time

import requests

from normalize import limitless_regulation, species_name

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
START = "2026-09-01"          # inicio de la temporada 2027 (M-C en adelante)
MIN_PLAYERS = 100
UA = {"User-Agent": "tablero-vgc/1.0 (+https://github.com/danimaish/tablero-vgc)"}
S = requests.Session()
S.headers.update(UA)


def get(url, intentos=6, **kw):
    for intento in range(intentos):
        try:
            r = S.get(url, timeout=120, **kw)
            if r.status_code == 429:
                espera = int(r.headers.get("Retry-After") or 30 * (intento + 1))
                print(f"  límite de peticiones, espero {espera}s", file=sys.stderr)
                time.sleep(min(espera, 300))
                continue
            if r.status_code == 404:
                r.raise_for_status()        # no tiene sentido reintentar
            r.raise_for_status()
            return r
        except requests.HTTPError as e:
            if e.response is not None and e.response.status_code == 404:
                raise
            if intento == intentos - 1:
                raise
            time.sleep(5 * (intento + 1))
        except requests.RequestException as e:
            if intento == intentos - 1:
                raise
            print(f"  reintento {url}: {e}", file=sys.stderr)
            time.sleep(5 * (intento + 1))
    raise RuntimeError(f"sin respuesta tras {intentos} intentos: {url}")


def save(ev):
    d = RAW / ev["source"]
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{ev['id']}.json").write_text(json.dumps(ev, ensure_ascii=False, separators=(",", ":")))


def have(source, eid):
    return (RAW / source / f"{eid}.json").exists()


# ---------------- Calendario de regulaciones (pokestats) ----------------
REG_RANGES = []


def load_regs():
    data = get("https://pokestats.top/api/championships/regs").json()["data"]
    for r in data:
        m = re.search(r"Reg\.(M-[A-Z])", r["reg"])
        if m and r.get("min_date"):
            REG_RANGES.append((r["min_date"], m.group(1)))
    REG_RANGES.sort()


def reg_for_date(date):
    reg = None
    for start, name in REG_RANGES:
        if start <= date:
            reg = name
    return reg


# ---------------- pokedata.ovh (regionales oficiales, copia de RK9) ----------------
PD = "https://pokedata.ovh/standings2/"
MONTHS = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July",
                                      "August", "September", "October", "November", "December"], 1)}


def pd_date(text):
    # "October 31-November 1, 2026" / "December 4-6, 2026"
    m = re.match(r"(\w+) (\d+).*?(\d{4})", text)
    return f"{m.group(3)}-{MONTHS[m.group(1)]:02d}-{int(m.group(2)):02d}"


def fetch_pokedata():
    html = get(PD).text
    events = re.findall(r'<div class="tournament vg"[^>]*><div class="title">([^<]+)</div><div class="dates">([^<]+)</div>.*?name="id" value="(\d+)"', html)
    for title, dates, eid in events:
        date = pd_date(dates)
        if date < START or have("pokedata", eid):
            continue
        print(f"pokedata {eid} {title} {date}")
        try:
            roster = get(f"{PD}RosterData/{eid}.json").json()
            csv = get(f"{PD}getpairings.php", params={"id": eid, "division": "Masters"}).text
        except Exception as e:
            print(f"  sin datos todavía: {e}")
            continue
        teams, key_by_label = {}, {}
        for p in roster:
            if p.get("d") != "M" or not p.get("tl"):
                continue
            pid = p["Team List"].split("/")[-1]
            mons = [{"species": species_name(m[5]), "item": m[6], "ability": m[4], "moves": m[7]} for m in p["tl"]]
            teams[pid] = {"name": p["n"], "country": p["c"], "record": [0, 0, 0], "placing": None, "mons": mons}
            key_by_label.setdefault(f"{p['n']} [{p['c']}]", pid)
        matches, seen = [], set()
        for line in csv.splitlines():
            cols = line.split("\t")
            if len(cols) < 5:
                continue
            a, b, res, _, rnd = cols[:5]
            pa, pb = key_by_label.get(a), key_by_label.get(b)
            if pa:
                rec = teams[pa]["record"]
                rec[{"W": 0, "L": 1, "T": 2}.get(res, 2)] += 1
            if not (pa and pb):
                continue
            k = (rnd, frozenset((pa, pb)))
            if k in seen:
                continue
            seen.add(k)
            matches.append([pa, pb, {"W": 1, "L": 0}.get(res, 0.5)])
        if not matches:
            print("  sin emparejamientos todavía, se reintenta la próxima semana")
            continue
        save({"source": "pokedata", "id": eid, "name": title, "date": date, "players": len(teams),
              "regulation": reg_for_date(date), "url": f"{PD}{eid}", "teams": teams, "matches": matches})


# ---------------- Limitless (torneos online) ----------------
LL = "https://play.limitlesstcg.com/api"


def fetch_limitless():
    page = 1
    while True:
        ts = get(f"{LL}/tournaments", params={"game": "VGC", "limit": 100, "page": page}).json()
        if not ts:
            break
        for t in ts:
            date = (t.get("date") or "")[:10]
            fmt = limitless_regulation(t.get("name"), t.get("format"))
            if date < START or (t.get("players") or 0) < MIN_PLAYERS or not fmt:
                continue
            if have("limitless", t["id"]):
                continue
            print(f"limitless {t['id']} {t['name']} {date} {t['players']}")
            try:
                st = get(f"{LL}/tournaments/{t['id']}/standings").json()
                pr = get(f"{LL}/tournaments/{t['id']}/pairings").json()
            except Exception as e:
                print(f"  se reintenta la próxima vez: {e!r}", file=sys.stderr)
                continue
            teams = {}
            for p in st:
                if not p.get("decklist"):
                    continue
                rec = p.get("record") or {}
                teams[p["player"]] = {
                    "name": p.get("name"), "country": p.get("country"),
                    "record": [rec.get("wins", 0), rec.get("losses", 0), rec.get("ties", 0)],
                    "placing": p.get("placing"),
                    "mons": [{"species": species_name(m.get("name") or m.get("id")), "item": m.get("item"),
                              "ability": m.get("ability"), "moves": m.get("attacks") or []} for m in p["decklist"]],
                }
            matches = []
            for m in pr:
                a, b, w = m.get("player1"), m.get("player2"), m.get("winner")
                if not (a and b) or w == -1:
                    continue
                matches.append([a, b, 1 if w == a else 0 if w == b else 0.5])
            save({"source": "limitless", "id": t["id"], "name": t["name"], "date": date,
                  "players": t.get("players"), "regulation": fmt,
                  "url": f"https://play.limitlesstcg.com/tournament/{t['id']}", "teams": teams, "matches": matches})
            time.sleep(2)
        if min((t.get("date") or "9")[:10] for t in ts) < START:
            break
        page += 1


# ---------------- pokestats.top (Victory Road y otros sin emparejamientos) ----------------
PS = "https://pokestats.top/api/championships/"


def winner(ev):
    for t in ev["teams"].values():
        if t.get("placing") == 1:
            return (t.get("name") or "").strip().lower()
    return None


def fetch_pokestats():
    pd_ids = {p.stem for p in (RAW / "pokedata").glob("*.json")}
    ll = [json.loads(p.read_text()) for p in (RAW / "limitless").glob("*.json")]
    for start, reg in REG_RANGES:
        if reg < "M-C":
            continue
        evs = get(PS + "reg/" + requests.utils.quote(f"Champions Reg.{reg}")).json()["data"]
        for e in evs:
            eid = e["id"]
            if e["start_date"] < START or e["players"] < MIN_PLAYERS or have("pokestats", eid):
                continue
            if eid.split("-")[0] in pd_ids:          # ya lo tenemos con rondas desde pokedata
                continue
            if any(x["date"] == e["start_date"] and abs((x["players"] or 0) - e["players"]) <= 3
                   and winner(x) == (e.get("winner") or "").strip().lower() for x in ll):
                continue                              # ya lo tenemos desde Limitless (mismo día, tamaño y campeón)
            print(f"pokestats {eid} {e['name']} {e['start_date']} {e['players']}")
            st = get(PS + f"{eid}/standings").json()["data"]
            teams = {}
            for i, p in enumerate(st):
                w, l, t = (list(map(int, p["record"].split("-"))) + [0, 0, 0])[:3]
                teams[str(i)] = {"name": p["player"], "country": p.get("nat"), "record": [w, l, t],
                                 "placing": p.get("placing"),
                                 "mons": [{"species": species_name(m["pokemon"]), "item": m.get("item"),
                                           "ability": m.get("ability"), "moves": m.get("moves") or []}
                                          for m in p.get("pokemons") or []]}
            save({"source": "pokestats", "id": eid, "name": e["name"], "date": e["start_date"],
                  "players": e["players"], "regulation": reg,
                  "url": f"https://pokestats.top/championships/{eid}/standings", "teams": teams, "matches": []})


# ---------------- circuit.victoryroad.pro (VR Challenges con rondas) ----------------
VRC = "https://circuit.victoryroad.pro"
MONTHS_EN = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August",
                                         "September", "October", "November", "December"], 1)}


def fetch_vrcircuit():
    home = get(VRC + "/").text
    slugs = sorted(set(re.findall(r'href="/tournament/([a-z0-9-]+)"', home)))
    print(f"circuito VR: {len(slugs)} torneos en la portada")
    ps_cache = {}
    for slug in slugs:
        if have("vrcircuit", slug):
            continue
        html = get(f"{VRC}/tournament/{slug}").text
        m = re.search(r'<script id="partidas-json" type="application/json">(.*?)</script>', html, re.S)
        reg = re.search(r"Regulation Set (M-[A-Z])", html)
        fecha = re.search(r'class="tp-fecha">(\d+) (\w+)', html)
        if not (m and reg and fecha):
            print(f"  {slug}: sin datos de rondas todavía")
            continue
        month = MONTHS_EN[fecha.group(2)]
        year = 2026 if month >= 9 else 2027                 # temporada sep 2026 - ago 2027
        date = f"{year}-{month:02d}-{int(fecha.group(1)):02d}"
        if date < START:
            continue
        data = json.loads(m.group(1))
        J, H = data["j"], data["h"]
        if len(J) < MIN_PLAYERS:
            continue
        name = re.search(r"<h1>([^<]+)</h1>", html).group(1).strip()
        print(f"vrcircuit {slug} {name} {date} {len(J)}")
        # pokestats tiene los sets completos (movimientos) del mismo torneo: se cruzan por nombre de jugador
        sets = {}
        try:
            if reg.group(1) not in ps_cache:
                ps_cache[reg.group(1)] = get(PS + "reg/" + requests.utils.quote(f"Champions Reg.{reg.group(1)}")).json()["data"]
            same = [e for e in ps_cache[reg.group(1)] if e["start_date"] == date and abs(e["players"] - len(J)) <= 3]
            if same:
                for p in get(PS + f"{same[0]['id']}/standings").json()["data"]:
                    sets[p["player"].split("\n")[0].strip().lower()] = {species_name(x["pokemon"]): x for x in p.get("pokemons") or []}
        except Exception as e:
            print(f"  sin sets de pokestats: {e!r}", file=sys.stderr)
        teams = {}
        for i, pl in enumerate(J):
            nm, place, rec, team = pl[0], pl[3], pl[4], pl[5] or []
            w, l = (list(map(int, re.findall(r"\d+", rec or ""))) + [0, 0])[:2]
            full = sets.get(nm.strip().lower(), {})
            mons = []
            for mon in team:
                sp = species_name(mon[1])
                x = full.get(sp, {})
                mons.append({"species": sp, "item": mon[3] or x.get("item"), "ability": x.get("ability"),
                             "moves": x.get("moves") or []})
            teams[str(i)] = {"name": nm, "country": pl[2], "record": [w, l, 0], "placing": place, "mons": mons}
        matches, seen = [], set()
        for i, rounds in enumerate(H):
            for rd in rounds or []:
                rnd, opp, res = rd[0], rd[1], rd[2]
                if res not in ("V", "D", "E") or opp is None or opp < 0:
                    continue
                k = (str(rnd), frozenset((i, opp)))
                if k in seen:
                    continue
                seen.add(k)
                matches.append([str(i), str(opp), {"V": 1, "D": 0}.get(res, 0.5)])
        save({"source": "vrcircuit", "id": slug, "name": name, "date": date, "players": len(J),
              "regulation": reg.group(1), "url": f"{VRC}/tournament/{slug}", "teams": teams, "matches": matches})


# ---------------- Smogon (ladder, mensual) ----------------
def fetch_smogon():
    idx = get("https://www.smogon.com/stats/").text
    months = sorted(set(re.findall(r'href="(\d{4}-\d{2})/"', idx)))[-3:]
    out = RAW / "smogon"
    out.mkdir(parents=True, exist_ok=True)
    for month in months:
        listing = get(f"https://www.smogon.com/stats/{month}/chaos/").text
        for f in sorted(set(re.findall(r'href="(gen9championsvgc\d{4}regm[a-z]-1760\.json)"', listing))):
            reg = "M-" + f.split("regm")[1][0].upper()
            target = out / f"{month}_{reg}.json"
            if target.exists():
                continue
            print(f"smogon {month} {f}")
            data = get(f"https://www.smogon.com/stats/{month}/chaos/{f}").json()
            slim = {"month": month, "regulation": reg, "battles": data["info"]["number of battles"], "pokemon": {}}
            for name, d in data["data"].items():
                if d.get("usage", 0) < 0.005:
                    continue
                tm = sorted(d.get("Teammates", {}).items(), key=lambda kv: -kv[1])[:15]
                items = sorted(d.get("Items", {}).items(), key=lambda kv: -kv[1])[:5]
                slim["pokemon"][species_name(name)] = {"usage": d["usage"], "raw": d.get("Raw count"),
                                                       "teammates": tm, "items": items}
            target.write_text(json.dumps(slim, ensure_ascii=False))


# ---------------- World Cup VGC (worldcupvgc.com + vrpastes) ----------------
WC = "https://worldcupvgc.com"
WC_START = dt.date(2026, 12, 2)          # semana 1 (las jornadas van de miércoles a miércoles)
CACHE = ROOT / "data" / "cache"
PASTE_API = "https://vrpaste-backend.vercel.app/api/paste/{}?lang=english"   # la API que usa la propia web de vrpastes


def wc_paste(pid):
    f = CACHE / "vrpastes" / f"{pid}.json"
    if f.exists():
        return json.loads(f.read_text())
    try:
        d = get(PASTE_API.format(pid)).json()
    except Exception as e:
        print(f"  paste {pid}: {e!r}", file=sys.stderr)
        return None
    mons = [{"species": species_name(m.get("species") or m.get("name") or ""), "item": m.get("item"),
             "ability": m.get("ability"), "moves": [x for x in (m.get("moves") or []) if x]}
            for m in d.get("teams") or []]
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(mons, ensure_ascii=False))
    time.sleep(0.3)
    return mons


def wc_parse_match(html):
    s = html.replace("<!-- -->", "")
    wk = re.search(r"Group Stage, Week (\d+)|Week (\d+) of the World Cup", s)
    week = int(next(g for g in wk.groups() if g)) if wk else None
    stage = "group" if "— Group Stage" in s else "playoff"
    i = s.find(">Sets<")
    sets = []
    if i < 0:
        return week, stage, sets
    parts = re.split(r"<span[^>]*>Set (\d+)</span>", s[i:])
    for n, blk in zip(parts[1::2], parts[2::2]):
        blk = blk.split("</li>")[0] if "</li>" in blk else blk
        anchors = [m for m in re.finditer(r'<a[^>]*title="([^"]+)"[^>]*href="/teams/([^/"]+)/players/([^"/]+)"', blk)]
        if len(anchors) < 2:
            continue
        players = []
        for j, a in enumerate(anchors[:2]):
            seg = blk[a.start(): anchors[j + 1].start() if j == 0 else len(blk)]
            paste = re.search(r"vrpastes\.com/([A-Za-z0-9_-]+)", seg)
            games = re.search(r'aria-label="(\d+) games?"', seg)
            players.append({"name": a.group(1), "team": a.group(2), "slug": a.group(3),
                            "paste": paste.group(1) if paste else None,
                            "species": re.findall(r'<img[^>]*title="([^"]+)"', seg),
                            "games": int(games.group(1)) if games else 0})
        sets.append({"set": int(n), "players": players})
    return week, stage, sets


def fetch_worldcup():
    idx = CACHE / "worldcup"
    idx.mkdir(parents=True, exist_ok=True)
    ticker = get(f"{WC}/matches").text
    status = {}
    for w, st, slug in re.findall(r'aria-label="Wk (\d+), (\w+):[^"]*"[^>]*href="/matches/([a-z0-9-]+)"', ticker):
        status[slug] = st
    for slug in set(re.findall(r'href="/matches/([a-z0-9-]+)"', ticker)):
        status.setdefault(slug, "?")
    for slug, st in sorted(status.items()):
        f = idx / f"{slug}.json"
        if f.exists() and json.loads(f.read_text()).get("status") == "Final":
            continue
        try:
            week, stage, sets = wc_parse_match(get(f"{WC}/matches/{slug}").text)
        except Exception as e:
            print(f"  worldcup {slug}: {e!r}", file=sys.stderr)
            continue
        if week is None:
            continue
        f.write_text(json.dumps({"slug": slug, "status": st, "week": week, "stage": stage, "sets": sets}, ensure_ascii=False))
        time.sleep(0.3)
    # un evento por semana, con los sets terminados (al mejor de 3)
    weeks = {}
    for f in sorted(idx.glob("*.json")):
        m = json.loads(f.read_text())
        ev = weeks.setdefault(m["week"], {"teams": {}, "matches": []})
        for st in m["sets"]:
            a, b = st["players"]
            if max(a["games"], b["games"]) < 2:
                continue                      # set sin terminar
            for p in (a, b):
                if p["slug"] not in ev["teams"]:
                    mons = wc_paste(p["paste"]) if p["paste"] else None
                    if not mons:
                        mons = [{"species": species_name(x), "item": None, "ability": None, "moves": []} for x in p["species"]]
                    ev["teams"][p["slug"]] = {"name": p["name"], "country": p["team"], "record": [0, 0, 0],
                                              "placing": None, "mons": mons}
            win = 1 if a["games"] > b["games"] else 0
            ev["matches"].append([a["slug"], b["slug"], win])
            ev["teams"][a["slug"]]["record"][0 if win else 1] += 1
            ev["teams"][b["slug"]]["record"][1 if win else 0] += 1
    for w, ev in sorted(weeks.items()):
        if not ev["matches"]:
            continue
        save({"source": "worldcup", "id": f"wc26-w{w}", "name": f"World Cup VGC 2026 · Semana {w}",
              "date": (WC_START + dt.timedelta(weeks=w - 1)).isoformat(), "players": len(ev["teams"]),
              "regulation": "M-D", "url": f"{WC}/matches", "teams": ev["teams"], "matches": ev["matches"]})
        print(f"  worldcup semana {w}: {len(ev['teams'])} jugadores, {len(ev['matches'])} sets")


if __name__ == "__main__":
    load_regs()
    for name, fn in [("pokedata", fetch_pokedata), ("limitless", fetch_limitless), ("vrcircuit", fetch_vrcircuit), ("worldcup", fetch_worldcup),
                     ("pokestats", fetch_pokestats), ("smogon", fetch_smogon)]:
        try:
            fn()
        except Exception as e:     # una fuente caída no debe tumbar las demás
            print(f"ERROR en {name}: {e!r}", file=sys.stderr)
    print("hecho", dt.datetime.now(dt.timezone.utc).isoformat())
