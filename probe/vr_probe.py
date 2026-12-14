"""Descarga la página de emparejamientos del circuito VR para ver su estructura."""
import pathlib, re, requests
OUT = pathlib.Path(__file__).parent / "out"; OUT.mkdir(exist_ok=True)
UA = {"User-Agent": "tablero-vgc/1.0 (+https://github.com/danimaish/tablero-vgc)"}
rep = []
for name, url in [("pairings", "https://circuit.victoryroad.pro/tournament/vr-dec26/pairings"),
                  ("standings", "https://circuit.victoryroad.pro/tournament/vr-dec26")]:
    r = requests.get(url, headers=UA, timeout=60)
    rep.append(f"- {url} -> {r.status_code} {len(r.text)}B")
    (OUT / f"vr_{name}.html").write_text(r.text)
    scripts = sorted(set(re.findall(r'src="([^"]+\.js[^"]*)"', r.text)))
    rep.append(f"  scripts: {scripts[:10]}")
    rep.append(f"  fetch/api: {sorted(set(re.findall(r'[\"\\'](/api/[^\"\\']+)', r.text)))[:20]}")
(OUT / "vr_report.md").write_text("\n".join(rep)); print("\n".join(rep))
