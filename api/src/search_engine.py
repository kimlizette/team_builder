import logging
import random
from collections import Counter

import numpy as np
import ollama
import pandas as pd
from tqdm import tqdm

from src import constants
from src.feature_engineering import transform_dominant_features

logging.basicConfig(level=logging.INFO)
log: logging.Logger = logging.getLogger(__name__)


class PokemonGeneticOptimizer:
    def __init__(
        self, model, scaler, master_df: pd.DataFrame, combined_assets_df: pd.DataFrame
    ):
        self.model = model
        self.scaler = scaler
        self.master_df = (
            master_df.set_index("pid", drop=False)
            if "pid" in master_df.columns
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
        against_cols = [
            col for col in self.master_df.columns if col.startswith("against_")
        ]

        bio_feature_cols = (
            constants.STATS_COLS
            + constants.TYPE_COLS
            + against_cols
            + ability_cols
            + move_cols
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

                    my_bio_clean = my_bio[6:]
                    enemy_bio_clean = enemy_bio[6:]

                    row = np.concatenate(
                        [my_bio_clean, my_asset, enemy_bio_clean, enemy_asset]
                    )

                    row_matrix = np.array([row])
                    player_1_block_length = len(my_bio_clean) + len(my_asset)

                    row_matrix = transform_dominant_features(
                        row_matrix,
                        bio_feature_cols=bio_feature_cols,
                        player_1_block_length=player_1_block_length,
                    )
                    row = row_matrix[0]

                    missing_matchup_rows.append(row)
                    missing_matchup_keys.append(cache_key)

        if missing_matchup_rows:
            log.info(f"Computing {len(missing_matchup_rows)} new multi-task vectors")
            X_missing = np.array(missing_matchup_rows)

            adv_preds, tip_preds = self.model.predict(X_missing, verbose=0)
            adv_preds = adv_preds.flatten()

            predicted_classes = np.argmax(tip_preds, axis=1)

            for key, score, tip_class in zip(
                missing_matchup_keys, adv_preds, predicted_classes
            ):
                self._matchup_cache[key] = (float(score), int(tip_class))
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
                matchup_scores = [
                    sum(
                        self._matchup_cache.get(
                            (int(my_id), str(my_item), int(enemy_id), str(enemy_item)),
                            (0.0, 0),
                        )[0]
                        for enemy_id, enemy_item in enemy_team
                    )
                    for my_id, my_item in team
                ]

                base_sum = sum(matchup_scores)
                worst_performer = min(matchup_scores) if matchup_scores else 0.0

                if worst_performer < 0.45:
                    team_fitness = base_sum * 0.01
                else:
                    team_fitness = base_sum * worst_performer

                fully_evolved_count = sum(
                    1
                    for my_id, _ in team
                    if self.master_df.loc[int(my_id), "fully_evolved"] == 1
                )

                if fully_evolved_count >= 4:
                    unevolved_leftovers = 6 - fully_evolved_count
                    if unevolved_leftovers > 0:
                        team_fitness -= unevolved_leftovers * 2.5

                item_count = sum(
                    1
                    for _, my_item in team
                    if str(my_item).strip().lower() not in ["none", ""]
                )
                if item_count > 2:
                    team_fitness -= (item_count - 2) * 1.5

                team_primary_types = []
                for my_id, _ in team:
                    p_type = (
                        str(self.master_df.loc[int(my_id), "type1"]).strip().lower()
                    )
                    team_primary_types.append(p_type)

                type_counts = Counter(team_primary_types)
                most_common_type_count = type_counts.most_common(1)[0][1]

                if most_common_type_count > 2:
                    team_fitness -= (most_common_type_count - 2) * 4.0

                scores.append(max(0.0, team_fitness))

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

                    other_ids = {child[i][0] for i in range(6) if i != mutation_slot}

                    if mutated_candidate[0] not in other_ids:
                        child[mutation_slot] = mutated_candidate

                if np.random.rand() < 0.3:
                    mutation_slot = np.random.choice(range(6))
                    random_item = np.random.choice(available_items)
                    child[mutation_slot] = (child[mutation_slot][0], str(random_item))

                next_gen.append(child)

            population = next_gen

        unique_teams = []
        seen_species_sets = []

        for team in population:
            current_species_set = sorted([int(member[0]) for member in team])

            if current_species_set not in seen_species_sets:
                unique_teams.append(team)
                seen_species_sets.append(current_species_set)

            if len(unique_teams) == 3:
                break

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
        top_n: int = 5,
    ) -> tuple[list[str], list[str]]:

        baseline_scores = {}
        item_scores_tracker = {}

        for (
            my_id,
            my_item,
            enemy_id,
            enemy_item,
        ), cache_data in self._matchup_cache.items():
            score = cache_data[0] if isinstance(cache_data, tuple) else cache_data
            if str(my_item).strip().lower() == "none":
                baseline_scores[(my_id, enemy_id)] = score

        for (
            my_id,
            my_item,
            enemy_id,
            enemy_item,
        ), cache_data in self._matchup_cache.items():
            score = cache_data[0] if isinstance(cache_data, tuple) else cache_data

            if my_id in available_pool:
                item_key = str(my_item).strip().lower()
                if item_key == "none" or item_key.isdigit():
                    continue

                base_score = baseline_scores.get((my_id, enemy_id), None)

                if base_score is not None:
                    lift = score - base_score

                    if base_score > 0.95:
                        lift = 0.0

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

    def generate_dynamic_battle_tips(
        self,
        recommended_team: list[tuple[int, str]],
        enemy_team: list[tuple[int, str]],
        enemy_leader_name: str,
    ) -> list[str]:
        leader_title = enemy_leader_name.title()

        team_names = []
        for my_id, _ in recommended_team:
            name_lookup = self.master_df.loc[int(my_id), "name"]
            team_names.append(str(name_lookup).capitalize())

        team_items = [
            str(item).title()
            for _, item in recommended_team
            if str(item).lower() != "none"
        ]
        primary_item = team_items[0] if team_items else "No Held Items"

        lead_key = (
            int(recommended_team[0][0]),
            str(recommended_team[0][1]),
            int(enemy_team[0][0]),
            str(enemy_team[0][1]),
        )
        predicted_win_percentage = round(
            self._matchup_cache.get(lead_key, (0.5, 0))[0] * 100, 1
        )

        system_instructions = (
            "You are the Core Tactical Analysis engine of a Pokemon combat simulator. "
            "Your job is to translate raw, live mathematical outputs into exactly two short, "
            "highly professional, data-driven battle tips. Do not use filler words. "
            "Do not greet the user. Output EXACTLY two bullet points."
        )

        data_context = f"""
        [LIVE SIMULATION METRICS]:
        - Enemy Gym Leader: {leader_title}
        - Top Recommended Team Core: {", ".join(team_names[:3])}
        - AI Selected Key Asset: {primary_item}
        - Simulated Lead Win Advantage: {predicted_win_percentage}%
        """

        try:
            response = ollama.chat(
                model="llama3",  # TODO find a faster one
                messages=[
                    {"role": "system", "content": system_instructions},
                    {"role": "user", "content": data_context},
                ],
                options={"temperature": 0.3},
            )

            raw_text = response["message"]["content"]
            ai_tips = [
                line.strip("*•- ")
                for line in raw_text.strip().split("\n")
                if line.strip()
            ]

            return ai_tips[:2]

        except Exception as e:
            log.error(f"Local AI inference failed: {e}")
            return [
                f"Pacing Alert: Match target levels dynamically against {leader_title}'s standard roster limits.",
                f"Optimization Core: The network prioritised {primary_item} to support your {team_names[0]} lead layout.",
            ]
