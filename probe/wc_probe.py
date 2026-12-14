"""Busca de dónde saca vrpastes.com el contenido de un paste."""
import pathlib, re, requests
OUT = pathlib.Path(__file__).parent / "out"; OUT.mkdir(exist_ok=True)
UA = {"User-Agent": "tablero-vgc/1.0 (+https://github.com/danimaish/tablero-vgc)"}
rep = []
P = "https://www.vrpastes.com/1s5wxxPF"
r = requests.get(P, headers={**UA, "RSC": "1"}, timeout=60)
rep.append(f"- RSC {r.status_code} {r.headers.get('content-type')} {len(r.text)}B")
(OUT / "wc_paste.rsc").write_text(r.text)
h = requests.get(P, headers=UA, timeout=60).text
found = set()
for js in sorted(set(re.findall(r'src="(/_next/static/chunks/[^"]+\.js)[^"]*"', h))):
    t = requests.get("https://www.vrpastes.com" + js, headers=UA, timeout=60).text
    for m in re.findall(r'["\'`](/api/[^"\'`]{0,80}|https?://[a-z0-9.-]*(?:supabase|firebase|api)[^"\'`]{0,80})["\'`]', t):
        found.add(m)
    for m in re.finditer(r'(fetch\(.{0,120})', t):
        found.add("fetch: " + m.group(1))
rep.append("  endpoints:\n    " + "\n    ".join(sorted(found)[:60]))
for u in [P + "/export", "https://www.vrpastes.com/api/pastes/1s5wxxPF", "https://www.vrpastes.com/api/paste/1s5wxxPF"]:
    x = requests.get(u, headers=UA, timeout=60)
    rep.append(f"- {u} -> {x.status_code} {x.headers.get('content-type')} {x.text[:300]!r}")
(OUT / "wc_report.md").write_text("\n".join(rep)); print("\n".join(rep))
