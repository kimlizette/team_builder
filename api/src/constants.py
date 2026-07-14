BASE_COLS: list[str] = [
    "pid",
    "name",
    "type1",
    "type2",
]

STATS_COLS: list[str] = ["hp", "attack", "defense", "sp_attack", "sp_defense", "speed"]

SUFFIX_COLS: list[str] = [
    "abilities",
    "moves",
    "obtainable",
    "fully_evolved",
    "family_tree",
    "evolution_level",
]

TYPE_COLS: list[str] = [
    "water",
    "psychic",
    "normal",
    "ground",
    "grass",
    "flying",
    "rock",
    "poison",
    "bug",
    "electric",
    "steel",
    "dark",
    "fighting",
    "fire",
    "dragon",
    "ice",
    "ghost",
]

# Generation III Pokemon, source: https://pokemondb.net/pokedex/game/ruby-sapphire-emerald
EMERALD_IDS: list[int] = [
    25,  # Pikachu
    26,  # Raichu
    27,  # Sandshrew
    28,  # Sandslash
    37,  # Vulpix
    38,  # Ninetales
    39,  # Jigglypuff
    40,  # Wigglytuff
    41,  # Zubat
    42,  # Golbat
    43,  # Oddish
    44,  # Gloom
    45,  # Vileplume
    54,  # Psyduck
    55,  # Golduck
    63,  # Abra
    64,  # Kadabra
    65,  # Alakazam
    66,  # Machop
    67,  # Machoke
    68,  # Machamp
    72,  # Tentacool
    73,  # Tentacruel
    74,  # Beodude
    75,  # Graveler
    76,  # Golem
    81,  # Magnemite
    82,  # Magneton
    84,  # Doduo
    85,  # Dodrio
    88,  # Grimer
    89,  # Muk
    100,  # Voltorb
    101,  # Electrode
    109,  # Koffing
    110,  # Weezing
    111,  # Rhyhorn
    112,  # Rhydon
    116,  # Horsea
    117,  # Seadra
    118,  # Goldeen
    119,  # Seaking
    120,  # Staryu
    121,  # Starmie
    127,  # Pinsir
    129,  # Magikarp
    130,  # Gyarados
    169,  # Crobat
    170,  # Chinchou
    171,  # Lanturn
    172,  # Pichu
    174,  # Igglybuff
    177,  # Natu
    178,  # Xatu
    182,  # Bellossom
    183,  # Marill
    184,  # Azumarill
    202,  # Wobbuffet
    203,  # Girafarig
    214,  # Heracross
    218,  # Slugma
    219,  # Magcargo
    222,  # Corsola
    227,  # Skarmory
    230,  # Kingdra
    231,  # Phanpy
    232,  # Donphan
]

# Source: https://pokemondb.net/emerald
UNOBTAINABLE_IDS: list[int] = [283, 284, 307, 308, 315, 335, 337]
# Source: https://www.serebii.net/emerald/gym.shtml
BOSS_ITEMS: dict[int, str] = {
    299: "oran berry",  # Nosepass
    296: "sitrus berry",  # Makuhita
    310: "sitrus berry",  # Manectric
    324: "white herb",  # Torkoal
    289: "sitrus berry",  # Slaking
    334: "oran berry",  # Altaria
    337: "sitrus berry",  # Lunatone
    338: "sitrus berry",  # Solrock
    230: "chesto berry",  # Kingdra
    359: "sitrus berry",  # Absol
    365: "sitrus berry",  # Walrein
    373: "sitrus berry",  # Salamence
    350: "sitrus berry",  # Milotic
}

