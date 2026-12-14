"""Busca la base de la API de vrpastes y prueba un paste."""
import pathlib, re, requests
OUT = pathlib.Path(__file__).parent / "out"; OUT.mkdir(exist_ok=True)
UA = {"User-Agent": "tablero-vgc/1.0 (+https://github.com/danimaish/tablero-vgc)"}
rep = []
h = requests.get("https://www.vrpastes.com/1s5wxxPF", headers=UA, timeout=60).text
for js in sorted(set(re.findall(r'src="(/_next/static/chunks/[^"]+\.js)[^"]*"', h))):
    t = requests.get("https://www.vrpastes.com" + js, headers=UA, timeout=60).text
    i = t.find("/api/paste/")
    if i >= 0:
        rep.append(f"{js}: ...{t[max(0, i-1500):i+200]}")
        rep.append("urls: " + ", ".join(sorted(set(re.findall(r'https?://[a-zA-Z0-9.-]+', t)))))
for base in ["https://api.vrpastes.com", "https://vrpastes.com", "https://www.vrpastes.com"]:
    try:
        x = requests.get(f"{base}/api/paste/1s5wxxPF?lang=en", headers=UA, timeout=30)
        rep.append(f"- {base} -> {x.status_code} {x.headers.get('content-type')} {x.text[:1500]!r}")
    except Exception as e:
        rep.append(f"- {base} -> {e!r}")
(OUT / "wc_report.md").write_text("\n".join(rep)); print("\n".join(rep))
