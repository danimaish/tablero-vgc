"""Calcula las estadísticas a partir de data/raw y escribe site/data/.

Por regulación (M-C, M-D...):
  site/data/<reg>/summary.json   uso y % de victoria por Pokémon, cores (2-4) y equipos completos (teams6)
  site/data/<reg>/m/<slug>.json  matchups de cada core y, en cuartetos, qué Pokémon completan el equipo
Ladder (separado): site/data/ladder.json
"""
import collections
import datetime as dt
import itertools
import json
import shutil
import pathlib
import re

from normalize import is_valid, limitless_regulation, species_name

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "site" / "data"
TOP_OPP = 30                       # rivales guardados por tipo en cada core
MIN_TEAMS_MU = 5                   # equipos mínimos de un core para calcular sus matchups
TOP_OPP_CORES = {2: 400, 3: 400, 4: 300}   # cores rivales considerados (los más usados)
N_SHARDS = 256


def shard_of(k):
    # FNV-1a de 32 bits sobre UTF-8; la página calcula lo mismo para saber qué archivo cargar
    h = 0x811C9DC5
    for byte in k.encode("utf-8"):
        h ^= byte
        h = (h * 0x01000193) & 0xFFFFFFFF
    return h % N_SHARDS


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
    for src in ("pokedata", "limitless", "vrcircuit", "pokestats", "worldcup"):
        for p in sorted((RAW / src).glob("*.json")):
            ev = json.loads(p.read_text())
            if src == "limitless":                  # reclasifica por el nombre (Limitless aún no tiene código M-D)
                ev["regulation"] = limitless_regulation(ev["name"], ev["regulation"])
            for t in ev["teams"].values():          # vuelve a normalizar por si cambian las reglas de nombres
                for m in t["mons"]:
                    m["species"] = species_name(m["species"])
                t["mons"] = [m for m in t["mons"] if is_valid(m["species"])]
            # un VR Challenge que ya está en el circuito (con rondas) no se cuenta otra vez desde pokestats
            if src == "pokestats" and any(x["source"] == "vrcircuit" and x["date"] == ev["date"]
                                          and abs(x["players"] - (ev["players"] or 0)) <= 3 for x in evs):
                continue
            evs.append(ev)
    return evs


def team_cores(mons):
    names = sorted({m["species"] for m in mons})
    return (names, list(itertools.combinations(names, 2)), list(itertools.combinations(names, 3)),
            list(itertools.combinations(names, 4)))


def week_of(date):
    d = dt.date.fromisoformat(date)
    return (d - dt.timedelta(days=d.weekday())).isoformat()     # lunes de esa semana


def new_row():
    return {"wk": collections.defaultdict(lambda: [0, 0, 0, 0]), "teams": 0, "w": 0, "l": 0, "t": 0, "events": set(), "items": collections.Counter(),
            "moves": collections.Counter(), "abilities": collections.Counter()}


# grupos del filtro por fuente de la web
SOURCE_GROUPS = {"limitless": ("Limitless", {"limitless"}), "vr": ("Victory Road", {"vrcircuit", "pokestats"}),
                 "worldcup": ("World Cup VGC", {"worldcup"}), "rk9": ("RK9 (regionales)", {"pokedata"})}


