"""Unifica los nombres de especie entre fuentes (Limitless, pokedata/RK9, pokestats, Smogon)."""
import re

FORMS = {
    "hisuian": "Hisui", "alolan": "Alola", "galarian": "Galar", "paldean": "Paldea",
    "female": "F", "eternal flower": "Eternal", "therian": "Therian", "bloodmoon": "Bloodmoon",
    "wellspring mask": "Wellspring", "hearthflame mask": "Hearthflame", "cornerstone mask": "Cornerstone",
}
IGNORE = {"male", "unremarkable form", "incarnate forme", "teal mask", "normal form", "standard mode"}


NATURES = {"Hardy", "Lonely", "Brave", "Adamant", "Naughty", "Bold", "Docile", "Relaxed", "Impish", "Lax",
           "Timid", "Hasty", "Serious", "Jolly", "Naive", "Modest", "Mild", "Quiet", "Bashful", "Rash",
           "Calm", "Gentle", "Sassy", "Careful", "Quirky"}
COSMETIC = ("Tatsugiri", "Maushold", "Vivillon", "Alcremie", "Squawkabilly", "Dudunsparce", "Gastrodon",
            "Florges", "Flabebe", "Furfrou", "Sinistcha", "Polteageist", "Poltchageist")


def is_valid(name):
    """False para entradas basura (naturalezas, huecos vacíos) que algunas fuentes cuelan como especie."""
    if not name or name == "?":
        return False
    # basura de algunas fuentes: trozos de HTML o títulos de páginas de pastes
    if len(name) > 30 or not re.fullmatch(r"[A-Z][A-Za-z0-9 .'’:%-]*", name):
        return False
    base = name.replace(" Nature", "")
    return base not in NATURES


PREFIX = {"Alolan": "Alola", "Galarian": "Galar", "Hisuian": "Hisui", "Paldean": "Paldea",
          "Heat": "Heat", "Wash": "Wash", "Frost": "Frost", "Fan": "Fan", "Mow": "Mow", "Bloodmoon": "Bloodmoon"}


def display_to_id(name):
    """Nombres de Limitless ("Alolan Ninetales", "Indeedee ♀", "Lycanroc Dusk") -> estilo Showdown."""
    name = name.replace("♀", "-F").replace("♂", "").strip()
    name = re.sub(r"\s+-F$", "-F", name)
    if name == "Eternal Flower Floette":
        return "Floette-Eternal"
    if name in ("Low Key Toxtricity", "Toxtricity-Low-Key"):
        return "Toxtricity"
    m = re.match(r"^Paldean Tauros (\w+) Breed$", name)
    if m:
        return f"Tauros-Paldea-{m.group(1)}"
    m = re.match(r"^(\w+) (.+)$", name)
    if m and m.group(1) in PREFIX and m.group(2) != "Jr.":
        return f"{m.group(2)}-{PREFIX[m.group(1)]}"
    m = re.match(r"^(Lycanroc|Urshifu|Ogerpon|Necrozma|Calyrex|Oricorio) (.+?)( Form)?$", name)
    if m:
        return f"{m.group(1)}-{m.group(2).replace(' ', '-')}"
    m = re.match(r"^(\w+) \w+ Form$", name)             # "Tatsugiri Droopy Form"
    if m:
        return m.group(1)
    return name


def species_name(name):
    if not name:
        return "?"
    name = display_to_id(name.strip())
    m = re.match(r"^(.*?)\s*\[(.+)\]$", name)         # "Floette [Eternal Flower]" (RK9)
    if m:
        base, form = m.group(1), m.group(2).lower()
        if form in IGNORE or base in COSMETIC:
            return base
        for k, v in FORMS.items():
            if k in form:
                return f"{base}-{v}"
        if "breed" in form:                         # Tauros Paldea
            return f"{base}-Paldea-{form.split()[0].title()}"
        return base
    name = re.sub(r"-Mega(-[A-Z])?$", "", name)      # la mega (X, Y, Z...) se ve por el objeto
    for base in COSMETIC:                            # formas solo estéticas: Tatsugiri-Curly...
        if name.startswith(base + "-"):
            return base
    if name.lower() in ("floette", "floette-eternal", "floette-eternal-flower"):
        return "Floette-Eternal"          # en Champions solo se usa el Floette de Flor Eterna
    if re.fullmatch(r"[a-z0-9-]+", name):            # ids de Limitless: "raichu", "arcanine-hisui"
        name = "-".join(p.capitalize() for p in name.split("-"))
    return name


def limitless_regulation(name, fmt):
    """Limitless todavía no tiene código M-D: muchos torneos de M-D salen como CUSTOM o M-C.
    Si el nombre dice la regulación, manda el nombre; si no, el código de formato."""
    m = re.search(r"(?<![A-Za-z])(?:reg(?:ulation)?\.?\s*)?M\s*[-/ ]?\s*([A-F])(?![A-Za-z])", name or "", re.I)
    if m and (re.search(r"reg|m\s*[-/]", m.group(0), re.I) or m.group(0).upper().replace(" ", "") in ("MD", "MC", "MB", "MA")):
        return "M-" + m.group(1).upper()
    return fmt if re.fullmatch(r"M-[A-Z]", fmt or "") else None
