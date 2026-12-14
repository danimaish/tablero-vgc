# Prueba de fuentes (2026-12-14 18:57 UTC)


## Limitless (API)

- GET https://play.limitlesstcg.com/api/games -> 200
- juegos: PTCG (Pokémon TCG), VGC (Pokémon VGC), OP (One Piece Card Game), DCG (Digimon Card Game), FW (DBS: Fusion World), DBS (DBS: Masters), BSS (Battle Spirits Saga), GUNDAM (Gundam Card Game), LORCANA (Disney Lorcana), SWU (Star Wars: Unlimited), RB (Riftbound), POCKET (Pokémon TCG Pocket), PGO (Pokémon GO), other (Other)
- ids VGC/Champions: ['VGC']
- GET https://play.limitlesstcg.com/api/tournaments -> 200
- VGC: 100 torneos recientes, 13 con 100+ jugadores; formatos: ['', 'CUSTOM', 'M-C']
- muestra: ⛩️Chadweezy95 VGC $15 | SHINY REGIS | TMEp45!⛩️ (2026-12-13T20:30:00.000Z, 101 jugadores, formato M-C)
- GET https://play.limitlesstcg.com/api/tournaments/6b1e01250b0fde77631dcba8/details -> 200
- GET https://play.limitlesstcg.com/api/tournaments/6b1e01250b0fde77631dcba8/standings -> 200
- GET https://play.limitlesstcg.com/api/tournaments/6b1e01250b0fde77631dcba8/pairings -> 200
- standings: 101 jugadores; pairings: 254 partidas
- standings[0]:
```json
{
 "name": "Kiddofmyco",
 "country": "BR",
 "decklist": [
  {
   "id": "raichu",
   "name": "Raichu",
   "item": "Raichunite Y",
   "ability": "Lightning Rod",
   "attacks": [
    "Zap Cannon",
    "Focus Blast",
    "Fake Out",
    "Protect"
   ],
   "nature": "Timid",
   "tera": null
  },
  {
   "id": "camerupt",
   "name": "Camerupt",
   "item": "Cameruptite",
   "ability": "Solid Rock",
   "attacks": [
    "Heat Wave",
    "Earth Power",
    "Ancient Power",
    "Protect"
   ],
   "nature": "Quiet",
   "tera": null
  },
  {
   "id": "incineroar",
   "name": "Incineroar",
   "item": "White Herb",
   "ability": "Intimidate",
   "attacks": [
    "Flare Blitz",
    "Darkest Lariat",
    "Parting Shot",
    "Fake Out"
   ],
   "nature": "Brave",
   "tera": null
  },
  {
   "id": "rillaboom",
   "name": "Rillaboom",
   "item": "Life Orb",
   "ability": "Grassy Surge",
   "attacks": [
    "Wood Hammer",
    "Grassy Glide",
    "U-turn",
    "Fake Out"
   ],
   "nature": "Adamant",
   "tera": null
  },
  {
   "id": "primarina",
   "name": "Primarina",
   "item": "Mystic Water",
   "ability": "Liquid Voice",
   "attacks": [
    "Hyper Voice",
    "Moonblast",
    "Calm Mind",
    "Protect"
   ],
   "nature": "Modest",
   "tera": null
  },
  {
   "id": "farigiraf",
   "name": "Farigiraf",
   "item": "Sitrus Berry",
   "ability": "Armor Tail",
   "attacks": [
    "Psychic",
    "Trick Room",
    "Helping Hand",
    "Protect"
   ],
   "nature": "Bold",
   "tera": null
  }
 ],
 "placing": null,
 "player": "kiddofmyco",
 "record": {
  "wins": 0,
  "losses": 2,
  "ties": 0
 },
 "drop": 2,
 "deck": {}
}
```
- pairings[0]:
```json
{
 "round": 1,
 "phase": 1,
 "table": null,
 "winner": -1,
 "games": {},
 "player1": "darthglacies"
}
```

## Smogon (ladder)

