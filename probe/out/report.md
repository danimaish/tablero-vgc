# Prueba de fuentes (2026-12-14 18:59 UTC)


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

- GET https://pokedata.ovh/standings2/1000080 -> 200
- html (8464 bytes): '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1.0">\n<base href="/standings2/">\n<title>Tournaments</title>\n<link rel="stylesheet" href="/standings2/tournament.css?v=1791375692">\n</head>\n<body>\n<div class="title">2027 Gdansk Pokémon VGC Regional Championships</div><div class="date">October 31-November 1, 2026</div><div class="division" onclick="this.querySelector(\'form\').submit()" style="position:relative"><div class="name">Masters</div><span class="div-count-badge">758</span><form method="POST" action="" style="display:none"><input type="hidden" name="id" value="1000080"><input type="hidden" name="division" value="Masters"></form></div>\n<div class="division" onclick="this.querySelector(\'form\').submit()" style='
- scripts: []
- GET https://www.pokedata.ovh/standings2/1000080 -> 200
- html (8464 bytes): '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1.0">\n<base href="/standings2/">\n<title>Tournaments</title>\n<link rel="stylesheet" href="/standings2/tournament.css?v=1791375692">\n</head>\n<body>\n<div class="title">2027 Gdansk Pokémon VGC Regional Championships</div><div class="date">October 31-November 1, 2026</div><div class="division" onclick="this.querySelector(\'form\').submit()" style="position:relative"><div class="name">Masters</div><span class="div-count-badge">758</span><form method="POST" action="" style="display:none"><input type="hidden" name="id" value="1000080"><input type="hidden" name="division" value="Masters"></form></div>\n<div class="division" onclick="this.querySelector(\'form\').submit()" style='
- scripts: []
- texto visible (inicio):
```
2027 Gdansk Pokémon VGC Regional Championships
October 31-November 1, 2026
Masters
758
Senior
29
Junior
17
Standings Home
This website is not affiliated with, sponsored or endorsed by, or in any way associated with The Pokemon Company International Inc/Nintendo/Creatures Inc./GAME FREAK Inc./RK9.gg
•
These standings are calculated outside of the tournament software and are not official.
•
Server Gen Time: 0.46 ms
```
- respuestas JSON capturadas: 1
  - 204 https://pokedata.ovh/cdn-cgi/rum? (0 bytes)
- enlaces (0), primeros 40:

## pokestats.top

