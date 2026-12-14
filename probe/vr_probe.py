"""Busca las rondas del VR December Challenge #1 en Battlefy y en circuit.victoryroad.pro."""
import json, pathlib, re, requests
OUT = pathlib.Path(__file__).parent / "out"; OUT.mkdir(exist_ok=True)
UA = {"User-Agent": "tablero-vgc-probe/0.1"}
rep = []
def get(u, **kw):
    try:
        r = requests.get(u, headers=UA, timeout=60, **kw)
        rep.append(f"- GET {u} -> {r.status_code} {len(r.text)}B {r.headers.get('content-type')}")
        return r
    except Exception as e:
        rep.append(f"- GET {u} -> ERROR {e!r}"); return None
CF = "https://dtmwra1jsgyb0.cloudfront.net"
for slug in ["vr-dec26", "vr-nov26"]:
    r = get(f"https://circuit.victoryroad.pro/tournament/{slug}")
    if r is not None:
        ids = sorted(set(re.findall(r"battlefy\.com/[^\"' <]+", r.text)))
        rep.append(f"  battlefy links: {ids[:5]}")
        rep.append(f"  inicio: {r.text[:600]!r}")
r = get(f"{CF}/tournaments/6ae8d0b7e6c678001939ed17", params={"extend[stages]": "true"})
org = None
if r is not None and r.ok:
    t = r.json(); t = t[0] if isinstance(t, list) else t
    org = t.get("organizationID"); rep.append(f"  nov26: name={t.get('name')} org={org} stages={[ (s.get('_id'), s.get('name')) for s in t.get('stages', [])]}")
if org:
    for when in ["past", "upcoming"]:
        r = get(f"https://search.battlefy.com/tournament/organization/{org}/{when}", params={"page": 1, "size": 15})
        if r is not None and r.ok:
            for x in r.json().get("tournaments", []):
                rep.append(f"  {when}: {x.get('_id')} {x.get('slug')} {x.get('startTime')} {x.get('name')}")
                if "december" in (x.get("name") or "").lower() and "1" in x.get("name", ""):
                    tid = x["_id"]
                    tr = get(f"{CF}/tournaments/{tid}", params={"extend[stages]": "true"}).json()
                    tr = tr[0] if isinstance(tr, list) else tr
                    for s in tr.get("stages", []):
                        rep.append(f"    stage {s['_id']} {s.get('name')} {s.get('bracket', {}).get('type')}")
                        m = get(f"{CF}/stages/{s['_id']}/matches")
                        if m is not None and m.ok:
                            ms = m.json(); rep.append(f"    partidas: {len(ms)}")
                            (OUT / f"bf_{s['_id']}_matches.json").write_text(json.dumps(ms[:3], indent=1)[:20000])
                            rep.append("    ejemplo: " + json.dumps(ms[0])[:1500] if ms else "    vacío")
                    t2 = get(f"{CF}/tournaments/{tid}/teams")
                    if t2 is not None and t2.ok:
                        tt = t2.json(); rep.append(f"    equipos inscritos: {len(tt)}; ejemplo: {json.dumps(tt[0])[:1200] if tt else ''}")
(OUT / "vr_report.md").write_text("\n".join(rep)); print("\n".join(rep))