- GET https://www.smogon.com/stats/ -> 200
- último mes: 2026-11
- GET https://www.smogon.com/stats/2026-11/chaos/ -> 200
- archivos VGC/Champions: gen9championsbssregmc-0.json, gen9championsbssregmc-1500.json, gen9championsbssregmc-1630.json, gen9championsbssregmc-1760.json, gen9championsmegaevolutionbattle-0.json, gen9championsmegaevolutionbattle-1500.json, gen9championsmegaevolutionbattle-1630.json, gen9championsmegaevolutionbattle-1760.json, gen9championsnationaldex-0.json, gen9championsnationaldex-1500.json, gen9championsnationaldex-1630.json, gen9championsnationaldex-1760.json, gen9championsou-0.json, gen9championsou-1500.json, gen9championsou-1630.json, gen9championsou-1760.json, gen9championsrosterranchrumble-0.json, gen9championsrosterranchrumble-1500.json, gen9championsrosterranchrumble-1630.json, gen9championsrosterranchrumble-1760.json, gen9championsuu-0.json, gen9championsuu-1500.json, gen9championsuu-1630.json, gen9championsuu-1760.json, gen9championsvgc2026regmc-0.json, gen9championsvgc2026regmc-1500.json, gen9championsvgc2026regmc-1630.json, gen9championsvgc2026regmc-1760.json, gen9championsvgc2026regmcbo3-0.json, gen9championsvgc2026regmcbo3-1500.json, gen9championsvgc2026regmcbo3-1630.json, gen9championsvgc2026regmcbo3-1760.json, gen9vgc2024regg-0.json, gen9vgc2024regg-1500.json, gen9vgc2024regg-1630.json, gen9vgc2024regg-1760.json
- GET https://www.smogon.com/stats/2026-11/chaos/gen9championsvgc2026regmc-1760.json -> 200
- gen9championsvgc2026regmc-1760.json: info={'metagame': 'gen9championsvgc2026regmc', 'cutoff': 1760, 'cutoff deviation': 0, 'team type': None, 'number of battles': 1063949}
- claves por Pokémon (Sneasler): ['Raw count', 'Viability Ceiling', 'Abilities', 'Items', 'Spreads', 'Moves', 'Tera Types', 'Happiness', 'Teammates', 'Checks and Counters', 'usage']

## pokedata.ovh

```
Traceback (most recent call last):
  File "/home/runner/work/tablero-vgc/tablero-vgc/probe/probe.py", line 18, in section
    fn()
  File "/home/runner/work/tablero-vgc/tablero-vgc/probe/probe.py", line 115, in pokedata
    links = browse("https://pokedata.ovh/standings2/1000080", "pokedata")
            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/tablero-vgc/tablero-vgc/probe/probe.py", line 105, in browse
    report.append(f"- texto visible (inicio):\n```\n{text[:1500]}\n```")
    ^^^^^^
UnboundLocalError: cannot access local variable 'report' where it is not associated with a value

```

## pokestats.top

```
Traceback (most recent call last):
  File "/home/runner/work/tablero-vgc/tablero-vgc/probe/probe.py", line 18, in section
    fn()
  File "/home/runner/work/tablero-vgc/tablero-vgc/probe/probe.py", line 123, in pokestats
    links = browse("https://pokestats.top/championships/", "pokestats")
            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/tablero-vgc/tablero-vgc/probe/probe.py", line 105, in browse
    report.append(f"- texto visible (inicio):\n```\n{text[:1500]}\n```")
    ^^^^^^
UnboundLocalError: cannot access local variable 'report' where it is not associated with a value

```

## RK9

```
Traceback (most recent call last):
  File "/home/runner/work/tablero-vgc/tablero-vgc/probe/probe.py", line 18, in section
    fn()
  File "/home/runner/work/tablero-vgc/tablero-vgc/probe/probe.py", line 131, in rk9
    links = browse("https://rk9.gg/events/pokemon", "rk9", r"rk9\.gg/(event|tournament|pairings|roster)")
            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/runner/work/tablero-vgc/tablero-vgc/probe/probe.py", line 105, in browse
    report.append(f"- texto visible (inicio):\n```\n{text[:1500]}\n```")
    ^^^^^^
UnboundLocalError: cannot access local variable 'report' where it is not associated with a value

```