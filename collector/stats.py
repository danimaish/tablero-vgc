"""Calcula las estadísticas a partir de data/raw y escribe site/data/.

Por regulación (M-C, M-D...):
  site/data/<reg>/summary.json   uso y % de victoria por Pokémon, parejas y tríos
  site/data/<reg>/m/<slug>.json  matchups de cada core (agrupados por su primer Pokémon)
Ladder (separado): site/data/ladder.json
"""
import collections
import datetime as dt
import itertools
import json
import pathlib
import re

from normalize import is_valid, limitless_regulation, species_name

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "site" / "data"
TOP_OPP = 40


SPELL = collections.defaultdict(collections.Counter)   # clave sin signos -> grafías vistas


def canon_key(x):
    k = re.sub(r"[^a-z0-9]", "", x.lower())
    SPELL[k][x] += 1
    return k


def spelled(k):
    # entre "U-turn", "U-Turn" y "Uturn" se queda la grafía con guion/espacios más frecuente
    opts = SPELL[k].most_common()
    with_sep = [o for o in opts if re.search(r"[ -]", o[0])]
    return (with_sep or opts)[0][0]


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def key(core):
    return " + ".join(core)


def load_events():
    evs = []
    for src in ("pokedata", "limitless", "pokestats"):
        for p in sorted((RAW / src).glob("*.json")):
            ev = json.loads(p.read_text())
            if src == "limitless":                  # reclasifica por el nombre (Limitless aún no tiene código M-D)
                ev["regulation"] = limitless_regulation(ev["name"], ev["regulation"])
            for t in ev["teams"].values():          # vuelve a normalizar por si cambian las reglas de nombres
                for m in t["mons"]:
                    m["species"] = species_name(m["species"])
                t["mons"] = [m for m in t["mons"] if is_valid(m["species"])]
            evs.append(ev)
    return evs


def team_cores(mons):
    names = sorted({m["species"] for m in mons})
    return (names, list(itertools.combinations(names, 2)), list(itertools.combinations(names, 3)),
            list(itertools.combinations(names, 4)))


def new_row():
    return {"teams": 0, "w": 0, "l": 0, "t": 0, "items": collections.Counter(),
            "moves": collections.Counter(), "abilities": collections.Counter()}


