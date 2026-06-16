# src/trainer_service.py
import logging
import pandas as pd
from pathlib import Path

# from src.exploratory_analysis import PokemonExploratoryAnalyzer
from src.data_collection import PokemonDataScraper
from src.data_cleaning import PokemonDataCleaner
from src.feature_engineering import PokemonFeatureEngineer
from src import schemas

logging.basicConfig(level=logging.DEBUG)
log: logging.Logger = logging.getLogger(__name__)


def get_trainer_team_details(
    trainer_name: str,
    trainer_teams_list: list,
    pokemon_df: pd.DataFrame,
    custom_team_ids: list[int] | None = None,
) -> pd.DataFrame:
    target_name = str(trainer_name).strip().lower()

    if target_name == "custom":
        if not custom_team_ids:
            log.error(
                "Trainer name set to 'custom' but no custom_team_ids list was provided."
            )
            raise ValueError(
                "A list of Pokedex IDs must be supplied when requesting a 'custom' team."
            )

        custom_blueprint = [{"pokedex_id": int(pid)} for pid in custom_team_ids]
        team_blueprint_df = pd.DataFrame(custom_blueprint)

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

        team_blueprint_df = pd.DataFrame(trainer_data["pokemon_team"])

    result_df = pd.merge(
        team_blueprint_df,
        pokemon_df,
        left_on="pokedex_id",
        right_on="pokedex_number",
        how="inner",
    )

    # Keep operational indices neatly at the front line
    front_cols = ["pokedex_id", "pokemon_lvl", "held_item"]
    front_cols = [col for col in front_cols if col in result_df.columns]
    other_cols = [col for col in result_df.columns if col not in front_cols]

    return result_df[front_cols + other_cols]


def run_team_generation_pipeline(
    starter_id: int, encounter_id: str, custom: list[int] | None = None
) -> dict:
    raw_pokemon_path = Path("dataset/pokemon.csv")

    # Step 1: Collecting Data - TODO move to offline code
    log.info("Collecting data")
    scraper = PokemonDataScraper()
    trainers_raw = scraper.scrape_trainers()
    items_table, berries_table = scraper.scrape_items_and_berries()
    abilities_raw = scraper.scrape_abilities()[0]

    # Step 2: Data Cleaning & Preprocessing
    log.info("Data cleaning")
    cleaner = PokemonDataCleaner(raw_pokemon_path)
    pokemon_df = cleaner.clean_pokemon_base_dataset()
    trainers_data = cleaner.clean_trainers_and_held_items(trainers_raw)
    items_df = cleaner.clean_items(items_table)
    berries_df = cleaner.clean_berries(berries_table)
    abilities_df = cleaner.clean_abilities(abilities_raw)
    pokemon_df = cleaner.filter_generation_abilities(pokemon_df, abilities_df)
    available_pokemon_df = cleaner.filter_by_encounter(
        pokemon_df=pokemon_df, encounter_id=encounter_id, starter_id=starter_id
    )
    opponent_team_df = get_trainer_team_details(
        encounter_id, trainers_data, pokemon_df, custom
    )

    log.info(f"Battling '{encounter_id}' with: {opponent_team_df}")

    cleaner.save_cleaned_datasets(
        pokemon_df, items_df, berries_df, abilities_df
    )  # TODO - remove

    # Step 3: Feature Engineering
    log.info("Feature engineering")
    engineer = PokemonFeatureEngineer(abilities_df, items_df, berries_df)
    ability_feat, item_feat, berry_feat = engineer.build_text_features()
    type_feat = engineer.encode_pokemon_types(pokemon_df)

    type_feat.to_csv("output/features_pokemon_types.csv")  # TODO - remove

    # TODO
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
