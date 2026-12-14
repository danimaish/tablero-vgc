"""Unifica los nombres de especie entre fuentes (Limitless, pokedata/RK9, pokestats, Smogon)."""
import re

FORMS = {
    "hisuian": "Hisui", "alolan": "Alola", "galarian": "Galar", "paldean": "Paldea",
    "female": "F", "therian": "Therian", "bloodmoon": "Bloodmoon",
    "wellspring mask": "Wellspring", "hearthflame mask": "Hearthflame", "cornerstone mask": "Cornerstone",
}
IGNORE = {"eternal flower", "male", "unremarkable form", "incarnate forme", "teal mask", "normal form", "standard mode"}


def species_name(name):
    if not name:
        return "?"
    name = name.strip()
    m = re.match(r"^(.*?)\s*\[(.+)\]$", name)         # "Floette [Eternal Flower]" (RK9)
    if m:
        base, form = m.group(1), m.group(2).lower()
        if form in IGNORE:
            return base
        for k, v in FORMS.items():
            if k in form:
                return f"{base}-{v}"
        if "breed" in form:                         # Tauros Paldea
            return f"{base}-Paldea-{form.split()[0].title()}"
        return base
    name = re.sub(r"-Mega(-[XY])?$", "", name)       # la mega se ve por el objeto
    if name.lower() in ("floette-eternal", "floette-eternal-flower"):
        return "Floette"
    if re.fullmatch(r"[a-z0-9-]+", name):            # ids de Limitless: "raichu", "arcanine-hisui"
        name = "-".join(p.capitalize() for p in name.split("-"))
    return name