- GET https://pokestats.top/api/championships/reg/Champions%20Reg.M-C -> 200
- eventos M-C: 24; ejemplos: 1000093-0 2027 Las Vegas Regional Championship (984); 1000090-0 2027 Stuttgart Regional Championship (982); vr20261121-2 Clasificatorio n.º 4 (155); 1000088-0 2026 Latin America International Championship (652); vr20261114 VR November Challenge #2 (189); 1000084-0 2027 Buenos Aires Special Event (128); vr20261107-2 Clasificatorio n.º 3 (198); vr20261107 VR November Challenge #1 (224)
- abro el evento más grande: 2027 Frankfurt Regional Championship
- la acción falló: TimeoutError('Locator.click: Timeout 30000ms exceeded.\nCall log:\n  - waiting for get_by_text("Reg.M-C").first\n    - locator resolved to <option value="Champions Reg.M-C">Champions Reg.M-C</option>\n  - attempting click action\n    2 × waiting for element to be visible, enabled and stable\n      - element is not visible\n    - retrying click action\n    - waiting 20ms\n    2 × waiting for element to be visible, enabled and stable\n      - element is not visible\n    - retryi
- texto visible (inicio):
```
VGC Championships
🧮
Damage Calculator
VGC Stats
Regulation:
Champions Reg.M-D
Champions Reg.M-C
Champions Reg.M-B
Champions Reg.M-A
Gen9 Reg.I
Gen9 Reg.F
Gen9 Reg.H
Gen9 Reg.G
Search:
Championship	Date	Regulation	Players		Champion

VR December Challenge #1
	2026-12-12	Champions Reg.M-D	280	
	
Matthew Henry

Total: 1 records
```
- respuestas JSON capturadas: 5
  - 200 https://pokestats.top/championships/locales/en/app.en.json?v=20261214021030 (3260 bytes)
  - 200 https://pokestats.top/championships/locales/en/country.en.json (2448 bytes)
  - 200 https://pokestats.top/api/championships/regs (610 bytes)
  - 200 https://pokestats.top/api/championships/regs (610 bytes)
  - 200 https://pokestats.top/api/championships/reg/Champions%20Reg.M-D (167 bytes)
- enlaces (5), primeros 40:
  - https://apps.apple.com/app/id6686406395
  - https://play.google.com/store/apps/details?id=com.feng.pokemonVgStats
  - https://pokestats.top/apk/vgc-stats.apk
  - https://pokestats.top/calc
  - https://www.paypal.com/ncp/payment/K7KNW24Y566DL

## RK9

- texto visible (inicio):
```
Events &
Tournaments
Organizer
Dashboard
English
Deutsch
Español
Français
Italiano
Português
日本語
한국어
Sign in
2027 Gdansk Pokémon Regional Championships
October 31-November 1, 2026
General information
Visit the 2027 Gdansk Pokémon Regional Championships event site
Venue
AMBEREXPO
Halls A, B & C
ul. Zaglowa 11
Gdansk, Poland 80-560
https://www.amberexpo.pl/
Helpful Links
2027 Gdansk Pokémon Regional Championships event site
2027 Gdansk Pokémon Regional Championships Support
RK9 Support Center
Championship Series Competitor Agreement

The Championship Series Competitor Agreement sets forth the legal terms and conditions that govern your participation in Pokémon Championship Series tournaments, and other competitions that are organized or sanctioned by The Pokémon Company International, Inc. This Agreement applies to all levels of competitive play that award Championship Points, including but not limited to Regional Championships, International Championships, and the World Championships, whether held online or in person.

All competitors must review and accept the Championship Series Competitor Agreement before they will be allowed to register. If you have already reviewed and accepted the agreement, you do not need to accept it again.

Review and accept the Championship Series Competitor Agreement

TCG Regional Championship
Registration details
Live Roster
Tournament Pairings

VGC Regional Championship
Registration details
Live Roster
Tournament Pairings

Pokémon GO Regional Cha
```
- respuestas JSON capturadas: 6
  - 200 https://ka-p.fontawesome.com/releases/v7.3.1/css/pro-v4-shims.min.css?token=8c12879507 (21081 bytes)
  - 200 https://ka-p.fontawesome.com/releases/v7.3.1/css/pro-v4-font-face.min.css?token=8c12879507 (6049 bytes)
  - 200 https://ka-p.fontawesome.com/assets/8c12879507/41696394/kit.css?token=8c12879507 (205743 bytes)
  - 200 https://firebase.googleapis.com/v1alpha/projects/-/apps/1:524333022195:web:63664a4dd5b49774477086/webConfig (355 bytes)
  - 200 https://firebaseinstallations.googleapis.com/v1/projects/rk9-project-2/installations (626 bytes)
  - 204 https://www.google-analytics.com/g/collect?v=2&tid=G-G4JCEPVKW6&gtm=45je6ca0v883771317za208zd883771317xf1&_p=1797274796311&gcd=13l3l3l3l1l1&npa=0&dma=0&_fid=eygnZxfBRepYt9aiCooLI4&cid=246865813.1797274796&frm=0&pscdl=noapi&rcb=13&sr=1280x720&uaa=x86&uab=64&uafvl=Chromium%3B160.0.8195.19%7CHeadlessChrome%3B160.0.8195.19%7CNot)A%253BBrand%3B99.0.0.0&uam=&uamb=0&uap=Windows&uapv=&uaw=0&ul=en-us&_s=1&tag_exp=115616985~115938465~115938468~120213116~120385422~124706729~124706737&sid=1797274796&sct=1&seg=0&dl=https%3A%2F%2Fwww.rk9.gg%2Fevent%2Fpokemon-gdansk-2027&dt=2027%20Gdansk%20Pok%C3%A9mon%20Regional%20Championships%20-%20RK9&en=page_view&_fv=1&_nsi=1&_ss=1&_ee=1&ep.origin=firebase&tfd=823 (0 bytes)
- enlaces (22), primeros 40:
  - https://bsky.app/profile/rk9.gg
  - https://support.rk9.gg/
  - https://support.rk9.gg/home/
  - https://www.rk9.gg/
  - https://www.rk9.gg/event/pokemon-gdansk-2027#
  - https://www.rk9.gg/event/pokemon-gdansk-2027/competitor-agreement
  - https://www.rk9.gg/event/pokemon-gdansk-2027/sides
  - https://www.rk9.gg/events/pokemon
  - https://www.rk9.gg/login
  - https://www.rk9.gg/organizer
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux
  - https://www.rk9.gg/privacy
  - https://www.rk9.gg/roster/GD001-Hoo7UUNiVvyRG4
  - https://www.rk9.gg/roster/GD002-0AEzTp3tRJXkux
  - https://www.rk9.gg/roster/GD003-KGDsfHitNPb0nD
  - https://www.rk9.gg/spectator/pokemon-gdansk-2027
  - https://www.rk9.gg/terms
  - https://www.rk9.gg/tournament/GD001-Hoo7UUNiVvyRG4
  - https://www.rk9.gg/tournament/GD002-0AEzTp3tRJXkux
  - https://www.rk9.gg/tournament/GD003-KGDsfHitNPb0nD
  - https://www.rk9.gg/tournaments

### Subpágina https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4
- texto visible (inicio):
```
Events &
Tournaments
Organizer
Dashboard
English
Sign in
Tournament Pairings
2027 Gdansk Pokémon TCG Regional Championships
October 31, 2026 at 08:30
Time zone: Europe/Warsaw CET
Last uploaded: 1 months ago — 2123 players
Tables Remaining: 0 of 1
Show Only Incomplete
Masters in Round 17
Senior in Round 15
Junior in Round 13
R1
R2
R3
R4
R5
R6
R7
R8
R9
R10
R11
R12
R13
R14
R15
R16
R17
Standings
Player 1
Table #
Player 2
Finn Lasse
Fries [DE]
(13-3-1)

Table
521

Aarni
Karjala [FI]
(14-1-2)


   |      |   

RK9 Support Center  |  Privacy Notice  |  Terms of Service

© Copyright 2026 RK9 Labs, LLC
```
- respuestas JSON capturadas: 6
  - 200 https://ka-p.fontawesome.com/releases/v7.3.1/css/pro-v4-shims.min.css?token=8c12879507 (21081 bytes)
  - 200 https://ka-p.fontawesome.com/releases/v7.3.1/css/pro-v4-font-face.min.css?token=8c12879507 (6049 bytes)
  - 200 https://ka-p.fontawesome.com/assets/8c12879507/41696394/kit.css?token=8c12879507 (205743 bytes)
  - 200 https://firebase.googleapis.com/v1alpha/projects/-/apps/1:524333022195:web:63664a4dd5b49774477086/webConfig (355 bytes)
  - 200 https://firebaseinstallations.googleapis.com/v1/projects/rk9-project-2/installations (625 bytes)
  - 204 https://www.google-analytics.com/g/collect?v=2&tid=G-G4JCEPVKW6&gtm=45je6ca0v883771317za208zd883771317xf1&_p=1797274801664&gcd=13l3l3l3l1l1&npa=0&dma=0&_fid=fDVOiT6o3bzFrV9PyT2CMm&cid=63164949.1797274802&frm=0&pscdl=noapi&rcb=8&sr=1280x720&uaa=x86&uab=64&uafvl=Chromium%3B160.0.8195.19%7CHeadlessChrome%3B160.0.8195.19%7CNot)A%253BBrand%3B99.0.0.0&uam=&uamb=0&uap=Windows&uapv=&uaw=0&ul=en-us&_s=1&tag_exp=115938465~115938469~119860443~120213116~120385423~124706729~124706737&sid=1797274801&sct=1&seg=0&dl=https%3A%2F%2Fwww.rk9.gg%2Fpairings%2FGD001-Hoo7UUNiVvyRG4&dt=Tournament%20Pairings%20-%20RK9&en=page_view&_fv=1&_nsi=1&_ss=1&_ee=1&ep.origin=firebase&tfd=1152 (0 bytes)
- enlaces (53), primeros 40:
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P0
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P0-standings
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P0R1
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P0R10
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P0R11
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P0R12
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P0R13
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P0R2
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P0R3
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P0R4
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P0R5
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P0R6
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P0R7
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P0R8
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P0R9
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P2
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P2-standings
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P2R1
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P2R10
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P2R11
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P2R12
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P2R13
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P2R14
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P2R15
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P2R16
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P2R17
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P2R2
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P2R3
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P2R4
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P2R5
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P2R6
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P2R7
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P2R8
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P2R9
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P9
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P9-standings
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P9R1
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P9R10
  - https://www.rk9.gg/pairings/GD001-Hoo7UUNiVvyRG4#P9R11

### Subpágina https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux
- texto visible (inicio):
```
Events &
Tournaments
Organizer
Dashboard
English
Sign in
Tournament Pairings
2027 Gdansk Pokémon VGC Regional Championships
October 31, 2026 at 08:30
Time zone: Europe/Warsaw CET
Last uploaded: 1 months ago — 804 players
Tables Remaining: 0 of 1
Show Only Incomplete
Masters in Round 16
Senior in Round 8
Junior in Round 9
R1
R2
R3
R4
R5
R6
R7
R8
R9
R10
R11
R12
R13
R14
R15
R16
Standings
Player 1
Table #
Player 2
Javier
Varela [ES]
(14-2-0)

Table
22

Jude Gerard
Lee Wei Cong [SG]
(13-3-0)


   |      |   

RK9 Support Center  |  Privacy Notice  |  Terms of Service

© Copyright 2026 RK9 Labs, LLC
```
- respuestas JSON capturadas: 6
  - 200 https://ka-p.fontawesome.com/releases/v7.3.1/css/pro-v4-shims.min.css?token=8c12879507 (21081 bytes)
  - 200 https://ka-p.fontawesome.com/releases/v7.3.1/css/pro-v4-font-face.min.css?token=8c12879507 (6049 bytes)
  - 200 https://ka-p.fontawesome.com/assets/8c12879507/41696394/kit.css?token=8c12879507 (205743 bytes)
  - 200 https://firebase.googleapis.com/v1alpha/projects/-/apps/1:524333022195:web:63664a4dd5b49774477086/webConfig (355 bytes)
  - 200 https://firebaseinstallations.googleapis.com/v1/projects/rk9-project-2/installations (625 bytes)
  - 204 https://www.google-analytics.com/g/collect?v=2&tid=G-G4JCEPVKW6&gtm=45je6ca0v883771317za208zd883771317xf1&_p=1797274806932&gcd=13l3l3l3l1l1&npa=0&dma=0&_fid=f649nGEQoWrpGjiQmyQXmX&cid=227286327.1797274807&frm=0&pscdl=noapi&rcb=14&sr=1280x720&uaa=x86&uab=64&uafvl=Chromium%3B160.0.8195.19%7CHeadlessChrome%3B160.0.8195.19%7CNot)A%253BBrand%3B99.0.0.0&uam=&uamb=0&uap=Windows&uapv=&uaw=0&ul=en-us&_s=1&tag_exp=115616986~115938466~115938468~120213116~120385423~124706729~124706737&sid=1797274807&sct=1&seg=0&dl=https%3A%2F%2Fwww.rk9.gg%2Fpairings%2FGD002-0AEzTp3tRJXkux&dt=Tournament%20Pairings%20-%20RK9&en=page_view&_fv=1&_nsi=1&_ss=1&_ee=1&ep.origin=firebase&tfd=1100 (0 bytes)
- enlaces (41), primeros 40:
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P0
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P0-standings
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P0R1
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P0R2
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P0R3
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P0R4
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P0R5
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P0R6
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P0R7
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P0R8
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P0R9
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P1
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P1-standings
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P1R1
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P1R2
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P1R3
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P1R4
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P1R5
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P1R6
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P1R7
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P1R8
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P2
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P2-standings
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P2R1
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P2R10
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P2R11
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P2R12
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P2R13
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P2R14
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P2R15
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P2R16
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P2R2
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P2R3
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P2R4
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P2R5
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P2R6
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P2R7
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P2R8
  - https://www.rk9.gg/pairings/GD002-0AEzTp3tRJXkux#P2R9

### Subpágina https://www.rk9.gg/roster/GD001-Hoo7UUNiVvyRG4
- texto visible (inicio):
```
Events &
Tournaments
Organizer
Dashboard
English
Sign in
Live Roster
2027 Gdansk Pokémon TCG Regional Championships
October 31, 2026 at 08:30
Time zone: Europe/Warsaw CET

Registration closes: 2026-10-28 at 23:59
Deck list submission closes: 2026-10-31 at 07:30

Show 
50
100
250
All
 entries
Search:
Player ID	First name	Last name	Country	Division	Deck List	Standing
2....1	Aarni	Karjala	FI	Masters	 View	1
4....5	Aarni	H.	FI	Senior	 View	11
5....3	Aaron	Goodwin	UK	Masters	 View	1277
1....3	Aaron	Fletcher	UK	Masters	 View	179
4....3	Aaron	Rautio	FI	Masters	 View	1193
6....5	Aatos	Junnonen	FI	Masters	 View	1153
5....3	Abduljabbar	Bassmar	PL	Masters	 View	1525
3....4	Abe	Morales	US	Masters	 View	943
1....0	Abel	van der Slikke	NL	Masters	 View	1478
2....9	Adam	Luck	UK	Masters	 View	235
6....7	Adam	Sałaj	PL	Masters	 View	1348
4....6	Adam	Wooldridge	UK	Masters	 View	1706
5....5	Adam	B.	PL	Junior	 View	45
4....2	Adam	P.	PL	Junior	 View	40
4....9	Adam	C.	CZ	Senior	 View	141
4....1	Adam	J.	PL	Junior	 View	29
3....6	Adam	Tobór	PL	Masters	 View	765
4....8	Adam	Fahlström	SE	Masters	 View	207
5....4	Adam	Harris	UK	Masters	 View	1491
5....9	Adam	Majewski	PL	Masters	 View	1638
5....9	Adam	N.	UK	Senior	 View	229
1....9	Adam	Celarek	PL	Masters	 View	1431
4....5	Adam	V.	SK	Senior	 View	95
4....7	Adam	Marshall	UK	Masters	 View	1246
4....7	Adam	V.	CZ	Senior	 View	18
5....3	Adam	Jedynak	PL	Masters	 View	1188
4....2	Adam	L.	PL	Junior	 View	77
5....0	Adam	Rohde	SE	Masters	 View	433
4....1	Addison	R.	
```
- respuestas JSON capturadas: 6
  - 200 https://ka-p.fontawesome.com/releases/v7.3.1/css/pro-v4-shims.min.css?token=8c12879507 (21081 bytes)
  - 200 https://ka-p.fontawesome.com/releases/v7.3.1/css/pro-v4-font-face.min.css?token=8c12879507 (6049 bytes)
  - 200 https://ka-p.fontawesome.com/assets/8c12879507/41696394/kit.css?token=8c12879507 (205743 bytes)
  - 200 https://firebase.googleapis.com/v1alpha/projects/-/apps/1:524333022195:web:63664a4dd5b49774477086/webConfig (355 bytes)
  - 200 https://firebaseinstallations.googleapis.com/v1/projects/rk9-project-2/installations (622 bytes)
  - 204 https://www.google-analytics.com/g/collect?v=2&tid=G-G4JCEPVKW6&gtm=45je6ca0v883771317za208zd883771317xf1&_p=1797274815345&gcd=13l3l3l3l1l1&npa=0&dma=0&_fid=fkqKD5KsXv3Zg_9bDPVW3N&cid=300157676.1797274815&frm=0&pscdl=noapi&rcb=8&sr=1280x720&uaa=x86&uab=64&uafvl=Chromium%3B160.0.8195.19%7CHeadlessChrome%3B160.0.8195.19%7CNot)A%253BBrand%3B99.0.0.0&uam=&uamb=0&uap=Windows&uapv=&uaw=0&ul=en-us&_s=1&tag_exp=115938465~115938469~119860442~120213116~120385423~124706729~124706737~124896445&sid=1797274815&sct=1&seg=0&dl=https%3A%2F%2Fwww.rk9.gg%2Froster%2FGD001-Hoo7UUNiVvyRG4&dt=Live%20Roster%20-%20RK9&en=page_view&_fv=1&_nsi=1&_ss=1&_ee=1&ep.origin=firebase&tfd=4235 (0 bytes)
- enlaces (2), primeros 40:
  - https://www.rk9.gg/roster/GD001-Hoo7UUNiVvyRG4#
  - https://www.rk9.gg/tournaments