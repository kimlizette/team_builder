import logging
import pandas as pd

from src import helper, constants

logging.basicConfig(level=logging.INFO)
log: logging.Logger = logging.getLogger(__name__)


def get_trainer_team_details(
    trainer_name: str,
    trainer_teams_list: list,
    pokemon_df: pd.DataFrame,
    custom_team_ids: list[int] | None = None,
) -> pd.DataFrame:
    target_name = str(trainer_name).strip().lower()

    # 1. Parse and isolate the raw team array list based on the path flag
    if target_name == "custom":
        if not custom_team_ids:
            log.error(
                "Trainer name set to 'custom' but no custom_team_ids list was provided."
            )
            raise ValueError(
                "A list of Pokedex IDs must be supplied when requesting a 'custom' team."
            )

        # Build blueprint to match format: [{"pokedex_id": 74}, {"pokedex_id": 74}]
        pokemon_team_list = [{"pokedex_id": int(pid)} for pid in custom_team_ids]
    else:
        trainer_data = None
        for item in trainer_teams_list:
            if item.get("trainer_name", "").strip().lower() == target_name:
                trainer_data = item
                break

        if not trainer_data:
            log.error(f"Failed to find trainer profile for: '{trainer_name}'")
            raise ValueError(
                f"Trainer '{trainer_name}' could not be discovered inside the database."
            )

        pokemon_team_list = trainer_data["pokemon_team"]

    # 2. FIX FOR DUPLICATES: Map stats row-by-row explicitly
    # Ensure pokemon_df is indexed by pokedex_number for high-speed tracking lookups
    indexed_pokemon = (
        pokemon_df.set_index("pokedex_number", drop=False)
        if "pokedex_number" in pokemon_df.columns
        else pokemon_df
    )

    team_rows = []
    for slot in pokemon_team_list:
        pid = slot.get("pokedex_id")

        if pid not in indexed_pokemon.index:
            log.warning(
                f"Pokedex ID {pid} not found in master pokemon database. Skipping slot."
            )
            continue

        # Extract a completely fresh copy of the master stats for this single slot row
        pokemon_stats = indexed_pokemon.loc[pid].copy()

        # Convert Series to dict if it pulled a single row cleanly
        if isinstance(pokemon_stats, pd.DataFrame):
            # Fallback if your master dataframe has duplicate rows for the same pokedex number
            pokemon_stats = pokemon_stats.iloc[0]

        row_dict = pokemon_stats.to_dict()

        # Merge the structural blueprint specifications (level, held items) directly into the row dict
        row_dict.update(slot)
        team_rows.append(row_dict)

    # 3. Create the final dynamic DataFrame from our explicit rows array
    result_df = pd.DataFrame(team_rows)

    # Keep operational columns neatly at the front line
    front_cols = ["pokedex_id", "pokemon_lvl", "held_item"]
    front_cols = [col for col in front_cols if col in result_df.columns]
    other_cols = [col for col in result_df.columns if col not in front_cols]

    return result_df[front_cols + other_cols]


def filter_by_encounter(
    pokemon_df: pd.DataFrame, encounter_id: str | None, starter_id: int | None
) -> pd.DataFrame:
    if not encounter_id:
        log.info(
            "No specific encounter provided. Defaulting to full pool milestone context."
        )
        filtered_df = pokemon_df.copy()
    else:
        encounter_key = encounter_id.strip().lower()

        if encounter_key not in constants.CATCHABLE_MILESTONES:
            log.warning(
                f"Encounter '{encounter_key}' not found in config mapping keys. Using full milestone pool."
            )
            filtered_df = pokemon_df.copy()
        else:
            allowed_ids = constants.CATCHABLE_MILESTONES[encounter_key]
            filtered_df = pokemon_df[
                pokemon_df["pokedex_number"].isin(allowed_ids)
            ].copy()

    if starter_id in constants.STARTERS:
        all_starter_groups = constants.STARTERS.keys()
        omitted_ids = []

        for s_key in all_starter_groups:
            if s_key != starter_id:
                # Collect the unselected starter tracks to throw them out
                omitted_ids.extend(constants.STARTERS[s_key])

        filtered_df = filtered_df[
            ~filtered_df["pokedex_number"].isin(omitted_ids)
        ].copy()
        log.info(
            f"Isolated starter family '{starter_id}'. Dropped unselected lines: {omitted_ids}"
        )

    log.info(f"Final filtered candidate pool contains {len(filtered_df)} records.")
    return filtered_df