EVOLUTION_MAP = {
    # Pichu, Pikachu, Raichu
    172: {"family_tree": 172, "evolution_level": 0, "fully_evolved": False},
    25: {"family_tree": 172, "evolution_level": 0, "fully_evolved": False},
    26: {"family_tree": 172, "evolution_level": 0, "fully_evolved": True},
    # Sandshrew, Sandslash
    27: {"family_tree": 27, "evolution_level": 0, "fully_evolved": False},
    28: {"family_tree": 27, "evolution_level": 22, "fully_evolved": True},
    # Vulpix, Ninetales
    37: {"family_tree": 37, "evolution_level": 0, "fully_evolved": False},
    38: {"family_tree": 37, "evolution_level": 0, "fully_evolved": True},
    # Igglybuff, Jigglypuff, Wigglytuff
    174: {"family_tree": 174, "evolution_level": 0, "fully_evolved": False},
    39: {"family_tree": 174, "evolution_level": 0, "fully_evolved": False},
    40: {"family_tree": 174, "evolution_level": 0, "fully_evolved": True},
    # Zubat, Golbat, Crobat
    41: {"family_tree": 41, "evolution_level": 0, "fully_evolved": False},
    42: {"family_tree": 41, "evolution_level": 22, "fully_evolved": False},
    169: {"family_tree": 41, "evolution_level": 22, "fully_evolved": True},
    # Oddish, Gloom, Vileplume, Bellossom
    43: {"family_tree": 43, "evolution_level": 0, "fully_evolved": False},
    44: {"family_tree": 43, "evolution_level": 21, "fully_evolved": False},
    45: {"family_tree": 43, "evolution_level": 21, "fully_evolved": True},
    182: {"family_tree": 43, "evolution_level": 21, "fully_evolved": True},
    # Psyduck, Golduck
    54: {"family_tree": 54, "evolution_level": 0, "fully_evolved": False},
    55: {"family_tree": 54, "evolution_level": 33, "fully_evolved": True},
    # Abra, Kadabra, Alakazam
    63: {"family_tree": 63, "evolution_level": 0, "fully_evolved": False},
    64: {"family_tree": 63, "evolution_level": 16, "fully_evolved": False},
    65: {"family_tree": 63, "evolution_level": 16, "fully_evolved": True},
    # Machop, Machoke, Machamp
    66: {"family_tree": 66, "evolution_level": 0, "fully_evolved": False},
    67: {"family_tree": 66, "evolution_level": 28, "fully_evolved": False},
    68: {"family_tree": 66, "evolution_level": 28, "fully_evolved": True},
    # Tentacool, Tentacruel
    72: {"family_tree": 72, "evolution_level": 0, "fully_evolved": False},
    73: {"family_tree": 72, "evolution_level": 30, "fully_evolved": True},
    # Geodude, Graveler, Golem
    74: {"family_tree": 74, "evolution_level": 0, "fully_evolved": False},
    75: {"family_tree": 74, "evolution_level": 25, "fully_evolved": False},
    76: {"family_tree": 74, "evolution_level": 25, "fully_evolved": True},
    # Magnemite, Magneton
    81: {"family_tree": 81, "evolution_level": 0, "fully_evolved": False},
    82: {"family_tree": 81, "evolution_level": 30, "fully_evolved": True},
    # Doduo, Dodrio
    84: {"family_tree": 84, "evolution_level": 0, "fully_evolved": False},
    85: {"family_tree": 84, "evolution_level": 31, "fully_evolved": True},
    # Grimer, Muk
    88: {"family_tree": 88, "evolution_level": 0, "fully_evolved": False},
    89: {"family_tree": 88, "evolution_level": 38, "fully_evolved": True},
    # Voltorb, Electrode
    100: {"family_tree": 100, "evolution_level": 0, "fully_evolved": False},
    101: {"family_tree": 100, "evolution_level": 30, "fully_evolved": True},
    # Koffing, Weezing
    109: {"family_tree": 109, "evolution_level": 0, "fully_evolved": False},
    110: {"family_tree": 109, "evolution_level": 35, "fully_evolved": True},
    # Heracross, Rhydon
    111: {"family_tree": 111, "evolution_level": 0, "fully_evolved": False},
    112: {"family_tree": 111, "evolution_level": 42, "fully_evolved": True},
    # Goldeen, Seaking
    118: {"family_tree": 118, "evolution_level": 0, "fully_evolved": False},
    119: {"family_tree": 118, "evolution_level": 33, "fully_evolved": True},
    # Staryu, Starmie
    120: {"family_tree": 120, "evolution_level": 0, "fully_evolved": False},
    121: {"family_tree": 120, "evolution_level": 0, "fully_evolved": True},
    # Pinsir
    127: {"family_tree": 127, "evolution_level": 0, "fully_evolved": True},
    # Magikarp, Gyarados
    129: {"family_tree": 129, "evolution_level": 0, "fully_evolved": False},
    130: {"family_tree": 129, "evolution_level": 20, "fully_evolved": True},
    # Chinchou, Lanturn
    170: {"family_tree": 170, "evolution_level": 0, "fully_evolved": False},
    171: {"family_tree": 170, "evolution_level": 27, "fully_evolved": True},
    # Natu, Xatu
    177: {"family_tree": 177, "evolution_level": 0, "fully_evolved": False},
    178: {"family_tree": 177, "evolution_level": 25, "fully_evolved": True},
    # Girafarig
    203: {"family_tree": 203, "evolution_level": 0, "fully_evolved": True},
    # Heracross
    214: {"family_tree": 214, "evolution_level": 0, "fully_evolved": True},
    # Slugma, Magcargo
    218: {"family_tree": 218, "evolution_level": 0, "fully_evolved": False},
    219: {"family_tree": 218, "evolution_level": 38, "fully_evolved": True},
    # Corsola
    222: {"family_tree": 222, "evolution_level": 0, "fully_evolved": True},
    # Skarmory
    227: {"family_tree": 227, "evolution_level": 0, "fully_evolved": True},
    # Horsea, Seadra, Kingdra
    116: {"family_tree": 116, "evolution_level": 0, "fully_evolved": False},
    117: {"family_tree": 116, "evolution_level": 32, "fully_evolved": False},
    230: {"family_tree": 116, "evolution_level": 32, "fully_evolved": True},
    # Phanpy, Donphan
    231: {"family_tree": 231, "evolution_level": 0, "fully_evolved": False},
    232: {"family_tree": 231, "evolution_level": 25, "fully_evolved": True},
    # Treeko, Grovyle, Sceptile
    252: {"family_tree": 252, "evolution_level": 0, "fully_evolved": False},
    253: {"family_tree": 252, "evolution_level": 16, "fully_evolved": False},
    254: {"family_tree": 252, "evolution_level": 36, "fully_evolved": True},
    # Torchic, Combusken, Blaziken
    255: {"family_tree": 255, "evolution_level": 0, "fully_evolved": False},
    256: {"family_tree": 255, "evolution_level": 16, "fully_evolved": False},
    257: {"family_tree": 255, "evolution_level": 36, "fully_evolved": True},
    # Mudkip, Marshtomp, Swampert
    258: {"family_tree": 258, "evolution_level": 0, "fully_evolved": False},
    259: {"family_tree": 258, "evolution_level": 16, "fully_evolved": False},
    260: {"family_tree": 258, "evolution_level": 36, "fully_evolved": True},
    # Poochyena, Mightyena
    261: {"family_tree": 261, "evolution_level": 0, "fully_evolved": False},
    262: {"family_tree": 261, "evolution_level": 18, "fully_evolved": True},
    # Zigzagoon, Linoone
    263: {"family_tree": 263, "evolution_level": 0, "fully_evolved": False},
    264: {"family_tree": 263, "evolution_level": 20, "fully_evolved": True},
    # Wurmple, Silcoon, Cascoon, Beautifly, Dustox
    265: {"family_tree": 265, "evolution_level": 0, "fully_evolved": False},
    266: {"family_tree": 265, "evolution_level": 7, "fully_evolved": False},
    268: {"family_tree": 265, "evolution_level": 7, "fully_evolved": False},
    267: {"family_tree": 265, "evolution_level": 10, "fully_evolved": True},
    269: {"family_tree": 265, "evolution_level": 10, "fully_evolved": True},
    # Lotad, Lombre, Ludicolo
    270: {"family_tree": 270, "evolution_level": 0, "fully_evolved": False},
    271: {"family_tree": 270, "evolution_level": 14, "fully_evolved": False},
    272: {"family_tree": 270, "evolution_level": 14, "fully_evolved": True},
    # Seedot, Nuzleaf, Shiftry
    273: {"family_tree": 273, "evolution_level": 0, "fully_evolved": False},
    274: {"family_tree": 273, "evolution_level": 14, "fully_evolved": False},
    275: {"family_tree": 273, "evolution_level": 14, "fully_evolved": True},
    # Taillow, Swellow
    276: {"family_tree": 276, "evolution_level": 0, "fully_evolved": False},
    277: {"family_tree": 276, "evolution_level": 22, "fully_evolved": True},
    # Wingull, Pelipper
    278: {"family_tree": 278, "evolution_level": 0, "fully_evolved": False},
    279: {"family_tree": 278, "evolution_level": 25, "fully_evolved": True},
    # Ralts, Kirlia, Gardevoir
    280: {"family_tree": 280, "evolution_level": 0, "fully_evolved": False},
    281: {"family_tree": 280, "evolution_level": 20, "fully_evolved": False},
    282: {"family_tree": 280, "evolution_level": 30, "fully_evolved": True},
    # Shroomish, Breloom
    285: {"family_tree": 285, "evolution_level": 0, "fully_evolved": False},
    286: {"family_tree": 285, "evolution_level": 23, "fully_evolved": True},
    # Slakoth, Vigoroth, Slaking
    287: {"family_tree": 287, "evolution_level": 0, "fully_evolved": False},
    288: {"family_tree": 287, "evolution_level": 18, "fully_evolved": False},
    289: {"family_tree": 287, "evolution_level": 36, "fully_evolved": True},
    # Nincada, Ninjask, Shedinja
    290: {"family_tree": 290, "evolution_level": 0, "fully_evolved": False},
    291: {"family_tree": 290, "evolution_level": 20, "fully_evolved": True},
    292: {"family_tree": 290, "evolution_level": 20, "fully_evolved": True},
    # Whismur, Loudred, Exploud
    293: {"family_tree": 293, "evolution_level": 0, "fully_evolved": False},
    294: {"family_tree": 293, "evolution_level": 20, "fully_evolved": False},
    295: {"family_tree": 293, "evolution_level": 40, "fully_evolved": True},
    # Makuhita, Hariyama
    296: {"family_tree": 296, "evolution_level": 0, "fully_evolved": False},
    297: {"family_tree": 296, "evolution_level": 24, "fully_evolved": True},
    # Azurill, Marill, Azumarill
    298: {"family_tree": 298, "evolution_level": 0, "fully_evolved": False},
    183: {"family_tree": 298, "evolution_level": 0, "fully_evolved": False},
    184: {"family_tree": 298, "evolution_level": 18, "fully_evolved": True},
    # Nosepass
    299: {"family_tree": 299, "evolution_level": 0, "fully_evolved": True},
    # Skitty, Delcatty
    300: {"family_tree": 300, "evolution_level": 0, "fully_evolved": False},
    301: {"family_tree": 300, "evolution_level": 0, "fully_evolved": True},
    # Sableye
    302: {"family_tree": 302, "evolution_level": 0, "fully_evolved": True},
    # Mawile
    303: {"family_tree": 303, "evolution_level": 0, "fully_evolved": True},
    # Aron, Lairon, Aggron
    304: {"family_tree": 304, "evolution_level": 0, "fully_evolved": False},
    305: {"family_tree": 304, "evolution_level": 32, "fully_evolved": False},
    306: {"family_tree": 304, "evolution_level": 42, "fully_evolved": True},
    # Electrike, Manectric
    309: {"family_tree": 309, "evolution_level": 0, "fully_evolved": False},
    310: {"family_tree": 309, "evolution_level": 26, "fully_evolved": True},
    # Plusle
    311: {"family_tree": 311, "evolution_level": 0, "fully_evolved": True},
    # Minun
    312: {"family_tree": 312, "evolution_level": 0, "fully_evolved": True},
    # Volbeat
    313: {"family_tree": 313, "evolution_level": 0, "fully_evolved": True},
    # Illumise
    314: {"family_tree": 314, "evolution_level": 0, "fully_evolved": True},
    # Gulpin, Swalot
    316: {"family_tree": 316, "evolution_level": 0, "fully_evolved": False},
    317: {"family_tree": 316, "evolution_level": 26, "fully_evolved": True},
    # Carvanha, Sharpedo
    318: {"family_tree": 318, "evolution_level": 0, "fully_evolved": False},
    319: {"family_tree": 318, "evolution_level": 30, "fully_evolved": True},
    # Wailmer, Wailord
    320: {"family_tree": 320, "evolution_level": 0, "fully_evolved": False},
    321: {"family_tree": 320, "evolution_level": 40, "fully_evolved": True},
    # Numel, Camerupt
    322: {"family_tree": 322, "evolution_level": 0, "fully_evolved": False},
    323: {"family_tree": 322, "evolution_level": 33, "fully_evolved": True},
    # Torkoal
    324: {"family_tree": 324, "evolution_level": 0, "fully_evolved": True},
    # Spoink, Grumpig
    325: {"family_tree": 325, "evolution_level": 0, "fully_evolved": False},
    326: {"family_tree": 325, "evolution_level": 32, "fully_evolved": True},
    # Spinda
    327: {"family_tree": 327, "evolution_level": 0, "fully_evolved": True},
    # Trapinch, Vibrava, Flygon
    328: {"family_tree": 328, "evolution_level": 0, "fully_evolved": False},
    329: {"family_tree": 328, "evolution_level": 35, "fully_evolved": False},
    330: {"family_tree": 328, "evolution_level": 45, "fully_evolved": True},
    # Cacnea, Cacturne
    331: {"family_tree": 331, "evolution_level": 0, "fully_evolved": False},
    332: {"family_tree": 331, "evolution_level": 32, "fully_evolved": True},
    # Swablu, Altaria
    333: {"family_tree": 333, "evolution_level": 0, "fully_evolved": False},
    334: {"family_tree": 333, "evolution_level": 35, "fully_evolved": True},
    # Seviper
    336: {"family_tree": 336, "evolution_level": 0, "fully_evolved": True},
    # Solrock
    338: {"family_tree": 338, "evolution_level": 0, "fully_evolved": True},
    # Barboach, Whiscash
    339: {"family_tree": 339, "evolution_level": 0, "fully_evolved": False},
    340: {"family_tree": 339, "evolution_level": 30, "fully_evolved": True},
    # Corphish, Crawdaunt
    341: {"family_tree": 341, "evolution_level": 0, "fully_evolved": False},
    342: {"family_tree": 341, "evolution_level": 30, "fully_evolved": True},
    # Baltoy, Claydol
    343: {"family_tree": 343, "evolution_level": 0, "fully_evolved": False},
    344: {"family_tree": 343, "evolution_level": 36, "fully_evolved": True},
    # Lileep, Cradily
    345: {"family_tree": 345, "evolution_level": 0, "fully_evolved": False},
    346: {"family_tree": 345, "evolution_level": 40, "fully_evolved": True},
    # Anorith, Armaldo
    347: {"family_tree": 347, "evolution_level": 0, "fully_evolved": False},
    348: {"family_tree": 347, "evolution_level": 40, "fully_evolved": True},
    # Feebas, Milotic
    349: {"family_tree": 349, "evolution_level": 0, "fully_evolved": False},
    350: {"family_tree": 349, "evolution_level": 0, "fully_evolved": True},
    # Castform
    351: {"family_tree": 351, "evolution_level": 0, "fully_evolved": True},
    # Kecleon
    352: {"family_tree": 352, "evolution_level": 0, "fully_evolved": True},
    # Shuppet, Banette
    353: {"family_tree": 353, "evolution_level": 0, "fully_evolved": False},
    354: {"family_tree": 353, "evolution_level": 37, "fully_evolved": True},
    # Duskull, Dusclops
    355: {"family_tree": 355, "evolution_level": 0, "fully_evolved": False},
    356: {"family_tree": 355, "evolution_level": 37, "fully_evolved": True},
    # Tropius
    357: {"family_tree": 357, "evolution_level": 0, "fully_evolved": True},
    # Chimecho
    358: {"family_tree": 358, "evolution_level": 0, "fully_evolved": True},
    # Absol
    359: {"family_tree": 359, "evolution_level": 0, "fully_evolved": True},
    # Wynaut, Wobbuffet
    360: {"family_tree": 360, "evolution_level": 0, "fully_evolved": False},
    202: {"family_tree": 360, "evolution_level": 15, "fully_evolved": True},
    # Snorunt, Glalie
    361: {"family_tree": 361, "evolution_level": 0, "fully_evolved": False},
    362: {"family_tree": 361, "evolution_level": 42, "fully_evolved": True},
    # Spheal, Sealeo, Walrein
    363: {"family_tree": 363, "evolution_level": 0, "fully_evolved": False},
    364: {"family_tree": 363, "evolution_level": 32, "fully_evolved": False},
    365: {"family_tree": 363, "evolution_level": 44, "fully_evolved": True},
    # Clamperl, Huntail, Gorebyss
    366: {"family_tree": 366, "evolution_level": 0, "fully_evolved": False},
    367: {"family_tree": 366, "evolution_level": 0, "fully_evolved": True},
    368: {"family_tree": 366, "evolution_level": 0, "fully_evolved": True},
    # Relicanth
    369: {"family_tree": 369, "evolution_level": 0, "fully_evolved": True},
    # Luvdisc
    370: {"family_tree": 370, "evolution_level": 0, "fully_evolved": True},
    # Bagon, Shelgon, Salamence
    371: {"family_tree": 371, "evolution_level": 0, "fully_evolved": False},
    372: {"family_tree": 371, "evolution_level": 30, "fully_evolved": False},
    373: {"family_tree": 371, "evolution_level": 50, "fully_evolved": True},
    # Beldum, Metang, Metagross
    374: {"family_tree": 374, "evolution_level": 0, "fully_evolved": False},
    375: {"family_tree": 374, "evolution_level": 20, "fully_evolved": False},
    376: {"family_tree": 374, "evolution_level": 45, "fully_evolved": True},
    # Regirock
    377: {"family_tree": 377, "evolution_level": 0, "fully_evolved": True},
    # Regice
    378: {"family_tree": 378, "evolution_level": 0, "fully_evolved": True},
    # Registeel
    379: {"family_tree": 379, "evolution_level": 0, "fully_evolved": True},
    # Latias
    380: {"family_tree": 380, "evolution_level": 0, "fully_evolved": True},
    # Latios
    381: {"family_tree": 381, "evolution_level": 0, "fully_evolved": True},
    # Kyogre
    382: {"family_tree": 382, "evolution_level": 0, "fully_evolved": True},
    # Groudon
    383: {"family_tree": 383, "evolution_level": 0, "fully_evolved": True},
    # Rayquaza
    384: {"family_tree": 384, "evolution_level": 0, "fully_evolved": True},
    # Jirachi
    385: {"family_tree": 385, "evolution_level": 0, "fully_evolved": True},
    # Deoxys
    386: {"family_tree": 386, "evolution_level": 0, "fully_evolved": True},
}

