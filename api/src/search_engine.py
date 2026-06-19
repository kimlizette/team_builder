from tqdm import tqdm
import logging
import time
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

    def evaluate_team_fitness(
        self, candidate_team: list[int], enemy_team_ids: list[int]
    ) -> float:
        total_score = 0.0

        for my_id in candidate_team:
            if my_id not in self.master_df.index:
                continue
            my_pkmn = self.master_df.loc[my_id]
            my_stats = self.scaler.transform(
                [my_pkmn[constants.STATS_COLS].values.astype(float)]
            )[0]
            my_types = my_pkmn[constants.TYPE_COLS].values.astype(float)

            for enemy_id in enemy_team_ids:
                if enemy_id not in self.master_df.index:
                    continue
                enemy_pkmn = self.master_df.loc[enemy_id]
                enemy_stats = self.scaler.transform(
                    [enemy_pkmn[constants.STATS_COLS].values.astype(float)]
                )[0]
                enemy_types = enemy_pkmn[constants.TYPE_COLS].values.astype(float)

                nn_input = np.array(
                    [*my_stats, *my_types, *enemy_stats, *enemy_types]
                ).reshape(1, 46)
                matchup_score = self.model.predict(nn_input, verbose=0)[0][0]
                total_score += float(matchup_score)

        return total_score

    def run_genetic_algorithm(
        self,
        available_pool: list[int],
        enemy_team_ids: list[int],
        locked_starter_id: int,
        generations: int = 15,
        pop_size: int = 30,
    ) -> list[list[int]]:
        """
        Executes genetic algorithm optimization using selection, crossover, and mutation mechanisms.
        """
        population = []
        other_pool = [pid for pid in available_pool if pid != locked_starter_id]
        if not other_pool:
            other_pool = available_pool

        # Initialize the baseline randomized population matrix sets
        for _ in range(pop_size):
            team = [locked_starter_id] + list(
                np.random.choice(
                    other_pool, 5, replace=True if len(other_pool) < 5 else False
                )
            )
            population.append(team)

        log.info("🧬 Launching evolutionary optimizations pipeline loops...")

        # tqdm wraps the loop to render a live loading progress bar with an ETA in your terminal
        for gen in tqdm(range(generations), desc="✨ Evolving Teams", unit="gen"):
            # 1. Score each candidate team structure
            scores = [
                self.evaluate_team_fitness(team, enemy_team_ids) for team in population
            ]

            # Rank candidates based on scores (highest fitness values to the front)
            ranked_indices = np.argsort(scores)[::-1]
            population = [population[i] for i in ranked_indices]

            # Slice and preserve elite high-performers block
            elite_count = max(2, int(pop_size * 0.2))
            next_gen = population[:elite_count]

            # 2. Build the next generation through crossover and mutation
            while len(next_gen) < pop_size:
                elite_pool = population[:elite_count]

                # SAFE Elite Pool Boundary Checks (Fixes the ValueError Sample Size Crash)
                if len(elite_pool) >= 2:
                    p1, p2 = random.sample(elite_pool, 2)
                elif len(population) >= 2:
                    p1, p2 = random.sample(population, 2)
                else:
                    # Self-pollination backup if only one unique candidate sequence physically exists
                    p1 = population[0]
                    p2 = population[0]

                # Crossover operation: Generate child keeping locked starter in position index 0
                child = [locked_starter_id] + list(set(p1[1:4] + p2[4:]))[:5]

                # Top up remaining empty slots dynamically if duplicates compressed length down
                while len(child) < 6:
                    rand_pkmn = int(np.random.choice(available_pool))
                    if rand_pkmn not in child:
                        child.append(rand_pkmn)

                # 3. Apply randomized mutations chance (10% standard tracking probability)
                if np.random.rand() < 0.1:
                    mutation_slot = np.random.choice(range(1, 6))
                    new_pkmn = int(np.random.choice(available_pool))
                    if new_pkmn not in child:
                        child[mutation_slot] = new_pkmn

                next_gen.append(child)

            population = next_gen

        # Isolate the final Top 3 unique optimized team variations to avoid duplicate results
        unique_teams = []
        for team in population:
            if team not in unique_teams:
                unique_teams.append(team)
            if len(unique_teams) == 3:
                break

        return unique_teams