def run_team_generation_pipeline(
    starter_id: int, encounter_id: str, custom: list[int] | None = None
) -> dict:
    pokemon_df = helper.csv_to_df("pokemon_clean")
    trainers_data = helper.json_to_dict("trainers_clean")
    available_pokemon_df = filter_by_encounter(pokemon_df, encounter_id, starter_id)
    opponent_team_df = get_trainer_team_details(
        encounter_id, trainers_data, pokemon_df, custom
    )

    log.info(f"Battling '{encounter_id}' with: {opponent_team_df}")

    log.info("Creating counter team")

    # Response Mock
    mock_response = {
        "teams": [
            {
                "name": "Most Optimal",
                "team": [
                    {
                        "name": "Blaziken",
                        "type": ["Fire", "Fighting"],
                        "pokedexId": "257",
                    },
                    {
                        "name": "Swampert",
                        "type": ["Water", "Ground"],
                        "pokedexId": "260",
                    },
                    {"name": "Gardevoir", "type": ["Psychic"], "pokedexId": "282"},
                    {
                        "name": "Salamence",
                        "type": ["Dragon", "Flying"],
                        "pokedexId": "373",
                    },
                    {
                        "name": "Metagross",
                        "type": ["Steel", "Psychic"],
                        "pokedexId": "376",
                    },
                    {"name": "Aggron", "type": ["Steel", "Rock"], "pokedexId": "306"},
                ],
            },
            {
                "name": "2nd Best Option",
                "team": [
                    {"name": "Sceptile", "type": ["Grass"], "pokedexId": "254"},
                    {
                        "name": "Flygon",
                        "type": ["Ground", "Dragon"],
                        "pokedexId": "330",
                    },
                    {"name": "Milotic", "type": ["Water"], "pokedexId": "350"},
                    {
                        "name": "Breloom",
                        "type": ["Grass", "Fighting"],
                        "pokedexId": "286",
                    },
                    {"name": "Manectric", "type": ["Electric"], "pokedexId": "310"},
                    {
                        "name": "Camerupt",
                        "type": ["Fire", "Ground"],
                        "pokedexId": "323",
                    },
                ],
            },
            {
                "name": "3rd Best Option",
                "team": [
                    {
                        "name": "Swellow",
                        "type": ["Normal", "Flying"],
                        "pokedexId": "277",
                    },
                    {"name": "Hariyama", "type": ["Fighting"], "pokedexId": "297"},
                    {
                        "name": "Ludicolo",
                        "type": ["Water", "Grass"],
                        "pokedexId": "272",
                    },
                    {"name": "Absol", "type": ["Dark"], "pokedexId": "359"},
                    {
                        "name": "Claydol",
                        "type": ["Ground", "Psychic"],
                        "pokedexId": "344",
                    },
                    {"name": "Walrein", "type": ["Ice", "Water"], "pokedexId": "365"},
                ],
            },
        ],
        "items": [
            "Leftovers",
            "Choice Band",
            "Lum Berry",
            "Focus Band",
            "Scope Lens",
            "Shell Bell",
        ],
        "berries": [
            "Sitrus Berry",
            "Oran Berry",
            "Chesto Berry",
            "Pecha Berry",
            "Rawst Berry",
            "Lum Berry",
        ],
        "tips": [
            f"Your starter {starter_id} provides a strong foundation for your team.",
            f"Against {encounter_id}, focus on type advantages and coverage moves.",
            "Make sure to have a balanced team with good type coverage.",
            "Keep your Pokemon at appropriate levels for the encounter.",
            "Stock up on healing items before major battles.",
            "Consider teaching HM moves to Pokemon not in your main team.",
        ],
    }
    return mock_response
