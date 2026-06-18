STATS_COLS = ["hp", "attack", "defense", "sp_attack", "sp_defense", "speed"]
TYPE_COLS = [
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
GEN3_FILTER: list[int] = [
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
    52,  # Meowth
    53,  # Persian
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

# New pokemon_df column order
NEW_COLUMN_ORDER: list[str] = [
    "pokedex_number",
    "name",
    "type1",
    "type2",
    "hp",
    "speed",
    "attack",
    "defense",
    "sp_attack",
    "sp_defense",
    "abilities",
    "against_bug",
    "against_dark",
    "against_dragon",
    "against_electric",
    "against_fight",
    "against_fire",
    "against_flying",
    "against_ghost",
    "against_grass",
    "against_ground",
    "against_ice",
    "against_normal",
    "against_poison",
    "against_psychic",
    "against_rock",
    "against_steel",
    "against_water",
    "obtainable",
]

for index, milestone in enumerate(BOSS_CHRON_ORDER):
    if index > 0:
        previous_milestone = BOSS_CHRON_ORDER[index - 1]
        CATCHABLE_MILESTONES[milestone] = list(
            set(
                CATCHABLE_MILESTONES[milestone]
                + CATCHABLE_MILESTONES[previous_milestone]
            )
        )