GEN3_DEFENSE_CHART = {
    "normal": {"fighting": 2.0, "ghost": 0.0},
    "fire": {
        "fire": 0.5,
        "water": 2.0,
        "grass": 0.5,
        "ice": 0.5,
        "ground": 2.0,
        "rock": 2.0,
        "bug": 0.5,
        "steel": 0.5,
    },
    "water": {
        "fire": 0.5,
        "water": 0.5,
        "electric": 2.0,
        "grass": 2.0,
        "ice": 0.5,
        "steel": 0.5,
    },
    "electric": {"electric": 0.5, "ground": 2.0, "flying": 0.5, "steel": 0.5},
    "grass": {
        "fire": 2.0,
        "water": 0.5,
        "electric": 0.5,
        "grass": 0.5,
        "ice": 2.0,
        "poison": 2.0,
        "ground": 0.5,
        "flying": 2.0,
        "bug": 2.0,
    },
    "ice": {"fire": 2.0, "fighting": 2.0, "rock": 2.0, "steel": 2.0, "ice": 0.5},
    "fighting": {"flying": 2.0, "psychic": 2.0, "bug": 0.5, "rock": 0.5, "dark": 0.5},
    "poison": {
        "fighting": 0.5,
        "poison": 0.5,
        "ground": 2.0,
        "psychic": 2.0,
        "bug": 0.5,
        "grass": 0.5,
    },
    "ground": {
        "water": 2.0,
        "grass": 2.0,
        "ice": 2.0,
        "poison": 0.5,
        "rock": 0.5,
        "electric": 0.0,
    },
    "flying": {
        "electric": 2.0,
        "grass": 0.5,
        "ice": 2.0,
        "fighting": 0.5,
        "bug": 0.5,
        "rock": 2.0,
        "ground": 0.0,
    },
    "psychic": {"fighting": 0.5, "psychic": 0.5, "bug": 2.0, "ghost": 2.0, "dark": 2.0},
    "bug": {
        "fire": 2.0,
        "grass": 0.5,
        "fighting": 0.5,
        "flying": 2.0,
        "ground": 0.5,
        "rock": 2.0,
    },
    "rock": {
        "normal": 0.5,
        "fire": 0.5,
        "water": 2.0,
        "grass": 2.0,
        "fighting": 2.0,
        "poison": 0.5,
        "ground": 2.0,
        "flying": 0.5,
        "steel": 2.0,
    },
    "ghost": {
        "normal": 0.0,
        "fighting": 0.0,
        "poison": 0.5,
        "bug": 0.5,
        "ghost": 2.0,
        "dark": 2.0,
    },
    "dragon": {
        "fire": 0.5,
        "water": 0.5,
        "electric": 0.5,
        "grass": 0.5,
        "ice": 2.0,
        "dragon": 2.0,
    },
    "dark": {"psychic": 0.0, "fighting": 2.0, "bug": 2.0, "ghost": 0.5, "dark": 0.5},
    "steel": {
        "normal": 0.5,
        "fire": 2.0,
        "water": 0.5,
        "electric": 0.5,
        "grass": 0.5,
        "ice": 0.5,
        "fighting": 2.0,
        "poison": 0.0,
        "ground": 2.0,
        "flying": 0.5,
        "psychic": 0.5,
        "bug": 0.5,
        "rock": 0.5,
        "dragon": 0.5,
        "steel": 0.5,
    },
}


