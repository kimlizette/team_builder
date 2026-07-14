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
        self, model, master_df: pd.DataFrame, combined_assets_df: pd.DataFrame
    ):
        self.model = model

        # Optimize indexing for lightning-fast lookups
        self.master_df = (
            master_df.set_index("pid", drop=False)
            if "pid" in master_df.columns
            else master_df
        )

        self.assets_df = combined_assets_df.copy()
        self.assets_df.index = self.assets_df.index.astype(str).str.strip().str.lower()

        # Caches neural net predictions so we never predict the same 1v1 matchup twice
        self._matchup_cache = {}

    def _get_interaction_vector(self, p1_types_bin, p2_types_bin):
        # Ensure this matches the exact logic used in your data generator
        type_names = [col.replace("type_", "").lower() for col in constants.TYPE_COLS]
        p1_types = [type_names[i] for i in np.where(p1_types_bin == 1)[0]]
        p2_types = [type_names[i] for i in np.where(p2_types_bin == 1)[0]]

        offensive_v = [
            max([constants.GEN3_ATTACK_CHART.get(t, {}).get(e, 1.0) for e in p2_types])
            if p2_types
            else 1.0
            for t in type_names
        ]

        defensive_v = [
            max(
                [
                    constants.GEN3_DEFENSE_CHART.get(my_t, {}).get(t, 1.0)
                    for my_t in p1_types
                ]
            )
            if p1_types
            else 1.0
            for t in type_names
        ]
        return np.concatenate([offensive_v, defensive_v])

    def run_genetic_algorithm(
        self,
        available_pool: list[int],
        enemy_team: list[tuple[int, str]],
        available_items: list[str],
        starter_id: int,
        level_cap: int = 15,
        generations: int = 40,
        pop_size: int = 50,
    ) -> list[list[tuple[int, str]]]:

        # ─── 1. EXTRACT VALID IDS AND PRE-COMPUTE FEATURES ───
        valid_pool = []
        candidates = self.master_df.loc[
            self.master_df.index.intersection(available_pool)
        ]

        # Group by family tree to find the "Best Available Form"
        for tree_id, family in candidates.groupby("family_tree"):
            # Filter members that don't violate the level cap
            viable = family[family["evolution_level"] <= level_cap]

            if viable.empty:
                continue

            # Strategy: Prefer Fully Evolved -> Otherwise pick highest stage <= cap
            fully_evolved = viable[viable["fully_evolved"] == 1]
            if not fully_evolved.empty:
                valid_pool.append(int(fully_evolved.index[0]))
            else:
                best_stage = viable.loc[viable["evolution_level"].idxmax()]
                valid_pool.append(int(best_stage.name))

        valid_enemy_team = [
            (enemy_id, enemy_item)
            for enemy_id, enemy_item in enemy_team
            if enemy_id in self.master_df.index
        ]

        if not valid_pool or not valid_enemy_team:
            log.warning("Invalid pool or enemy team provided. Aborting GA.")
            return []

        # Feature groupings
        ability_cols = [
            col for col in self.master_df.columns if col.startswith("ability_")
        ]
        move_cols = [col for col in self.master_df.columns if col.startswith("move_")]
        defense_cols = [
            col for col in self.master_df.columns if col.startswith("defense_")
        ]
        attack_cols = [
            col for col in self.master_df.columns if col.startswith("attack_")
        ]

        bio_feature_cols = (
            constants.STATS_COLS + constants.TYPE_COLS + defense_cols + attack_cols
            # + ability_cols
            # + move_cols
        )

        num_asset_features = self.assets_df.shape[1]
        zero_asset = np.zeros(num_asset_features)

        # ─── 2. PRE-COMPUTE TYPE DATA FOR DYNAMIC OFFENSE/DEFENSE MATH ───
        enemy_types_map = {}
        for enemy_id, _ in valid_enemy_team:
            enemy_types_map[int(enemy_id)] = [
                t_col.replace("type_", "").lower()
                for t_col in constants.TYPE_COLS
                if self.master_df.loc[int(enemy_id), t_col] == 1
            ]

        my_attack_types_map = {}
        my_defensive_types_map = {}
        for my_id in valid_pool:
            # Look at Type Columns, not Attack Columns
            my_types = [
                t_col.replace("type_", "").lower()
                for t_col in constants.TYPE_COLS
                if self.master_df.loc[int(my_id), t_col] == 1
            ]
            my_attack_types_map[int(my_id)] = my_types
            my_defensive_types_map[int(my_id)] = my_types

        # ─── 3. PRE-COMPUTE BIO & ASSET VECTORS ───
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

        asset_vectors = {"none": zero_asset}
        for item in set(available_items + [item for _, item in valid_enemy_team]):
            item_key = str(item).strip().lower() if item else "none"
            if item_key not in asset_vectors:
                if item_key in self.assets_df.index:
                    val = self.assets_df.loc[item_key].values
                    asset_vectors[item_key] = (
                        val[0].astype(float)
                        if getattr(val, "ndim", 1) > 1
                        else val.astype(float)
                    )
                else:
                    asset_vectors[item_key] = zero_asset

        # ─── 4. BATCH PREDICT MISSING NEURAL NET MATCHUPS ───
        missing_matchup_rows = []
        missing_matchup_keys = []

        for my_id in valid_pool:
            for my_item in available_items:
                for enemy_id, enemy_item in valid_enemy_team:
                    cache_key = (
                        int(my_id),
                        str(my_item),
                        int(enemy_id),
                        str(enemy_item),
                    )
                    if cache_key in self._matchup_cache:
                        continue

                    # Chop off Base Stats [6:] to match NN expected shape (382)
                    my_bio = player_bios[my_id]  # Use the full bio to extract types
                    enemy_bio = enemy_bios[enemy_id]

                    my_bio_clean = my_bio[6:]
                    my_asset = asset_vectors[
                        str(my_item).strip().lower() if my_item else "none"
                    ]
                    enemy_bio_clean = enemy_bio[6:]
                    enemy_asset = asset_vectors[
                        str(enemy_item).strip().lower() if enemy_item else "none"
                    ]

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

                    num_types = len(constants.TYPE_COLS)
                    p1_types_bin = my_bio_clean[0:num_types]
                    p2_types_bin = enemy_bio_clean[0:num_types]

                    interaction_vec = self._get_interaction_vector(
                        p1_types_bin, p2_types_bin
                    )

                    # 4. Append logic to the transformed row
                    final_row = np.concatenate([row_matrix[0], interaction_vec])

                    missing_matchup_rows.append(final_row)
                    missing_matchup_keys.append(cache_key)

        if missing_matchup_rows:
            X_all = np.array(missing_matchup_rows)

            num_interaction = 36
            X_main = X_all[:, :-num_interaction]
            raw_math = X_all[:, -num_interaction:]
            X_math = raw_math[:, :18] - raw_math[:, 18:]

            # Predict using the split list [stat_input, math_input]
            adv_preds, tip_preds = self.model.predict([X_main, X_math], verbose=0)

            adv_preds = adv_preds.flatten()
            predicted_classes = np.argmax(tip_preds, axis=1)

            for key, score, tip_class in zip(
                missing_matchup_keys, adv_preds, predicted_classes
            ):
                self._matchup_cache[key] = (float(score), int(tip_class))

        # ─── 5. GENETIC ALGORITHM EVOLUTION LOOP ───
        def random_teammate():
            return (
                int(np.random.choice(valid_pool)),
                str(np.random.choice(available_items)),
            )

        population = [[random_teammate() for _ in range(6)] for _ in range(pop_size)]

        for gen in tqdm(
            range(generations), desc="Evolving Optimal Counter-Teams", unit="gen"
        ):
            scores = []
            for team in population:
                team_fitness = 0.0
                team_has_counter_for_all = True

                bsts = [self.master_df.loc[int(p[0]), "bst"] for p in team]
                # A team must have at least 2 "Core" Pokemon (BST > 450)
                cores = sum(1 for bst in bsts if bst > 450)

                if cores < 2:
                    team_fitness -= 500.0

                team_unique_ids = {p[0] for p in team}
                if len(team_unique_ids) < 6:
                    team_fitness -= 500.0  # Extreme penalty for duplicates

                for enemy_id, enemy_item in valid_enemy_team:
                    enemy_max_counter = 0.0
                    e_types = enemy_types_map[int(enemy_id)]

                    # Find the BEST offensive multiplier this team has for this specific enemy
                    for my_id, my_item in team:
                        row = self.master_df.loc[int(my_id)]

                        score, tip = self._matchup_cache[
                            (int(my_id), str(my_item), enemy_id, enemy_item)
                        ]
                        team_fitness += score

                        # Penalty for not being fully evolved
                        if row.get("fully_evolved", 1) == 0:
                            team_fitness -= 200.0

                        # Penalty for level cap violation
                        if row.get("evolution_level", 0) > level_cap:
                            team_fitness -= 100.0

                        my_id_int = int(my_id)
                        stats = self.master_df.loc[my_id_int, constants.STATS_COLS]
                        bst = stats.sum()

                        # 2. Add Stat Floor Penalty
                        if bst < 300:
                            team_fitness -= 50.0

                        # 3. Add Type Diversity Penalty (Prevent mono-type spam)
                        types_in_team = [
                            t
                            for my_id, _ in team
                            for t in my_attack_types_map[int(my_id)]
                        ]
                        type_counts = Counter(types_in_team)
                        for t, count in type_counts.items():
                            if (
                                count > 2
                            ):  # If more than 2 Pokemon share a type, penalize
                                team_fitness -= 15.0

                        for attack_type in my_attack_types_map[my_id_int]:
                            effectiveness = 1.0
                            for e_type in e_types:
                                effectiveness *= constants.GEN3_ATTACK_CHART.get(
                                    attack_type, {}
                                ).get(e_type, 1.0)

                            # ONLY reward if it's a super-effective hit
                            if effectiveness >= 2.0:
                                if effectiveness > enemy_max_counter:
                                    enemy_max_counter = effectiveness

                    # Reward: Massive bonus for 4x or 2x effectiveness
                    if enemy_max_counter >= 4.0:
                        team_fitness += 50.0
                    elif enemy_max_counter >= 2.0:
                        team_fitness += 25.0
                    else:
                        team_has_counter_for_all = (
                            False  # No super effective move found!
                        )

                # If this team cannot hit at least ONE enemy Pokemon for super effective damage
                if not team_has_counter_for_all:
                    team_fitness -= 100.0

                # ─── 📍 DEFENSIVE FLOOR ───
                for my_id, my_item in team:
                    worst_incoming = 1.0
                    for e_id, _ in valid_enemy_team:
                        for e_attack_type in enemy_types_map[int(e_id)]:
                            for my_type in my_defensive_types_map[int(my_id)]:
                                eff = constants.GEN3_DEFENSE_CHART.get(my_type, {}).get(
                                    e_attack_type, 1.0
                                )
                                if eff > worst_incoming:
                                    worst_incoming = eff

                    # Penalize for weaknesses: 4x is a disaster, 2x is bad
                    if worst_incoming >= 4.0:
                        team_fitness -= 40.0
                    elif worst_incoming >= 2.0:
                        team_fitness -= 15.0

                scores.append(max(0.0, team_fitness))

            # ─── SELECTION & BREEDING ───
            ranked_indices = np.argsort(scores)[::-1]
            population = [population[i] for i in ranked_indices]
            next_gen = population[: max(2, int(pop_size * 0.2))]

            while len(next_gen) < pop_size:
                p1, p2 = random.sample(population[: len(next_gen)], 2)
                child = p1[:3] + p2[3:]
                if np.random.rand() < 0.1:  # Mutate Species
                    child[np.random.choice(range(6))] = random_teammate()
                next_gen.append(child)
            population = next_gen

        # Return top 3 unique teams
        return sorted({tuple(t) for t in population}, key=lambda x: 0, reverse=True)[:3]

    def assign_items_based_on_moves(team_pids, master_df):
        """
        Logic: Look at the best moves of the team and assign items
        based on type/move synergy.
        """
        assigned_items = {}

        for pid in team_pids:
            moves = master_df.loc[pid, "best_moves"]  # Your move pool

            # Rule-based allocation (The 'Expert' approach)
            if "Thunderbolt" in moves:
                assigned_items[pid] = "Magnet"
            elif "Surf" in moves:
                assigned_items[pid] = "Sea Incense"
            elif any(m in ["Hi Jump Kick", "Cross Chop"] for m in moves):
                assigned_items[pid] = "Black Belt"

        return assigned_items

    def get_global_asset_recommendations(
        self,
        available_pool: list[int],
        top_n: int = 5,
    ) -> tuple[list[str], list[str]]:

        baseline_scores = {}
        item_scores_tracker = {}

        # 1. Map Baseline (No Item) Scores
        for (
            my_id,
            my_item,
            enemy_id,
            enemy_item,
        ), cache_data in self._matchup_cache.items():
            score = cache_data[0] if isinstance(cache_data, tuple) else cache_data
            if str(my_item).strip().lower() == "none":
                baseline_scores[(my_id, enemy_id)] = score

        # 2. Calculate Item Lift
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
                    if base_score > 0.95:  # Diminishing returns if already winning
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
