# python -m offline.offline_pipeline
import logging
import time

from offline.data_cleaning import DataCleaner
from offline.data_collection import PokemonDataScraper
from offline.exploratory_analysis import PokemonExploratoryAnalyzer
from offline.synthetic_data import PokemonMatchupGenerator
from offline.train_nn import PokemonNNTrainer
from src.feature_engineering import PokemonFeatureEngineer

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)


def format_duration(seconds: float) -> str:
    """Formats duration into human-readable minutes and seconds."""
    if seconds < 60:
        return f"{seconds:.2f}s"
    minutes = int(seconds // 60)
    rem_seconds = seconds % 60
    return f"{minutes}m {rem_seconds:.2f}s"


def run_offline() -> None:
    """
    Offline pipeline for Pokémon Emerald Line Matching.
    Orchestrates data collection, cleaning, feature engineering,
    synthetic matchup generation, and NN model training.
    """
    pipeline_start = time.perf_counter()
    step_timings = []

    # Helper function to measure execution time per step
    def execute_step(step_name: str, step_func):
        log.info(f"--- Starting: {step_name} ---")
        start_time = time.perf_counter()
        result = step_func()
        elapsed = time.perf_counter() - start_time
        log.info(f"--- Completed: {step_name} in {format_duration(elapsed)} ---")
        step_timings.append((step_name, elapsed))
        return result

    # Step 1: Collecting Data
    def step1():
        scraper = PokemonDataScraper()
        trainers_raw = scraper.scrape_trainers()
        items_raw, berries_raw = scraper.scrape_assets()
        moves_raw = scraper.scrape_moves()
        return trainers_raw, items_raw, berries_raw, moves_raw

    trainers_raw, items_raw, berries_raw, moves_raw = execute_step(
        "Step 1: Scraping Data", step1
    )

    # Step 2: Data Cleaning & Preprocessing
    def step2():
        cleaner = DataCleaner("pokemon")
        return cleaner.run(trainers_raw, items_raw, berries_raw, moves_raw)

    pokemon_df, items_df, berries_df, moves_df, trainers_data = execute_step(
        "Step 2: Data Cleaning", step2
    )

    # Step 3: EDA
    def step3():
        eda = PokemonExploratoryAnalyzer()
        eda.generate_all_reports(
            pokemon_df, items_df, berries_df, moves_df, trainers_data
        )

    execute_step("Step 3: Exploratory Data Analysis (EDA)", step3)

    # Step 4: Feature Engineering
    def step4():
        engineer = PokemonFeatureEngineer(moves_df, items_df, berries_df)
        move_vect, item_vect, berry_vect = engineer.build_text_features()
        types_encoded = engineer.encode_pokemon_types(pokemon_df)
        engineer.save_engineered_datasets(
            move_vect, item_vect, berry_vect, types_encoded, pokemon_df
        )

    execute_step("Step 4: Feature Engineering", step4)

    # Step 5: Run Synthetic Generation
    def step5():
        generator = PokemonMatchupGenerator()
        generator.generate_dataset(
            master_file="master",
            num_samples=100000,
        )

    execute_step("Step 5: Synthetic Matchup Generation (100k)", step5)

    # Step 6: Train Neural Network
    def step6():
        trainer = PokemonNNTrainer()
        X_train, X_val, y_train, y_val = trainer.load_and_preprocess_data()
        trainer.train(X_train, X_val, y_train, y_val, epochs=40, batch_size=128)

    execute_step("Step 6: Neural Network Training (40 Epochs)", step6)

    total_pipeline_time = time.perf_counter() - pipeline_start

    # Print Summary Table
    print("\n" + "=" * 65)
    print("           OFFLINE PIPELINE EXECUTION BENCHMARK            ")
    print("=" * 65)

    summary_data = []
    for step_name, elapsed in step_timings:
        pct = (elapsed / total_pipeline_time) * 100
        summary_data.append([step_name, format_duration(elapsed), f"{pct:.1f}%"])

    summary_data.append(
        ["TOTAL PIPELINE TIME", format_duration(total_pipeline_time), "100.0%"]
    )

    try:
        from tabulate import tabulate

        print(
            tabulate(
                summary_data,
                headers=["Pipeline Stage", "Duration", "% of Total"],
                tablefmt="fancy_grid",
            )
        )
    except ImportError:
        # Fallback print format if tabulate is not installed
        print(f"{'Pipeline Stage':<42} | {'Duration':<12} | {'% Total':<8}")
        print("-" * 65)
        for row in summary_data:
            print(f"{row[0]:<42} | {row[1]:<12} | {row[2]:<8}")
    print("=" * 65 + "\n")

    log.info("Offline pipeline fully executed.")


if __name__ == "__main__":
    run_offline()
