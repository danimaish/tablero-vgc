import pathlib, re, requests
OUT = pathlib.Path(__file__).parent / "out"; OUT.mkdir(exist_ok=True)
UA = {"User-Agent": "tablero-vgc/1.0 (+https://github.com/danimaish/tablero-vgc)"}
x = requests.get("https://vrpaste-backend.vercel.app/api/paste/1s5wxxPF?lang=english", headers=UA, timeout=60)
(OUT / "wc_paste_api.json").write_text(x.text)
t = requests.get("https://worldcupvgc.com/teams/brazil", headers=UA, timeout=60).text
rep = [f"api {x.status_code} {x.headers.get('content-type')}", x.text[:3000],
       "brazil matches: " + ", ".join(sorted(set(re.findall(r'/matches/[a-z0-9-]+', t))))]
(OUT / "wc_report.md").write_text("\n".join(rep)); print("\n".join(rep))
