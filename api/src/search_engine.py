from tqdm import tqdm
import logging
import numpy as np
import pandas as pd
from src import constants
import random


logging.basicConfig(level=logging.INFO)
log: logging.Logger = logging.getLogger(__name__)


class PokemonGeneticOptimizer:
    def __init__(self, model, scaler, master_df: pd.DataFrame):
        self.model = model
        self.scaler = scaler
        self.master_df = (
            master_df.set_index("pokedex_number", drop=False)
            if "pokedex_number" in master_df.columns
            else master_df
        )
        self._matchup_cache = {}

    def run_genetic_algorithm(
        self,
        available_pool: list[int],
        enemy_team_ids: list[int],
        locked_starter_id: int,
        generations: int = 15,
        pop_size: int = 30,
    ) -> list[list[int]]:
        missing_matchup_rows = []
        missing_matchup_keys = []

        for my_id in available_pool:
            if my_id not in self.master_df.index:
                continue
            my_pokemon = self.master_df.loc[my_id]
            my_stats = self.scaler.transform(
                [my_pokemon[constants.STATS_COLS].values.astype(float)]
            )[0]
            my_types = my_pokemon[constants.TYPE_COLS].values.astype(float)

            for enemy_id in enemy_team_ids:
                if enemy_id not in self.master_df.index:
                    continue

                cache_key = (int(my_id), int(enemy_id))
                if cache_key in self._matchup_cache:
                    continue

                enemy_pokemon = self.master_df.loc[enemy_id]
                enemy_stats = self.scaler.transform(
                    [enemy_pokemon[constants.STATS_COLS].values.astype(float)]
                )[0]
                enemy_types = enemy_pokemon[constants.TYPE_COLS].values.astype(float)

                # Flatten 46-feature neural network row
                row = np.concatenate([my_stats, my_types, enemy_stats, enemy_types])
                missing_matchup_rows.append(row)
                missing_matchup_keys.append(cache_key)

        # Batch-predict only the new/unseen combinations
        if missing_matchup_rows:
            log.info(f"Computing {len(missing_matchup_rows)} new 1v1 vectors")
            X_missing = np.array(missing_matchup_rows)
            predictions = self.model.predict(X_missing, verbose=0).flatten()

            for key, score in zip(missing_matchup_keys, predictions):
                self._matchup_cache[key] = float(score)
        else:
            log.info("All 1v1 combinations are pre-computed in memory")

        population = []

        for _ in range(pop_size):
            if locked_starter_id in available_pool and np.random.rand() < 0.5:
                team = [locked_starter_id] + list(
                    np.random.choice(
                        available_pool,
                        5,
                        replace=True if len(available_pool) < 5 else False,
                    )
                )
            else:
                team = list(
                    np.random.choice(
                        available_pool,
                        6,
                        replace=True if len(available_pool) < 6 else False,
                    )
                )

            population.append([int(pid) for pid in team])

        for gen in tqdm(range(generations), desc="✨ Evolving Teams", unit="gen"):
            scores = []
            for team in population:
                team_fitness = 0.0
                for my_id in team:
                    for enemy_id in enemy_team_ids:
                        cache_key = (int(my_id), int(enemy_id))
                        team_fitness += self._matchup_cache.get(cache_key, 0.0)
                scores.append(team_fitness)

            # Rank candidates based on scores (highest fitness values to the front)
            ranked_indices = np.argsort(scores)[::-1]
            population = [population[i] for i in ranked_indices]

            # Slice and preserve elite high-performers block
            elite_count = max(2, int(pop_size * 0.2))
            next_gen = population[:elite_count]

            # Breeding, selection, and crossover mechanics
            while len(next_gen) < pop_size:
                elite_pool = population[:elite_count]

                if len(elite_pool) >= 2:
                    p1, p2 = random.sample(elite_pool, 2)
                elif len(population) >= 2:
                    p1, p2 = random.sample(population, 2)
                else:
                    p1, p2 = population[0], population[0]

                child = list(set(p1[:3] + p2[3:]))[:6]

                while len(child) < 6:
                    rand_pkmn = int(np.random.choice(available_pool))
                    if rand_pkmn not in child:
                        child.append(rand_pkmn)

                if np.random.rand() < 0.1:
                    # Allow mutations across any of the 6 slots (range 0 to 5)
                    mutation_slot = np.random.choice(range(6))
                    new_pkmn = int(np.random.choice(available_pool))
                    if new_pkmn not in child:
                        child[mutation_slot] = new_pkmn

                next_gen.append(child)

            population = next_gen

        # Top 3 team variations
        unique_teams = []
        for team in population:
            if team not in unique_teams:
                unique_teams.append(team)
            if len(unique_teams) == 3:
                break

        return unique_teams