def build(reg, events):
    evs = [e for e in events if e.get("regulation") == reg]
    rows = {n: collections.defaultdict(new_row) for n in (1, 2, 3, 4)}
    n_teams = 0
    # matchups[core_key][("p"|"c", opp_key)] = [partidas, victorias, empates]
    mu = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))
    n_matches = 0
    for e in evs:
        feats = {}
        for pid, t in e["teams"].items():
            if len(t["mons"]) < 4:
                continue
            singles, pairs, trios, quads = team_cores(t["mons"])
            feats[pid] = (singles, pairs, trios, quads)
            n_teams += 1
            w, l, ti = t["record"]
            for size, cores in ((1, [(s,) for s in singles]), (2, pairs), (3, trios), (4, quads)):
                for c in cores:
                    r = rows[size][c]
                    r["teams"] += 1
                    r["w"] += w
                    r["l"] += l
                    r["t"] += ti
            for m in t["mons"]:
                r = rows[1][(m["species"],)]
                if m.get("item"):
                    r["items"][canon_key(m["item"])] += 1
                if m.get("ability"):
                    r["abilities"][canon_key(m["ability"])] += 1
                for mv in {canon_key(x) for x in m.get("moves") or [] if x}:
                    r["moves"][mv] += 1
        for a, b, res in e["matches"]:
            if a not in feats or b not in feats:
                continue
            n_matches += 1
            for me, opp, score in ((a, b, res), (b, a, 1 - res)):
                s1, s2, s3, s4 = feats[me]
                o1, o2, _, _ = feats[opp]
                opp_feats = [("p", o) for o in o1] + [("c", key(o)) for o in o2]
                for c in [(s,) for s in s1] + s2:
                    d = mu[key(c)]
                    for f in opp_feats:
                        x = d[f]
                        x[0] += 1
                        x[1] += score == 1
                        x[2] += score == 0.5
                for c in s3 + s4:
                    d = mu[key(c)]
                    for o in o1:
                        x = d[("p", o)]
                        x[0] += 1
                        x[1] += score == 1
                        x[2] += score == 0.5

    def table(size):
        out = []
        for c, r in rows[size].items():
            g = r["w"] + r["l"] + r["t"]
            row = {"core": list(c), "teams": r["teams"], "usage": round(100 * r["teams"] / max(n_teams, 1), 2),
                   "w": r["w"], "l": r["l"], "t": r["t"],
                   "winrate": round(100 * (r["w"] + 0.5 * r["t"]) / g, 1) if g else None}
            if size == 1:
                n = max(r["teams"], 1)
                share = lambda cnt, k: [[spelled(x), round(100 * c / n, 1)] for x, c in cnt.most_common(k)]
                row["items"] = share(r["items"], 12)
                row["moves"] = share(r["moves"], 16)
                row["abilities"] = share(r["abilities"], 4)
            out.append(row)
        out.sort(key=lambda x: -x["teams"])
        return out

    d = OUT / slug(reg)
    (d / "m").mkdir(parents=True, exist_ok=True)
    for old in (d / "m").glob("*.json"):
        old.unlink()
    summary = {
        "regulation": reg, "updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "teams": n_teams, "matches": n_matches,
        "events": sorted(({"name": e["name"], "date": e["date"], "players": e["players"], "source": e["source"],
                           "url": e["url"], "rounds": bool(e["matches"])} for e in evs), key=lambda x: x["date"], reverse=True),
        "pokemon": table(1), "pairs": table(2), "trios": table(3), "quads": table(4),
    }
    (d / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, separators=(",", ":")))

    shards = collections.defaultdict(dict)
    for ck, opps in mu.items():
        def top(kind):
            lst = [[o, g, w, t] for (k, o), (g, w, t) in opps.items() if k == kind]
            lst.sort(key=lambda x: -x[1])
            return lst[:TOP_OPP]
        shards[slug(ck.split(" + ")[0])][ck] = {"vs_pokemon": top("p"), "vs_pairs": top("c")}
    for s, content in shards.items():
        (d / "m" / f"{s}.json").write_text(json.dumps(content, ensure_ascii=False, separators=(",", ":")))
    print(f"{reg}: {len(evs)} eventos, {n_teams} equipos, {n_matches} partidas, "
          f"{len(summary['pokemon'])} Pokémon, {len(summary['pairs'])} parejas, {len(summary['trios'])} tríos, "
          f"{len(summary['quads'])} cuartetos")
    return {"regulation": reg, "slug": slug(reg), "events": len(evs), "teams": n_teams, "matches": n_matches}


def ladder():
    files = sorted((RAW / "smogon").glob("*.json"))
    latest = {}
    for f in files:
        d = json.loads(f.read_text())
        latest[d["regulation"]] = d           # los archivos van ordenados por mes: queda el último
    out = {}
    for reg, d in latest.items():
        if reg not in ("M-D",):
            continue
        mons = sorted(({"name": n, "usage": round(100 * v["usage"], 2),
                        "teammates": [[t, round(c)] for t, c in v["teammates"][:8]],
                        "items": [[i, round(c)] for i, c in v["items"][:4]]} for n, v in d["pokemon"].items()),
                      key=lambda x: -x["usage"])
        out[reg] = {"month": d["month"], "battles": d["battles"], "cutoff": 1760, "pokemon": mons}
    (OUT / "ladder.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    events = load_events()
    regs = ["M-D"]          # Daniel solo quiere ver M-D (los datos de otras regulaciones se guardan igualmente)
    index = [build(r, events) for r in regs]
    ladder()
    (OUT / "index.json").write_text(json.dumps({"default": "M-D", "regulations": index,
                                                 "updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")},
                                                ensure_ascii=False))
