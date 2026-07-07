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

FULLY_EVOLVED_IDS = [
    26,  # Raichu (Pichu -> Pikachu)
    28,  # Sandslash (Sandshrew)
    38,  # Ninetales (Vulpix)
    40,  # Wigglytuff (Igglybuff -> Jigglypuff)
    45,  # Vileplume (Branch  Oddish -> Gloom)
    53,  # Persian (Meowth)
    55,  # Golduck (Psyduck)
    65,  # Alakazam (Abra -> Kadabra)
    68,  # Machamp (Machop -> Machoke)
    73,  # Tentacruel (Tentacool)
    76,  # Golem (Geodude -> Graveler)
    85,  # Dodrio (Doduo)
    89,  # Muk (Grimer)
    101,  # Electrode (Voltorb)
    110,  # Weezing (Koffing)
    119,  # Seaking (Goldeen)
    121,  # Starmie (Staryu)
    127,  # Pinsir (Single-stage)
    130,  # Gyarados (Magikarp)
    169,  # Crobat (Zubat -> Golbat)
    171,  # Lanturn (Chinchou)
    178,  # Xatu (Natu)
    182,  # Bellossom (Branch  Oddish -> Gloom)
    184,  # Azumarill (Azurill -> Marill)
    202,  # Wobbuffet (Single-stage)
    203,  # Girafarig (Single-stage)
    214,  # Heracross (Single-stage)
    219,  # Magcargo (Slugma)
    222,  # Corsola (Single-stage)
    227,  # Skarmory (Single-stage)
    230,  # Kingdra (Horsea -> Seadra)
    232,  # Donphan (Phanpy)
    254,  # Sceptile (Treecko -> Grovyle)
    257,  # Blaziken (Torchic -> Combusken)
    260,  # Swampert (Mudkip -> Marshtomp)
    262,  # Mightyena (Poochyena)
    264,  # Linoone (Zigzagoon)
    267,  # Beautifly (Branch  Wurmple -> Silcoon)
    269,  # Dustox (Branch  Wurmple -> Cascoon)
    272,  # Ludicolo (Lotad -> Lombre)
    275,  # Shiftry (Seedot -> Nuzleaf)
    277,  # Swellow (Taillow)
    279,  # Pelipper (Wingull)
    282,  # Gardevoir (Ralts -> Kirlia)
    284,  # Masquerain (Surskit)
    286,  # Breloom (Shroomish)
    289,  # Slaking (Slakoth -> Vigoroth)
    291,  # Ninjask (Nincada)
    292,  # Shedinja ( Nincada)
    295,  # Exploud (Whismur -> Loudred)
    297,  # Hariyama (Makuhita)
    301,  # Delcatty (Skitty)
    306,  # Aggron (Aron -> Lairon)
    308,  # Medicham (Meditite)
    310,  # Manectric (Electrike)
    311,  # Plusle (Single-stage)
    312,  # Minun (Single-stage)
    313,  # Volbeat (Single-stage)
    314,  # Illumise (Single-stage)
    315,  # Roselia (Final in Gen 3, gets Roserade in Gen 4)
    317,  # Swalot (Gulpin)
    319,  # Sharpedo (Carvanha)
    321,  # Wailord (Wailmer)
    323,  # Camerupt (Numel)
    324,  # Torkoal (Single-stage)
    326,  # Grumpig (Spoink)
    327,  # Spinda (Single-stage)
    330,  # Flygon (Trapinch -> Vibrava)
    332,  # Cacturne (Cacnea)
    334,  # Altaria (Swablu)
    335,  # Zangoose (Single-stage)
    336,  # Seviper (Single-stage)
    337,  # Lunatone (Single-stage)
    338,  # Solrock (Single-stage)
    340,  # Whiscash (Barboach)
    342,  # Crawdaunt (Corphish)
    344,  # Claydol (Baltoy)
    346,  # Cradily (Lileep)
    348,  # Armaldo (Anorith)
    350,  # Milotic (Feebas)
    351,  # Castform (Single-stage)
    352,  # Kecleon (Single-stage)
    354,  # Banette (Shuppet)
    357,  # Tropius (Single-stage)
    358,  # Chimecho (Chingling)
    359,  # Absol (Single-stage)
    362,  # Glalie (Snorunt)
    365,  # Walrein (Spheal -> Sealeo)
    367,  # Huntail (Branch  Clamperl)
    368,  # Gorebyss (Branch  Clamperl)
    369,  # Relicanth (Single-stage)
    370,  # Luvdisc (Single-stage)
    373,  # Salamence (Bagon -> Shelgon)
    376,  # Metagross (Beldum -> Metang)
    377,  # Regirock (Legendary)
    378,  # Regice (Legendary)
    379,  # Registeel (Legendary)
    380,  # Latias (Legendary)
    381,  # Latios (Legendary)
    382,  # Kyogre (Legendary)
    383,  # Groudon (Legendary)
    384,  # Rayquaza (Legendary)
    385,  # Jirachi (Mythical)
    386,  # Deoxys (Mythical)
]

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
