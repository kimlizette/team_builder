import logging
from pathlib import Path
from typing import List
import pandas as pd

# Import your existing pipeline architecture classes
from src.exploratory_analysis import PokemonExploratoryAnalyzer
from src.data_collection import PokemonDataScraper
from src.data_cleaning import PokemonDataCleaner
from src.feature_engineering import PokemonFeatureEngineer
from src import poke_service

logging.basicConfig(level=logging.DEBUG)
log: logging.Logger = logging.getLogger(__name__)


def main():

    encounter_id = "Roxanne".lower()
    starter_id = 252
    log.debug("Starting Pokémon Emerald Team Builder")

    # Data validation - ensure the raw Pokemon dataset exists
    raw_pokemon_path: Path = Path("dataset/pokemon.csv")

    # Data Collection / Web Scraping
    log.info("Collecting online data via web scraping")
    scraper = PokemonDataScraper()
    trainers_raw = scraper.scrape_trainers()
    # items_table, berries_table = scraper.scrape_items_and_berries()
    abilities_raw = scraper.scrape_abilities()[0]

    # Data Cleaning
    log.info("Cleaning data and applying transformations")
    cleaner = PokemonDataCleaner(raw_pokemon_path)
    pokemon_df = cleaner.clean_pokemon_base_dataset()
    trainers_data = cleaner.clean_trainers_and_held_items(trainers_raw)
    print(trainers_data)
    # items_df = cleaner.clean_items(items_table)
    # berries_df = cleaner.clean_berries(berries_table)
    abilities_df = cleaner.clean_abilities(abilities_raw)
    pokemon_df = cleaner.filter_generation_abilities(pokemon_df, abilities_df)

    available_pokemon_df = cleaner.filter_by_encounter(
        pokemon_df, encounter_id, starter_id
    )
    available_pokemon_df.to_csv("equis.csv")

    opponent_team_df = poke_service.get_trainer_team_details(
        encounter_id, trainers_data, pokemon_df
    )
    opponent_names: list[str] = opponent_team_df["name"].tolist()
    log.info(f"Battling '{encounter_id.capitalize()}' with: {opponent_names}")

    # Save the polished sheets to disk TODO - remove
    # cleaner.save_cleaned_datasets(pokemon_df, items_df, berries_df, abilities_df)
    # log.info("-- Clean datasets saved as CSV files.")

    # EDA
    # eda_manager = PokemonExploratoryAnalyzer()
    # eda_manager.plot_type_distribution(pokemon_df)
    # eda_manager.plot_stat_correlations(pokemon_df)
    # eda_manager.generate_description_wordcloud(abilities_df, title_context="Abilities")
    # eda_manager.generate_description_wordcloud(items_df, title_context="Items")
    # eda_manager.generate_description_wordcloud(berries_df, title_context="Berries")

    # Feature Engineering
    # log.info("Vectorising text features")
    # engineer = PokemonFeatureEngineer(abilities_df, items_df, berries_df)
    # ability_feat, item_feat, berry_feat = engineer.build_text_features()
    # type_feat = engineer.encode_pokemon_types(pokemon_df)
    # type_feat.to_csv("features_pokemon_types.csv")  # TODO - remove


if __name__ == "__main__":
    main()
