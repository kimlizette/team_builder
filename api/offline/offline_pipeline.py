# python -m offline.offline_pipeline --sanity-check[optional]
import argparse
import logging

from offline.sanity_check import PipelineSanityChecker
from offline.synthetic_data import PokemonMatchupGenerator
from offline.train_nn import PokemonNNTrainer
from src.data_cleaning import PokemonDataCleaner
from src.data_collection import PokemonDataScraper
from src.exploratory_analysis import PokemonExploratoryAnalyzer
from src.feature_engineering import PokemonFeatureEngineer

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)


def run_offline() -> None:
    """
    Offine pipeline for Pokémon Emerald Line Matching.
    This function orchestrates the entire data collection, cleaning, feature engineering, and model training process.
    It can be run in a sanity check mode to quickly validate the pipeline without rebuilding all datasets.
    """
    parser = argparse.ArgumentParser(
        description="Pokémon Emerald Line Matching Offline"
    )
    parser.add_argument(
        "--sanity-check",
        action="store_true",
        help="Skips rebuilding everything and quickly evaluates",
    )
    args = parser.parse_args()

    if args.sanity_check:
        log.info("Running Sanity Check")
        checker = PipelineSanityChecker()
        checker.run_validation()
        return

    # Step 1: Collecting Data
    log.info("Collecting data")
    scraper = PokemonDataScraper()
    trainers_raw = scraper.scrape_trainers()
    items_raw, berries_raw = scraper.scrape_items_and_berries()
    abilities_raw = scraper.scrape_abilities()
    moves_raw = scraper.scrape_moves()

    # Step 2: Data Cleaning & Preprocessing
    log.info("Data cleaning")
    cleaner = PokemonDataCleaner("pokemon")
    trainers_data = cleaner.clean_trainers_and_held_items(trainers_raw)
    items_df = cleaner.clean_items(items_raw)
    berries_df = cleaner.clean_berries(berries_raw)
    abilities_df = cleaner.clean_abilities(abilities_raw)
    moves_df = cleaner.clean_moves(moves_raw)
    pokemon_df = cleaner.clean_pokemon(abilities_df, moves_df)

    cleaner.save_cleaned_datasets(
        pokemon_df,
        items_df,
        berries_df,
        abilities_df,
        moves_df,
        trainers_data,
    )

    # Step 3: EDA
    log.info("EDA")
    eda = PokemonExploratoryAnalyzer()
    eda.plot_type_distribution(pokemon_df)
    eda.plot_stat_correlations(pokemon_df)
    eda.generate_description_wordcloud(items_df, "Items")
    eda.generate_description_wordcloud(berries_df, "Berries")
    eda.generate_description_wordcloud(abilities_df, "Abilities")
    eda.generate_description_wordcloud(moves_df, "Moves", "effect")

    # Step 4: Feature Engineering
    log.info("Feature engineering")
    engineer = PokemonFeatureEngineer(abilities_df, moves_df, items_df, berries_df)
    ability_vect, move_vect, item_vect, berry_vect = engineer.build_text_features()
    types_encoded = engineer.encode_pokemon_types(pokemon_df)

    engineer.save_engineered_datasets(
        ability_vect, move_vect, item_vect, berry_vect, types_encoded, pokemon_df
    )

    # Step 5: Run Synthetic Generation
    log.info("Generating synthetic matchup datasets")
    generator = PokemonMatchupGenerator()
    generator.generate_dataset(
        master_file="master",
        num_samples=100000,
    )

    # Step 6. Train Neural Network
    log.info("Training Neural Network")
    trainer = PokemonNNTrainer()
    X_train, X_val, y_train, y_val = trainer.load_and_preprocess_data()
    trainer.train(X_train, X_val, y_train, y_val, epochs=40, batch_size=128)
    trainer.plot_learning_curves()

    log.info("Offline pipeline fully executed.")


if __name__ == "__main__":
    run_offline()