def build(reg, events, group=None):
    evs = [e for e in events if e.get("regulation") == reg
           and (group is None or e["source"] in SOURCE_GROUPS[group][1])]
    if not evs:
        return None
    rows = {n: collections.defaultdict(new_row) for n in (1, 2, 3, 4, 6)}   # 6 = equipo completo
    fill = collections.defaultdict(collections.Counter)       # cuarteto -> Pokémon que completan el equipo
    fill_pair = collections.defaultdict(collections.Counter)  # cuarteto -> pareja que completa el equipo
    fill_n = collections.Counter()                            # equipos de 6 con ese cuarteto
    results = collections.defaultdict(list)                   # equipo -> [puesto, jugador, torneo, fecha, url]
    n_teams = 0
    week_teams = collections.Counter()
    event_feats = []
    for e in evs:
        feats = {}
        wk = week_of(e["date"])
        for pid, t in e["teams"].items():
            if len(t["mons"]) < 4:
                continue
            singles, pairs, trios, quads = team_cores(t["mons"])
            full = [tuple(singles)] if len(singles) == 6 else []
            by_size = {2: [key(c) for c in pairs], 3: [key(c) for c in trios], 4: [key(c) for c in quads]}
            feats[pid] = {"singles": singles, "by_size": by_size,
                          "keys": singles + by_size[2] + by_size[3] + by_size[4] + [key(c) for c in full]}
            if full:
                for q in quads:
                    rest = tuple(x for x in singles if x not in q)
                    fill_n[q] += 1
                    fill_pair[q][rest] += 1
                    for x in rest:
                        fill[q][x] += 1
                pl = t.get("placing")
                if pl and (pl <= 8 or pl == 1):
                    results[full[0]].append([pl, t.get("name") or "", e["name"], e["date"], e["url"]])
            n_teams += 1
            week_teams[wk] += 1
            w, l, ti = t["record"]
            for size, cores in ((1, [(s,) for s in singles]), (2, pairs), (3, trios), (4, quads), (6, full)):
                for c in cores:
                    r = rows[size][c]
                    r["teams"] += 1
                    if size == 6:
                        r["events"].add(e["name"])
                    r["w"] += w
                    r["l"] += l
                    r["t"] += ti
                    x = r["wk"][wk]
                    x[0] += 1
                    x[1] += w
                    x[2] += l
                    x[3] += ti
            for m in t["mons"]:
                r = rows[1][(m["species"],)]
                if m.get("item"):
                    r["items"][canon_key(m["item"])] += 1
                if m.get("ability"):
                    r["abilities"][canon_key(m["ability"])] += 1
                for mv in {canon_key(x) for x in m.get("moves") or [] if x}:
                    r["moves"][mv] += 1
        event_feats.append((e, feats))

    # ---- matchups (segunda pasada) ----
    # Se calculan para los cores con al menos MIN_TEAMS_MU equipos, contra Pokémon y contra los cores rivales
    # más usados (parejas, tríos y cuartetos). Con 1-4 equipos no hay partidas suficientes para sacar nada.
    eligible = {key(c) for size in (1, 2, 3, 4, 6) for c, r in rows[size].items() if r["teams"] >= MIN_TEAMS_MU}
    top_opp = {size: {key(c) for c, _ in sorted(rows[size].items(), key=lambda kv: -kv[1]["teams"])[:TOP_OPP_CORES[size]]}
               for size in (2, 3, 4)}
    mu = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))
    n_matches = 0
    for e, feats in event_feats:
        for a, b, res in e["matches"]:
            if a not in feats or b not in feats:
                continue
            n_matches += 1
            for me, opp, score in ((a, b, res), (b, a, 1 - res)):
                mine = [k for k in feats[me]["keys"] if k in eligible]
                if not mine:
                    continue
                o = feats[opp]
                opp_feats = [("p", x) for x in o["singles"]]
                for size in (2, 3, 4):
                    opp_feats += [(f"c{size}", k) for k in o["by_size"][size] if k in top_opp[size]]
                win, tie = score == 1, score == 0.5
                for k in mine:
                    d = mu[k]
                    for f in opp_feats:
                        x = d[f]
                        x[0] += 1
                        x[1] += win
                        x[2] += tie

    weeks = sorted(week_teams)

    def weekly(r):
        # por semana: [uso %, % victoria] (None si esa semana no se usó)
        out = []
        for wkk in weeks:
            tm, w, l, t = r["wk"].get(wkk, (0, 0, 0, 0))
            g = w + l + t
            out.append([round(100 * tm / week_teams[wkk], 2), round(100 * (w + t / 2) / g, 1) if g else None])
        return out

    def trend(series):
        us = [u for u, _ in series]
        delta = round(us[-1] - us[-2], 2) if len(us) >= 2 else None
        mean = sum(us) / len(us) if us else 0
        sd = round((sum((u - mean) ** 2 for u in us) / len(us)) ** 0.5, 2) if len(us) >= 2 else None
        return delta, sd

    def table(size):
        out = []
        for c, r in rows[size].items():
            g = r["w"] + r["l"] + r["t"]
            row = {"core": list(c), "teams": r["teams"], "usage": round(100 * r["teams"] / max(n_teams, 1), 2),
                   "w": r["w"], "l": r["l"], "t": r["t"],
                   "winrate": round(100 * (r["w"] + 0.5 * r["t"]) / g, 1) if g else None}
            row["weekly"] = weekly(r)
            row["delta"], row["sd"] = trend(row["weekly"])
            if size == 1:
                n = max(r["teams"], 1)
                share = lambda cnt, k: [[spelled(x), round(100 * c / n, 1)] for x, c in cnt.most_common(k)]
                row["items"] = share(r["items"], 12)
                row["moves"] = share(r["moves"], 16)
                row["abilities"] = share(r["abilities"], 4)
            if size == 6:
                res = sorted(results.get(c, []), key=lambda x: (x[0], x[3]))
                row["wins"] = sum(1 for x in res if x[0] == 1)
                row["top8"] = len(res)
                row["events"] = len({ev for ev in r["events"]})
                row["results"] = res
            out.append(row)
        out.sort(key=lambda x: -x["teams"])
        return out

    d = OUT / slug(reg) / (f"src-{group}" if group else "")
    (d / "m").mkdir(parents=True, exist_ok=True)
    for old in (d / "m").glob("*.json"):
        old.unlink()
    summary = {
        "weeks": weeks, "week_teams": [week_teams[w] for w in weeks],
        "regulation": reg, "updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "teams": n_teams, "matches": n_matches, "min_teams_mu": MIN_TEAMS_MU, "shards": N_SHARDS,
        "events": sorted(({"name": e["name"], "date": e["date"], "players": e["players"], "source": e["source"],
                           "url": e["url"], "rounds": bool(e["matches"])} for e in evs), key=lambda x: x["date"], reverse=True),
        "pokemon": table(1), "pairs": table(2), "trios": table(3), "quads": table(4), "teams6": table(6),
    }
    (d / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, separators=(",", ":")))

    shards = collections.defaultdict(dict)
    names = {"p": "vs_pokemon", "c2": "vs_pairs", "c3": "vs_trios", "c4": "vs_quads"}
    for ck, opps in mu.items():
        out = {v: [] for v in names.values()}
        for (kind, o), (g, w, t) in opps.items():
            out[names[kind]].append([o, g, w, t])
        for v in out:
            out[v].sort(key=lambda x: -x[1])
            out[v] = out[v][:TOP_OPP]
        shards[shard_of(ck)][ck] = out
    # qué Pokémon completan cada cuarteto (sobre los equipos de 6 que lo llevan)
    for q, n in fill_n.items():
        ck = key(q)
        d_ = shards[shard_of(ck)].setdefault(ck, {})
        d_["fill_n"] = n
        d_["fill"] = [[x, round(100 * c / n, 1)] for x, c in fill[q].most_common(8)]
        d_["fill_pairs"] = [[key(x), round(100 * c / n, 1)] for x, c in fill_pair[q].most_common(6)]
    for sh, content in shards.items():
        (d / "m" / f"{sh}.json").write_text(json.dumps(content, ensure_ascii=False, separators=(",", ":")))
    print(f"{reg} [{group or 'todas'}]: {len(evs)} eventos, {n_teams} equipos, {n_matches} partidas, "
          f"{len(summary['pokemon'])} Pokémon, {len(summary['pairs'])} parejas, {len(summary['trios'])} tríos, "
          f"{len(summary['quads'])} cuartetos, {len(summary['teams6'])} equipos distintos")
    return {"regulation": reg, "slug": slug(reg), "events": len(evs), "teams": n_teams, "matches": n_matches}


def build_all(reg, events):
    info = build(reg, events)
    srcs = []
    for g, (label, _) in SOURCE_GROUPS.items():
        r = build(reg, events, g)
        if r:
            srcs.append({"id": g, "label": label, "events": r["events"], "teams": r["teams"], "matches": r["matches"]})
        else:
            shutil.rmtree(OUT / slug(reg) / f"src-{g}", ignore_errors=True)
    info["sources"] = srcs
    return info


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
    index = [build_all(r, events) for r in regs]
    ladder()
    (OUT / "index.json").write_text(json.dumps({"default": "M-D", "regulations": index,
                                                 "updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")},
                                                ensure_ascii=False))