GEN3_ATTACK_CHART = {
    "normal": {"rock": 0.5, "ghost": 0.0, "steel": 0.5},
    "fire": {
        "fire": 0.5,
        "water": 0.5,
        "grass": 2.0,
        "ice": 2.0,
        "bug": 2.0,
        "rock": 0.5,
        "dragon": 0.5,
        "steel": 2.0,
    },
    "water": {
        "fire": 2.0,
        "water": 0.5,
        "grass": 0.5,
        "ground": 2.0,
        "rock": 2.0,
        "dragon": 0.5,
    },
    "electric": {
        "water": 2.0,
        "electric": 0.5,
        "grass": 0.5,
        "ground": 0.0,
        "flying": 2.0,
        "dragon": 0.5,
    },
    "grass": {
        "fire": 0.5,
        "water": 2.0,
        "grass": 0.5,
        "poison": 0.5,
        "ground": 2.0,
        "flying": 0.5,
        "bug": 0.5,
        "rock": 2.0,
        "dragon": 0.5,
        "steel": 0.5,
    },
    "ice": {
        "fire": 0.5,
        "water": 0.5,
        "grass": 2.0,
        "ice": 0.5,
        "ground": 2.0,
        "flying": 2.0,
        "dragon": 2.0,
        "steel": 0.5,
    },
    "fighting": {
        "normal": 2.0,
        "ice": 2.0,
        "poison": 0.5,
        "flying": 0.5,
        "psychic": 0.5,
        "bug": 0.5,
        "rock": 2.0,
        "ghost": 0.0,
        "dark": 2.0,
        "steel": 2.0,
    },
    "poison": {
        "grass": 2.0,
        "poison": 0.5,
        "ground": 0.5,
        "rock": 0.5,
        "ghost": 0.5,
        "steel": 0.0,
    },
    "ground": {
        "fire": 2.0,
        "electric": 2.0,
        "grass": 0.5,
        "poison": 2.0,
        "flying": 0.0,
        "bug": 0.5,
        "rock": 2.0,
        "steel": 2.0,
    },
    "flying": {
        "electric": 0.5,
        "grass": 2.0,
        "fighting": 2.0,
        "bug": 2.0,
        "rock": 0.5,
        "steel": 0.5,
    },
    "psychic": {
        "fighting": 2.0,
        "poison": 2.0,
        "psychic": 0.5,
        "dark": 0.0,
        "steel": 0.5,
    },
    "bug": {
        "fire": 0.5,
        "grass": 2.0,
        "fighting": 0.5,
        "poison": 0.5,
        "flying": 0.5,
        "psychic": 2.0,
        "ghost": 0.5,
        "dark": 2.0,
        "steel": 0.5,
    },
    "rock": {
        "fire": 2.0,
        "ice": 2.0,
        "fighting": 0.5,
        "ground": 0.5,
        "flying": 2.0,
        "bug": 2.0,
        "steel": 0.5,
    },
    "ghost": {"normal": 0.0, "psychic": 2.0, "ghost": 2.0, "steel": 0.5},
    "dragon": {"dragon": 2.0, "steel": 0.5},
    "dark": {
        "fighting": 0.5,
        "psychic": 2.0,
        "ghost": 2.0,
        "dark": 0.5,
        "steel": 0.5,
    },
    "steel": {
        "fire": 0.5,
        "water": 0.5,
        "electric": 0.5,
        "ice": 2.0,
        "rock": 2.0,
        "steel": 0.5,
    },
}
RIVALS = [
    {
        "trainer_name": "rival1",
        "pokemon_team": [
            {
                "pokedex_id": 255,
                "pokemon_lvl": 5,
                "player_starter_dependency": 252,
            },  # Torchic if player has Treecko
            {
                "pokedex_id": 258,
                "pokemon_lvl": 5,
                "player_starter_dependency": 255,
            },  # Mudkip if player has Torchic
            {
                "pokedex_id": 252,
                "pokemon_lvl": 5,
                "player_starter_dependency": 258,
            },  # Treecko if player has Mudkip
        ],
    },
    {
        "trainer_name": "rival2",
        "pokemon_team": [
            # Track 1: Player chose Treecko (252)
            {
                "pokedex_id": 270,
                "pokemon_lvl": 13,
                "player_starter_dependency": 252,
            },  # Lotad
            {
                "pokedex_id": 255,
                "pokemon_lvl": 15,
                "player_starter_dependency": 252,
            },  # Torchic
            # Track 2: Player chose Torchic (255)
            {
                "pokedex_id": 324,
                "pokemon_lvl": 13,
                "player_starter_dependency": 255,
            },  # Torkoal (From your text)
            {
                "pokedex_id": 258,
                "pokemon_lvl": 15,
                "player_starter_dependency": 255,
            },  # Mudkip
            # Track 3: Player chose Mudkip (258)
            {
                "pokedex_id": 278,
                "pokemon_lvl": 13,
                "player_starter_dependency": 258,
            },  # Wingull
            {
                "pokedex_id": 252,
                "pokemon_lvl": 15,
                "player_starter_dependency": 258,
            },  # Treecko
        ],
    },
    # Add this right below your rival1 and rival2 configurations inside constants.py
    {
        "trainer_name": "rival3",  # Route 110 Battle
        "pokemon_team": [
            # Track 1: Player chose Treecko (252)
            {
                "pokedex_id": 278,
                "pokemon_lvl": 18,
                "player_starter_dependency": 252,
            },  # Wingull
            {
                "pokedex_id": 271,
                "pokemon_lvl": 18,
                "player_starter_dependency": 252,
            },  # Lombre
            {
                "pokedex_id": 256,
                "pokemon_lvl": 20,
                "player_starter_dependency": 252,
            },  # Combusken
            # Track 2: Player chose Torchic (255)
            {
                "pokedex_id": 271,
                "pokemon_lvl": 18,
                "player_starter_dependency": 255,
            },  # Lombre
            {
                "pokedex_id": 218,
                "pokemon_lvl": 18,
                "player_starter_dependency": 255,
            },  # Slugma
            {
                "pokedex_id": 259,
                "pokemon_lvl": 20,
                "player_starter_dependency": 255,
            },  # Marshtomp
            # Track 3: Player chose Mudkip (258)
            {
                "pokedex_id": 278,
                "pokemon_lvl": 18,
                "player_starter_dependency": 258,
            },  # Wingull
            {
                "pokedex_id": 218,
                "pokemon_lvl": 18,
                "player_starter_dependency": 258,
            },  # Slugma
            {
                "pokedex_id": 253,
                "pokemon_lvl": 20,
                "player_starter_dependency": 258,
            },  # Grovyle
        ],
    },
    {
        "trainer_name": "rival4",  # Route 119 Battle
        "pokemon_team": [
            # Track 1: Player chose Treecko (252)
            {
                "pokedex_id": 279,
                "pokemon_lvl": 29,
                "player_starter_dependency": 252,
            },  # Pelipper
            {
                "pokedex_id": 271,
                "pokemon_lvl": 29,
                "player_starter_dependency": 252,
            },  # Lombre
            {
                "pokedex_id": 256,
                "pokemon_lvl": 31,
                "player_starter_dependency": 252,
            },  # Combusken
            # Track 2: Player chose Torchic (255)
            {
                "pokedex_id": 271,
                "pokemon_lvl": 29,
                "player_starter_dependency": 255,
            },  # Lombre
            {
                "pokedex_id": 218,
                "pokemon_lvl": 29,
                "player_starter_dependency": 255,
            },  # Slugma
            {
                "pokedex_id": 259,
                "pokemon_lvl": 31,
                "player_starter_dependency": 255,
            },  # Marshtomp
            # Track 3: Player chose Mudkip (258)
            {
                "pokedex_id": 218,
                "pokemon_lvl": 29,
                "player_starter_dependency": 258,
            },  # Slugma
            {
                "pokedex_id": 271,
                "pokemon_lvl": 29,
                "player_starter_dependency": 258,
            },  # Lombre
            {
                "pokedex_id": 253,
                "pokemon_lvl": 31,
                "player_starter_dependency": 258,
            },  # Grovyle
        ],
    },
    {
        "trainer_name": "rival5",  # Lilycove City Battle (Optional)
        "pokemon_team": [
            # Track 1: Player chose Treecko (252)
            {
                "pokedex_id": 357,
                "pokemon_lvl": 31,
                "player_starter_dependency": 252,
            },  # Tropius
            {
                "pokedex_id": 279,
                "pokemon_lvl": 32,
                "player_starter_dependency": 252,
            },  # Pelipper
            {
                "pokedex_id": 272,
                "pokemon_lvl": 32,
                "player_starter_dependency": 252,
            },  # Ludicolo
            {
                "pokedex_id": 256,
                "pokemon_lvl": 34,
                "player_starter_dependency": 252,
            },  # Combusken
            # Track 2: Player chose Torchic (255)
            {
                "pokedex_id": 357,
                "pokemon_lvl": 31,
                "player_starter_dependency": 255,
            },  # Tropius
            {
                "pokedex_id": 272,
                "pokemon_lvl": 32,
                "player_starter_dependency": 255,
            },  # Ludicolo
            {
                "pokedex_id": 218,
                "pokemon_lvl": 32,
                "player_starter_dependency": 255,
            },  # Slugma
            {
                "pokedex_id": 259,
                "pokemon_lvl": 34,
                "player_starter_dependency": 255,
            },  # Marshtomp
            # Track 3: Player chose Mudkip (258)
            {
                "pokedex_id": 357,
                "pokemon_lvl": 31,
                "player_starter_dependency": 258,
            },  # Tropius
            {
                "pokedex_id": 218,
                "pokemon_lvl": 32,
                "player_starter_dependency": 258,
            },  # Slugma
            {
                "pokedex_id": 279,
                "pokemon_lvl": 32,
                "player_starter_dependency": 258,
            },  # Pelipper
            {
                "pokedex_id": 253,
                "pokemon_lvl": 34,
                "player_starter_dependency": 258,
            },  # Grovyle
        ],
    },
]

