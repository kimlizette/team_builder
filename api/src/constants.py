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
            {  # Torchic if player has Treecko
                "pokedex_id": 255,
                "pokemon_lvl": 5,
                "player_starter_dependency": 252,
            },
            {  # Mudkip if player has Torchic
                "pokedex_id": 258,
                "pokemon_lvl": 5,
                "player_starter_dependency": 255,
            },
            {  # Treecko if player has Mudkip
                "pokedex_id": 252,
                "pokemon_lvl": 5,
                "player_starter_dependency": 258,
            },
        ],
    },
    {
        "trainer_name": "rival2",
        "pokemon_team": [
            # Lotad and Torchic if player has Treecko
            {
                "pokedex_id": 270,
                "pokemon_lvl": 13,
                "player_starter_dependency": 252,
            },
            {
                "pokedex_id": 255,
                "pokemon_lvl": 15,
                "player_starter_dependency": 252,
            },
            # Torkoal and Mudkip if player has Torchic
            {
                "pokedex_id": 324,
                "pokemon_lvl": 13,
                "player_starter_dependency": 255,
            },
            {
                "pokedex_id": 258,
                "pokemon_lvl": 15,
                "player_starter_dependency": 255,
            },
            # Wingull and Treecko if player has Mudkip
            {
                "pokedex_id": 278,
                "pokemon_lvl": 13,
                "player_starter_dependency": 258,
            },
            {
                "pokedex_id": 252,
                "pokemon_lvl": 15,
                "player_starter_dependency": 258,
            },
        ],
    },
    {
        "trainer_name": "rival3",
        "pokemon_team": [
            # Wingull, Lombre and Combusken if player has Treecko
            {
                "pokedex_id": 278,
                "pokemon_lvl": 18,
                "player_starter_dependency": 252,
            },
            {
                "pokedex_id": 271,
                "pokemon_lvl": 18,
                "player_starter_dependency": 252,
            },
            {
                "pokedex_id": 256,
                "pokemon_lvl": 20,
                "player_starter_dependency": 252,
            },
            # Lombre, Slugma and Marshtomp if player has Torchic
            {
                "pokedex_id": 271,
                "pokemon_lvl": 18,
                "player_starter_dependency": 255,
            },
            {
                "pokedex_id": 218,
                "pokemon_lvl": 18,
                "player_starter_dependency": 255,
            },
            {
                "pokedex_id": 259,
                "pokemon_lvl": 20,
                "player_starter_dependency": 255,
            },
            # Wingull, Slugma and Grovyle if player has Mudkip
            {
                "pokedex_id": 278,
                "pokemon_lvl": 18,
                "player_starter_dependency": 258,
            },
            {
                "pokedex_id": 218,
                "pokemon_lvl": 18,
                "player_starter_dependency": 258,
            },
            {
                "pokedex_id": 253,
                "pokemon_lvl": 20,
                "player_starter_dependency": 258,
            },
        ],
    },
    {
        "trainer_name": "rival4",
        "pokemon_team": [
            # Pelipper, Lombre and Combusken if player has Treecko
            {
                "pokedex_id": 279,
                "pokemon_lvl": 29,
                "player_starter_dependency": 252,
            },
            {
                "pokedex_id": 271,
                "pokemon_lvl": 29,
                "player_starter_dependency": 252,
            },
            {
                "pokedex_id": 256,
                "pokemon_lvl": 31,
                "player_starter_dependency": 252,
            },
            # Lombre, Slugma and Marshtomp if player has Torchic
            {
                "pokedex_id": 271,
                "pokemon_lvl": 29,
                "player_starter_dependency": 255,
            },
            {
                "pokedex_id": 218,
                "pokemon_lvl": 29,
                "player_starter_dependency": 255,
            },
            {
                "pokedex_id": 259,
                "pokemon_lvl": 31,
                "player_starter_dependency": 255,
            },
            # Slugma, Lombre and Grovyle if player has Mudkip
            {
                "pokedex_id": 218,
                "pokemon_lvl": 29,
                "player_starter_dependency": 258,
            },
            {
                "pokedex_id": 271,
                "pokemon_lvl": 29,
                "player_starter_dependency": 258,
            },
            {
                "pokedex_id": 253,
                "pokemon_lvl": 31,
                "player_starter_dependency": 258,
            },
        ],
    },
    {
        "trainer_name": "rival5",
        "pokemon_team": [
            # Tropius, Pelipper, Ludicolo and Combusken if player has Treecko
            {
                "pokedex_id": 357,
                "pokemon_lvl": 31,
                "player_starter_dependency": 252,
            },
            {
                "pokedex_id": 279,
                "pokemon_lvl": 32,
                "player_starter_dependency": 252,
            },
            {
                "pokedex_id": 272,
                "pokemon_lvl": 32,
                "player_starter_dependency": 252,
            },
            {
                "pokedex_id": 256,
                "pokemon_lvl": 34,
                "player_starter_dependency": 252,
            },
            # Tropius, Ludicolo, Slugma and Marshtomp if player has Torchic
            {
                "pokedex_id": 357,
                "pokemon_lvl": 31,
                "player_starter_dependency": 255,
            },
            {
                "pokedex_id": 272,
                "pokemon_lvl": 32,
                "player_starter_dependency": 255,
            },
            {
                "pokedex_id": 218,
                "pokemon_lvl": 32,
                "player_starter_dependency": 255,
            },
            {
                "pokedex_id": 259,
                "pokemon_lvl": 34,
                "player_starter_dependency": 255,
            },
            # Tropius, Slugma, Pelipper and Grovyle if player has Mudkip
            {
                "pokedex_id": 357,
                "pokemon_lvl": 31,
                "player_starter_dependency": 258,
            },
            {
                "pokedex_id": 218,
                "pokemon_lvl": 32,
                "player_starter_dependency": 258,
            },
            {
                "pokedex_id": 279,
                "pokemon_lvl": 32,
                "player_starter_dependency": 258,
            },
            {
                "pokedex_id": 253,
                "pokemon_lvl": 34,
                "player_starter_dependency": 258,
            },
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
    # Rival 1: Route 103
    "rival1": [
        252,  # Treecko
        255,  # Torchic
        258,  # Mudkip
    ],
    # 1: Roxanne (Rustboro Gym)
    "roxanne": [
        253,  # Grovyle
        254,  # Sceptile
        256,  # Combusken
        257,  # Blaziken
        259,  # Marshtomp
        260,  # Swampert
        261,  # Poochyena
        262,  # Mightyena
        263,  # Zigzagoon
        264,  # Linoone
        265,  # Wurmple
        266,  # Silcoon
        267,  # Cascoon
        268,  # Beautifly
        269,  # Dustox
        270,  # Lotad
        271,  # Lombre
        273,  # Seedot
        274,  # Nuzleaf
        276,  # Taillow
        277,  # Swellow
        278,  # Wingull
        279,  # Pelipper
        280,  # Ralts
        281,  # Ralts
        282,  # Gardevoir
        285,  # Shroomish
        286,  # Breloom
        287,  # Slakoth
        288,  # Vigoroth
        289,  # Slaking
        290,  # Nincada
        291,  # Ninjask
        292,  # Shedinja
        293,  # Whismur
        294,  # Loudred
        295,  # Exploud
        300,  # Skitty
        63,  # Abra
        64,  # Kadabra
        183,  # Marill
        184,  # Azumarill
    ],
    # Rival 2: Route 110
    "rival2": [
        74,  # Geodude
        75,  # Graveler
        296,  # Makuhita
        297,  # Hariyama
        41,  # Zubat
        42,  # Golbat
        169,  # Crobat
        302,  # Sableye
        304,  # Aron
        305,  # Lairon
        306,  # Aggron
        129,  # Magikarp
        130,  # Gyarados
        72,  # Tentacool
        73,  # Tentacruel
        118,  # Goldeen
        119,  # Seaking
    ],
    # 2: Brawly (Dewford Gym)
    "brawly": [],
    # 3: Wattson (Mauville Gym)
    "wattson": [
        311,  # Plusle
        312,  # Minun
        309,  # Electrike
        310,  # Manectric
        43,  # Oddish
        44,  # Gloom
        316,  # Gulpin
        317,  # Swalot
        313,  # Volbeat
        314,  # Illumise
    ],
    # 4: Flannery (Lavaridge Gym)
    "flannery": [
        299,  # Nosepass
        322,  # Numel
        323,  # Camerupt
        324,  # Torkoal
        66,  # Machop
        67,  # Machoke
        88,  # Grimer
        89,  # Muk
        109,  # Koffing
        110,  # Weezing
        218,  # Slugma
        219,  # Magcargo
        327,  # Spinda
        227,  # Skarmory
        333,  # Swablu
        334,  # Altaria
        336,  # Seviper
        325,  # Spoink
        326,  # Grumpig
        338,  # Solrock
        360,  # Wynaut
        202,  # Wobbuffet
    ],
    # 5: Norman (Petalburg Gym)
    "norman": [
        38,  # Ninetales
        40,  # Wigglytuff
        301,  # Delcatty
        331,  # Cacnea
        332,  # Cacturne
        27,  # Sandshrew
        28,  # Sandslash
        343,  # Baltoy
        344,  # Claydol
        328,  # Trapinch
        329,  # Vibrava
        330,  # Flygon
        347,  # Anorith
        348,  # Armaldo (Claw Fossil)
        298,  # Azurill
    ],
    # Rival 3: Route 119
    "rival3": [
        100,  # Voltorb
        101,  # Electrode
        81,  # Magnemite
        82,  # Magneton
        174,  # Igglybuff
        39,  # Jigglypuff
        172,  # Pichu
        25,  # Pikachu
        26,  # Raichu
        84,  # Doduo
        85,  # Dodrio
        177,  # Natu
        178,  # Xatu
        203,  # Girafarig
        214,  # Heracross
        127,  # Pinsir
        111,  # Rhyhorn
        112,  # Rhydon
        231,  # Phanpy
        232,  # Donphan
        54,  # Psyduck
        55,  # Golduck
        318,  # Carvanha
        319,  # Sharpedo
        320,  # Wailmer
        321,  # Wailord
        339,  # Barboach
        340,  # Whiscash
        341,  # Corphish
        342,  # Crawdaunt
        349,  # Feebas
        350,  # Milotic
        351,  # Castform
        357,  # Tropius
        353,  # Shuppet
        354,  # Banette
        355,  # Duskull
        356,  # Dusclops
    ],
    # 6: Winona (Fortree Gym)
    "winona": [
        45,  # Vileplume
        275,  # Shiftry
        352,  # Kecleon
        358,  # Chimecho
        37,  # Vulpix
        359,  # Absol
    ],
    # Rival 4: Lilycove City
    "rival4": [],
    # 7: Tate and Liza (Mossdeep Gym)
    "tate and liza": [
        370,  # Luvdisc
        222,  # Corsola
        120,  # Staryu
        116,  # Horsea
        117,  # Seadra
        363,  # Spheal
        364,  # Sealeo
        365,  # Walrein
        361,  # Snorunt
        362,  # Glalie
    ],
    # Rival 5: Route 120
    "rival5": [
        272,  # Ludicolo
        121,  # Starmie
        182,  # Bellossom
    ],
    # 8: Juan (Sootopolis Gym)
    "juan": [
        366,  # Clamperl
        369,  # Relicanth
        170,  # Chinchou
        171,  # Lanturn
        377,  # Regirock
        378,  # Regice
        379,  # Registeel
        384,  # Rayquaza
    ],
    # Elite Four
    "elite four": [
        345,  # Lileep
        346,  # Cradily
        303,  # Mawile
        371,  # Bagon
        372,  # Shelgon
        373,  # Salamence
    ],
    "wallace": [
        380,  # Latias
        381,  # Latios
        382,  # Kyogre
        383,  # Groudon
        374,  # Beldum
        375,  # Metang
        376,  # Metagross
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
