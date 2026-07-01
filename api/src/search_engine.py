from tqdm import tqdm
import logging
import numpy as np
import pandas as pd
from src import constants
import random

logging.basicConfig(level=logging.INFO)
log: logging.Logger = logging.getLogger(__name__)


class PokemonGeneticOptimizer:
    def __init__(
        self, model, scaler, master_df: pd.DataFrame, combined_assets_df: pd.DataFrame
    ):
        self.model = model
        self.scaler = scaler
        self.master_df = (
            master_df.set_index("pokedex_number", drop=False)
            if "pokedex_number" in master_df.columns
            else master_df
        )
        # Store item dataframe and clean string keys for exact lookups
        self.assets_df = combined_assets_df.copy()
        self.assets_df.index = self.assets_df.index.astype(str).str.strip().str.lower()

        self._matchup_cache = {}

    def run_genetic_algorithm(
        self,
        available_pool: list[int],
        enemy_team: list[tuple[int, str]],
        available_items: list[str],
        generations: int = 40,
        pop_size: int = 50,
    ) -> list[list[tuple[int, str]]]:

        missing_matchup_rows = []
        missing_matchup_keys = []

        ability_cols = [
            col for col in self.master_df.columns if col.startswith("ability_")
        ]
        move_cols = [col for col in self.master_df.columns if col.startswith("move_")]

        bio_feature_cols = (
            constants.STATS_COLS + constants.TYPE_COLS + ability_cols + move_cols
        )
        num_asset_features = self.assets_df.shape[1]

        valid_pool = [pid for pid in available_pool if pid in self.master_df.index]
        valid_enemy_team = [
            (enemy_id, enemy_item)
            for enemy_id, enemy_item in enemy_team
            if enemy_id in self.master_df.index
        ]

        if not valid_pool or not valid_enemy_team:
            return []

        player_bios = {
            my_id: self.master_df.loc[[my_id], bio_feature_cols].values[0].astype(float)
            for my_id in valid_pool
        }
        enemy_bios = {
            enemy_id: self.master_df.loc[[enemy_id], bio_feature_cols]
            .values[0]
            .astype(float)
            for enemy_id, _ in valid_enemy_team
        }

        zero_asset = np.zeros(num_asset_features)
        asset_vectors = {"none": zero_asset}
        for my_item in available_items:
            item_key = str(my_item).strip().lower() if my_item else "none"
            if item_key in asset_vectors:
                continue
            if item_key != "none" and item_key in self.assets_df.index:
                asset_value = self.assets_df.loc[item_key].values
                asset_vectors[item_key] = (
                    asset_value[0].astype(float)
                    if getattr(asset_value, "ndim", 1) > 1
                    else asset_value.astype(float)
                )
            else:
                asset_vectors[item_key] = zero_asset

        enemy_asset_vectors = {}
        for _, enemy_item in valid_enemy_team:
            item_key = str(enemy_item).strip().lower() if enemy_item else "none"
            if item_key in enemy_asset_vectors:
                continue
            if item_key != "none" and item_key in self.assets_df.index:
                enemy_asset_vectors[item_key] = (
                    self.assets_df.loc[[item_key]].values[0].astype(float)
                )
            else:
                enemy_asset_vectors[item_key] = zero_asset

        for my_id in valid_pool:
            my_bio = player_bios[my_id]

            for my_item in available_items:
                p_item_clean = str(my_item).strip().lower() if my_item else "none"
                my_asset = asset_vectors[p_item_clean]

                for enemy_id, enemy_item in valid_enemy_team:
                    cache_key = (
                        int(my_id),
                        str(my_item),
                        int(enemy_id),
                        str(enemy_item),
                    )
                    if cache_key in self._matchup_cache:
                        continue

                    enemy_bio = enemy_bios[enemy_id]
                    e_item_clean = (
                        str(enemy_item).strip().lower() if enemy_item else "none"
                    )
                    enemy_asset = enemy_asset_vectors[e_item_clean]

                    row = np.concatenate([my_bio, my_asset, enemy_bio, enemy_asset])

                    row[0:6] = self.scaler.transform([row[0:6]])[0]
                    row[163:169] = self.scaler.transform([row[163:169]])[0]

                    missing_matchup_rows.append(row)
                    missing_matchup_keys.append(cache_key)

        if missing_matchup_rows:
            log.info(f"Computing {len(missing_matchup_rows)} new 1v1 vectors")
            X_missing = np.array(missing_matchup_rows)
            predictions = self.model.predict(X_missing, verbose=0).flatten()

            for key, score in zip(missing_matchup_keys, predictions):
                self._matchup_cache[key] = float(score)
        else:
            log.info("All 876-dimensional combinations pre-computed in cache")

        def random_teammate():
            p_id = int(np.random.choice(valid_pool))
            p_item = str(np.random.choice(available_items))
            return (p_id, p_item)

        population = []
        for _ in range(pop_size):
            team = []

            while len(team) < 6:
                candidate = random_teammate()
                if candidate[0] not in [t[0] for t in team]:
                    team.append(candidate)
            population.append(team)

        for gen in tqdm(
            range(generations), desc="Creating Team Recommendations", unit="gen"
        ):
            scores = []
            for team in population:
                # 1. Pre-calculate individual matchup scores cleanly
                matchup_scores = [
                    sum(
                        self._matchup_cache.get((int(my_id), str(my_item), int(enemy_id), str(enemy_item)), 0.0)
                        for enemy_id, enemy_item in enemy_team
                    )
                    for my_id, my_item in team
                ]

                # 2. Extract metrics safely
                base_sum = sum(matchup_scores)
                worst_performer = min(matchup_scores) if matchup_scores else 0.0

                # 3. Apply the base cutthroat penalty evaluation
                if worst_performer < 0.4:
                    team_fitness = base_sum * 0.1
                else:
                    team_fitness = base_sum * worst_performer

                # 4. ─── NEW: Adaptive Evolutionary Maturity Penalty ───
                # Look up our pre-computed column from the data cleaning stage
                fully_evolved_count = sum(
                    1 for my_id, _ in team 
                    if self.master_df.loc[int(my_id), "fully_evolved"] == 1
                )

                if fully_evolved_count >= 4:
                    unevolved_leftovers = 6 - fully_evolved_count
                    if unevolved_leftovers > 0:
                        # Slashing the fitness metric ensures baby elements get filtered out
                        team_fitness -= unevolved_leftovers * 2.5

                # 5. Count items and apply overkill penalty cleanly
                item_count = sum(1 for _, my_item in team if str(my_item).strip().lower() not in ["none", ""])
                if item_count > 2:
                    team_fitness -= (item_count - 2) * 1.5

                scores.append(max(0.0, team_fitness))

            # --- Population reproduction and crossover continues below unchanged ---
            ranked_indices = np.argsort(scores)[::-1]
            population = [population[i] for i in ranked_indices]

            elite_count = max(2, int(pop_size * 0.2))
            next_gen = population[:elite_count]

            while len(next_gen) < pop_size:
                elite_pool = population[:elite_count]
                p1, p2 = (
                    random.sample(elite_pool, 2)
                    if len(elite_pool) >= 2
                    else (population[0], population[0])
                )

                child = p1[:3]
                existing_ids = {t[0] for t in child}
                for partner in p2[3:]:
                    if partner[0] not in existing_ids:
                        child.append(partner)
                        existing_ids.add(partner[0])

                while len(child) < 6:
                    candidate = random_teammate()
                    if candidate[0] not in existing_ids:
                        child.append(candidate)
                        existing_ids.add(candidate[0])

                if np.random.rand() < 0.1:
                    mutation_slot = np.random.choice(range(6))
                    mutated_candidate = random_teammate()

                    # Collect the other 5 Pokemon IDs currently on the team
                    other_ids = {child[i][0] for i in range(6) if i != mutation_slot}

                    if mutated_candidate[0] not in other_ids:
                        child[mutation_slot] = mutated_candidate

                # ─── ADD THIS LINE: Independent Asset Mutation ───
                if np.random.rand() < 0.3:
                    mutation_slot = np.random.choice(range(6))
                    random_item = np.random.choice(available_items)
                    child[mutation_slot] = (child[mutation_slot][0], str(random_item))

                # ─── CRITICAL FIX: APPEND THE CHILD TO UNFREEZE THE LOOP ───
                next_gen.append(child)

            population = next_gen

        unique_teams = []
        seen_species_sets = []

        for team in population:
            # Extract just the raw Pokedex IDs of this team to check its core identity
            current_species_set = sorted([int(member[0]) for member in team])

            # If we haven't seen this exact team composition before, let it pass
            if current_species_set not in seen_species_sets:
                unique_teams.append(team)
                seen_species_sets.append(current_species_set)

            if len(unique_teams) == 3:
                break

        # Fallback just in case the population fully homogenized
        if len(unique_teams) < 3:
            for team in population:
                if team not in unique_teams:
                    unique_teams.append(team)
                if len(unique_teams) == 3:
                    break

        return unique_teams

    def get_global_asset_recommendations(
        self,
        available_pool: list[int],
        # enemy_team: list[tuple[int, str]],
        top_n: int = 5,
    ) -> tuple[list[str], list[str]]:

        baseline_scores = {}
        item_scores_tracker = {}

        for (
            my_id,
            my_item,
            enemy_id,
            enemy_item,
        ), score in self._matchup_cache.items():
            if str(my_item).strip().lower() == "none":
                baseline_scores[(my_id, enemy_id)] = score

        for (
            my_id,
            my_item,
            enemy_id,
            enemy_item,
        ), score in self._matchup_cache.items():
            if my_id in available_pool:
                item_key = str(my_item).strip().lower()
                if item_key == "none" or item_key.isdigit():
                    continue

                base_score = baseline_scores.get((my_id, enemy_id), None)

                if base_score is not None:
                    lift = score - base_score

                    if base_score > 0.95:
                        lift = 0.0  # Zero out asset value if the match is already a guaranteed win

                    if item_key not in item_scores_tracker:
                        item_scores_tracker[item_key] = []
                    item_scores_tracker[item_key].append(lift)

        avg_item_lift = {
            item: np.mean(lifts) for item, lifts in item_scores_tracker.items() if lifts
        }

        beneficial_assets = {
            item: lift for item, lift in avg_item_lift.items() if lift > 0.001
        }

        sorted_assets = sorted(
            beneficial_assets.items(), key=lambda x: x[1], reverse=True
        )

        recommended_items = []
        recommended_berries = []

        for asset_name, _ in sorted_assets:
            display_name = asset_name.replace("_", " ").title()

            if "berry" in asset_name.lower():
                if (
                    display_name not in recommended_berries
                    and len(recommended_berries) < top_n
                ):
                    recommended_berries.append(display_name)
            else:
                if (
                    display_name not in recommended_items
                    and len(recommended_items) < top_n
                ):
                    recommended_items.append(display_name)

        return recommended_items, recommended_berries


    