STARTERS = {
    252: [252, 253, 254],  # Treecko, Grovyle, Sceptile
    255: [255, 256, 257],  # Torchic, Combusken, Blaziken
    258: [258, 259, 260],  # Mudkip, Marshtomp, Swampert
}

RIVAL_MAPPING = {
    252: 255,  # If you pick Grass (Treecko), Rival takes Fire (Torchic)
    255: 258,  # If you pick Fire (Torchic), Rival takes Water (Mudkip)
    258: 252,  # If you pick Water (Mudkip), Rival takes Grass (Treecko)
}

BOSS_CHRON_ORDER = [
    "rival1",
    "roxanne",
    "brawly",
    "rival2",
    "wattson",
    "flannery",
    "norman",
    "rival3",
    "winona",
    "rival4",
    "tate and liza",
    "juan",
    "rival5",
    "elite four",
    "wallace",
]

# Source: https://docs.google.com/document/d/1cn5awGNEVZx3wuv-2EsIn3e746RfH5-Spm7mnP-_PxU/edit?tab=t.0
CATCHABLE_MILESTONES = {
    # --- Rival 1: Route 103 ---
    # Only Level 5 starters are physically obtainable. No Poké Balls yet.
    "rival1": [
        252,  # Treecko
        255,  # Torchic
        258,  # Mudkip
    ],
    # --- Pre-Badge #1: Roxanne (Rustboro Gym) ---
    # Poké Balls unlocked. Early routes, Petalburg Woods, and Rusturf Tunnel are accessible.
    "roxanne": [
        253,
        254,  # Grovyle, Sceptile (Evolutions unlocked via leveling)
        256,
        257,  # Combusken, Blaziken
        259,
        260,  # Marshtomp, Swampert
        261,
        262,  # Poochyena, Mightyena
        263,
        264,  # Zigzagoon, Linoone
        265,
        266,
        267,
        268,
        269,  # Wurmple line
        270,
        271,
        272,  # Lotad, Lombre, Ludicolo
        273,
        274,
        275,  # Seedot, Nuzleaf, Shiftry
        276,
        277,  # Taillow, Swellow
        278,
        279,  # Wingull, Pelipper
        280,
        281,
        282,  # Ralts, Kirlia, Gardevoir
        285,
        286,  # Shroomish, Breloom
        287,
        288,
        289,  # Slakoth, Vigoroth, Slaking
        290,
        291,
        292,  # Nincada, Ninjask, Shedinja
        293,
        294,
        295,  # Whismur, Loudred, Exploud
        300,
        301,  # Skitty, Delcatty
        63,
        64,  # Abra, Kadabra
        183,
        184,  # Marill, Azumarill
    ],
    # --- Rival 2: Route 110 ---
    # Unlocks early Dewford items & Granite Cave 1F before you face the rival roadblock.
    "rival2": [
        74,
        75,  # Geodude, Graveler
        296,
        297,  # Makuhita, Hariyama
        41,
        42,
        169,  # Zubat, Golbat, Crobat
        302,  # Sableye
        304,
        305,
        306,  # Aron, Lairon, Aggron
        129,
        130,  # Magikarp, Gyarados (Old Rod)
        72,
        73,  # Tentacool, Tentacruel (Old Rod)
        118,
        119,  # Goldeen, Seaking (Old Rod)
    ],
    # --- Pre-Badge #2: Brawly (Dewford Gym) ---
    # No brand new wild locations open between the Rival 2 underpass fight and Brawly.
    "brawly": [],
    # --- Pre-Badge #3: Wattson (Mauville Gym) ---
    # Route 110 wild grass and Route 117 are accessible now that the rival has moved.
    "wattson": [
        311,
        312,  # Plusle, Minun
        309,
        310,  # Electrike, Manectric
        43,
        44,
        45,  # Oddish, Gloom, Vileplume
        316,
        317,  # Gulpin, Swalot
        313,
        314,  # Volbeat, Illumise
    ],
    # --- Pre-Badge #4: Flannery (Lavaridge Gym) ---
    # Route 111, Route 112, Fiery Path, Route 113, Route 114, Jagged Pass, and Meteor Falls.
    "flannery": [
        299,  # Nosepass (Requires Rock Smash - Granite Cave B2F)
        322,
        323,  # Numel, Camerupt
        324,  # Torkoal
        66,
        67,  # Machop, Machoke
        88,
        89,  # Grimer, Muk
        109,
        110,  # Koffing, Weezing
        218,
        219,  # Slugma, Magcargo
        327,  # Spinda
        227,  # Skarmory
        333,
        334,  # Swablu, Altaria
        336,  # Seviper
        325,
        326,  # Spoink, Grumpig
        338,  # Solrock
        360,
        202,  # Wynaut, Wobbuffet (Egg Gift)
        182,  # Bellossom (Requires Sun Stone via wild Solrock)
    ],
    # --- Pre-Badge #5: Norman (Petalburg Gym) ---
    # Go-Goggles open up the Route 111 Desert and Mirage Tower.
    "norman": [
        331,
        332,  # Cacnea, Cacturne
        27,
        28,  # Sandshrew, Sandslash
        343,
        344,  # Baltoy, Claydol
        328,
        329,
        330,  # Trapinch, Vibrava, Flygon
        347,
        348,  # Anorith, Armaldo (Claw Fossil)
        298,  # Azurill
    ],
    # --- Rival 3: Route 119 ---
    # Norman's defeat unlocks Surf! You have full access to coastal paths, Safari Zone, and the Good Rod before the rival blocks you.
    "rival3": [
        100,
        101,  # Voltorb, Electrode (Surf required)
        81,
        82,  # Magnemite, Magneton (Surf required)
        174,
        39,
        40,  # Igglybuff, Jigglypuff, Wigglytuff (Surf required)
        172,
        25,
        26,  # Pichu, Pikachu, Raichu (Safari Zone)
        84,
        85,  # Doduo, Dodrio (Safari Zone)
        177,
        178,  # Natu, Xatu (Safari Zone)
        203,  # Girafarig (Safari Zone)
        214,  # Heracross (Safari Zone)
        127,  # Pinsir (Safari Zone)
        111,
        112,  # Rhyhorn, Rhydon (Safari Zone)
        231,
        232,  # Phanpy, Donphan (Safari Zone)
        54,
        55,  # Psyduck, Golduck (Safari Zone Surf)
        318,
        319,  # Carvanha, Sharpedo (Good Rod)
        320,
        321,  # Wailmer, Wailord (Good Rod)
        339,
        340,  # Barboach, Whiscash (Good Rod)
        341,
        342,  # Corphish, Crawdaunt (Good Rod)
        349,
        350,  # Feebas, Milotic (Route 119 fishing)
        351,  # Castform (Weather Institute Gift right before the match)
        357,  # Tropius (Route 119 tall grass)
        353,
        354,  # Shuppet, Banette (Route 121 tall grass right past the route bridge)
        355,
        356,  # Duskull, Dusclops (Route 121 tall grass)
    ],
    # --- Pre-Badge #6: Winona (Fortree Gym) ---
    # Defeating Rival 3 opens the path to Fortree City, Route 120, and the Devon Scope.
    "winona": [
        352,  # Kecleon (Devon Scope static encounter)
        358,  # Chimecho (Mt. Pyre Summit)
        37,
        38,  # Vulpix, Ninetales (Mt. Pyre grass)
        359,  # Absol (Route 120)
    ],
    # --- Rival 4: Lilycove City ---
    # No brand new wild maps open between Fortree Gym and the Lilycove city gates.
    "rival4": [],
    # --- Pre-Badge #7: Tate and Liza (Mossdeep Gym) ---
    # Defeating Rival 4 clears the city. Unlocks Super Rod and ocean navigation to Shoal Cave.
    "tate and liza": [
        370,  # Luvdisc (Super Rod)
        222,  # Corsola (Super Rod)
        120,
        121,  # Staryu, Starmie (Super Rod)
        116,
        117,  # Horsea, Seadra (Super Rod)
        363,
        364,
        365,  # Spheal, Sealeo, Walrein (Shoal Cave)
        361,
        362,  # Snorunt, Glalie (Shoal Cave Low Tide Ice Room)
    ],
    # --- Rival 5: Route 120 (Final) ---
    # Landmarked point for the optional end-game variant check.
    "rival5": [],
    # --- Pre-Badge #8: Juan (Sootopolis Gym) ---
    # Access to Dive allows underwater exploration, Sootopolis, and Sky Pillar.
    "juan": [
        366,  # Clamperl
        369,  # Relicanth (Dive required)
        170,
        171,  # Chinchou, Lanturn (Dive required)
        377,
        378,
        379,  # Regirock, Regice, Registeel (Sealed Chamber puzzle via Dive)
        384,  # Rayquaza (Sky Pillar awakening event trigger)
    ],
    # --- Pre-Elite Four & Post-Game ---
    # HM07 Waterfall unlocks the deep depths of Meteor Falls and access to Victory Road.
    "elite four": [
        345,
        346,  # Lileep, Cradily (Root Fossil revival now available)
        303,  # Mawile (Victory Road encounters)
        371,
        372,
        373,  # Bagon, Shelgon, Salamence (Waterfall room inside Meteor Falls)
    ],
    "wallace": [
        380,
        381,  # Latias, Latios (Post-Game Roaming sequence triggers here)
        382,
        383,  # Kyogre, Groudon (Marine/Terra Caves unlocked via Weather Institute)
        374,
        375,
        376,  # Beldum, Metang, Metagross (Steven's house gift unlocked post-champion)
    ],
}


for index, milestone in enumerate(BOSS_CHRON_ORDER):
    if index > 0:
        previous_milestone = BOSS_CHRON_ORDER[index - 1]
        CATCHABLE_MILESTONES[milestone] = list(
            set(
                CATCHABLE_MILESTONES[milestone]
                + CATCHABLE_MILESTONES[previous_milestone]
            )
        )
