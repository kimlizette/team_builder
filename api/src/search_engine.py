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
        self.master_df = (
            master_df.set_index("pid", drop=False)
            if "pid" in master_df.columns
            else master_df
        )
        self.assets_df = combined_assets_df.copy()
        self.assets_df.index = self.assets_df.index.astype(str).str.strip().str.lower()
        self._matchup_cache = {}

    def _get_interaction_vector(self, p1_types_bin, p2_types_bin):
        type_names = [col.replace("type_", "").lower() for col in constants.TYPE_COLS]
        p1_weighted = {
            type_names[i]: val for i, val in enumerate(p1_types_bin) if val > 0
        }
        p2_weighted = {
            type_names[i]: val for i, val in enumerate(p2_types_bin) if val > 0
        }

        # Offensive Vector
        offensive_v = []
        for t in type_names:
            multiplier = 1.0
            for e_type, e_weight in p2_weighted.items():
                base_mult = constants.GEN3_ATTACK_CHART.get(t, {}).get(e_type, 1.0)
                adjusted_mult = max(0.0, 1.0 + (base_mult - 1.0) * e_weight)
                multiplier *= adjusted_mult
            offensive_v.append(np.log2(multiplier + 1e-9))

        # Defensive Vector
        defensive_v = []
        for t in type_names:
            multiplier = 1.0
            for my_type, my_weight in p1_weighted.items():
                base_mult = constants.GEN3_DEFENCE_CHART.get(my_type, {}).get(t, 1.0)
                adjusted_mult = max(0.0, 1.0 + (base_mult - 1.0) * my_weight)
                multiplier *= adjusted_mult
            defensive_v.append(np.log2(multiplier + 1e-9))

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
        valid_pool = [pid for pid in available_pool if pid in self.master_df.index]

        valid_enemy_team = [
            (enemy_id, enemy_item)
            for enemy_id, enemy_item in enemy_team
            if enemy_id in self.master_df.index
        ]

        if not valid_pool or not valid_enemy_team:
            log.warning("Invalid pool or enemy team provided. Aborting GA.")
            return []

        # Feature groupings
        defence_cols = [
            col for col in self.master_df.columns if col.startswith("defence_")
        ]
        attack_cols = [
            col for col in self.master_df.columns if col.startswith("attack_")
        ]

        bio_feature_cols = (
            constants.STATS_COLS + constants.TYPE_COLS + defence_cols + attack_cols
        )

        num_asset_features = self.assets_df.shape[1]
        zero_asset = np.zeros(num_asset_features)

        enemy_types_map = {}
        for enemy_id, _ in valid_enemy_team:
            enemy_types_map[int(enemy_id)] = [
                t_col.replace("type_", "").lower()
                for t_col in constants.TYPE_COLS
                if self.master_df.loc[int(enemy_id), t_col] > 0
            ]

        # Dynamic opponent type detector
        all_enemy_types = []
        for enemy_id, _ in valid_enemy_team:
            all_enemy_types.extend(enemy_types_map[int(enemy_id)])

        type_counts = Counter(all_enemy_types)
        most_common_types = type_counts.most_common(2)

        is_themed_battle = False
        dominant_type = None
        secondary_type = None

        # If the most common type appears on at least half the enemy team
        if most_common_types and most_common_types[0][1] >= (len(valid_enemy_team) / 2):
            is_themed_battle = True
            dominant_type = most_common_types[0][0]
            if len(most_common_types) > 1 and most_common_types[1][1] > 1:
                secondary_type = most_common_types[1][0]

        my_attack_types_map = {}
        my_defensive_types_map = {}
        for my_id in valid_pool:
            # Look at Type Columns
            my_types = [
                t_col.replace("type_", "").lower()
                for t_col in constants.TYPE_COLS
                if self.master_df.loc[int(my_id), t_col] > 0
            ]
            my_attack_types_map[int(my_id)] = my_types
            my_defensive_types_map[int(my_id)] = my_types

        # Precompute bio and assets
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

        # Batch predict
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

                    my_bio = player_bios[my_id]
                    enemy_bio = enemy_bios[enemy_id]

                    my_bio_clean = my_bio
                    my_asset = asset_vectors[
                        str(my_item).strip().lower() if my_item else "none"
                    ]

                    enemy_bio_clean = enemy_bio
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
                    p1_types_bin = my_bio_clean[6 : 6 + num_types]
                    p2_types_bin = enemy_bio_clean[6 : 6 + num_types]

                    interaction_vec = self._get_interaction_vector(
                        p1_types_bin, p2_types_bin
                    )
                    final_row = np.concatenate([row_matrix[0], interaction_vec])

                    missing_matchup_rows.append(final_row)
                    missing_matchup_keys.append(cache_key)

        if missing_matchup_rows:
            X_all = np.array(missing_matchup_rows)
            num_interaction = 36
            X_main = X_all[:, :-num_interaction]
            X_math = X_all[:, -num_interaction:]

            adv_preds, tip_preds = self.model.predict([X_main, X_math], verbose=0)
            adv_preds = adv_preds.flatten()
            predicted_classes = np.argmax(tip_preds, axis=1)

            for key, score, tip_class in zip(
                missing_matchup_keys, adv_preds, predicted_classes
            ):
                self._matchup_cache[key] = (float(score), int(tip_class))

        starter_family = constants.STARTERS.get(starter_id, [])
        found_starter_pids = [pid for pid in starter_family if pid in valid_pool]

        if found_starter_pids:
            actual_starter_id = max(found_starter_pids)
            if actual_starter_id != starter_id:
                log.info(f"Remapping starter_id {starter_id} -> {actual_starter_id}")
                starter_id = actual_starter_id
        else:
            log.warning("Starter family not in pool. Attempting injection...")
            viable_starter_stages = [
                pid for pid in starter_family if pid in self.master_df.index
            ]

            viable_starter_stages = [
                pid
                for pid in viable_starter_stages
                if self.master_df.loc[pid].get("evolution_level", 0) <= level_cap
            ]
            best_starter_pid = max(viable_starter_stages)
            valid_pool.append(int(best_starter_pid))

        # GA evolution loop
        def generate_unique_team():
            team = []
            pids = np.random.choice(valid_pool, 6, replace=(len(valid_pool) < 6))
            for pid in pids:
                item = str(np.random.choice(available_items))
                team.append((int(pid), item))
            return team

        population = [generate_unique_team() for _ in range(pop_size)]

        def calculate_fitness(team):
            team_fitness = 0.0

            # Reward having the starter, but allow it to be dropped if it's a massive liability
            team_pids = {p[0] for p in team}
            if starter_id in team_pids:
                team_fitness += 100.0

            pokemon_usefulness = {p[0]: False for p in team}
            team_has_counter_for_all = True

            bsts = [self.master_df.loc[int(p[0]), "bst"] for p in team]
            # A team must have at least 2 "Core" Pokemon (BST > 450)
            cores = sum(1 for bst in bsts if bst > 450)
            if cores < 2:
                team_fitness -= 500.0

            team_unique_ids = {p[0] for p in team}
            required_size = min(6, len(valid_pool))
            if len(team_unique_ids) < required_size:
                return -99999.0  # Instantly disqualify duplicate structures

            # Job quota
            if is_themed_battle:
                primary_counters = 0
                secondary_counters = 0
                counter_attack_types = set()

                for my_id, _ in team:
                    my_id_int = int(my_id)
                    hits_primary = False
                    hits_secondary = False

                    for attack_type in my_attack_types_map[my_id_int]:
                        if (
                            dominant_type
                            and constants.GEN3_ATTACK_CHART.get(attack_type, {}).get(
                                dominant_type, 1.0
                            )
                            >= 2.0
                        ):
                            hits_primary = True
                            counter_attack_types.add(attack_type)
                        if (
                            secondary_type
                            and constants.GEN3_ATTACK_CHART.get(attack_type, {}).get(
                                secondary_type, 1.0
                            )
                            >= 2.0
                        ):
                            hits_secondary = True

                    if hits_primary:
                        primary_counters += 1
                    if hits_secondary:
                        secondary_counters += 1

                # Enforce Quota: Require 2-3 Primary Counters and 1-2 Secondary Counters
                if primary_counters < 2:
                    team_fitness -= 300.0
                elif primary_counters > 4:
                    team_fitness -= 150.0

                if secondary_type and secondary_counters < 1:
                    team_fitness -= 200.0

                # Diversity bonus for attacking the main threat from multiple angles
                if len(counter_attack_types) > 1:
                    team_fitness += len(counter_attack_types) * 50.0
            else:
                # Rainbow team
                pass

            for enemy_id, enemy_item in valid_enemy_team:
                enemy_max_counter = 0.0
                e_types = enemy_types_map[int(enemy_id)]

                # Find the best offensive multiplier this team has for this specific enemy
                for my_id, my_item in team:
                    row = self.master_df.loc[int(my_id)]
                    score, tip = self._matchup_cache[
                        (int(my_id), str(my_item), enemy_id, enemy_item)
                    ]
                    # Multiplies NN Regression result
                    team_fitness += score * 15.0

                    # Penalty for not being fully evolved
                    if row.get("fully_evolved", 1) == 0:
                        team_fitness -= 200.0
                    # Penalty for level cap violation
                    if row.get("evolution_level", 0) > level_cap:
                        team_fitness -= 100.0

                    my_id_int = int(my_id)
                    stats = self.master_df.loc[my_id_int, constants.STATS_COLS]
                    if stats.sum() < 300:
                        team_fitness -= 50.0

                    max_offense = max(stats.iloc[1], stats.iloc[3])

                    # Require 75 offense for late game, but only 45 for early game (Level <= 30)
                    min_offense_needed = 75 if level_cap > 30 else 45

                    if max_offense < min_offense_needed:
                        # Exempt the starter from being penalized for low base stats
                        if my_id_int != starter_id:
                            team_fitness -= 300.0
                    elif max_offense > 100:
                        team_fitness += 20.0

                    for attack_type in my_attack_types_map[my_id_int]:
                        effectiveness = 1.0
                        for e_type in e_types:
                            effectiveness *= constants.GEN3_ATTACK_CHART.get(
                                attack_type, {}
                            ).get(e_type, 1.0)
                        # Only reward if it's a super-effective hit
                        if effectiveness >= 2.0:
                            # Mark this specific Pokemon as useful
                            pokemon_usefulness[my_id] = True

                            # Check if it's the strongest counter the team has seen so far
                            if effectiveness > enemy_max_counter:
                                enemy_max_counter = effectiveness

                # Reward: Massive bonus for 4x or 2x effectiveness
                if enemy_max_counter >= 4.0:
                    team_fitness += 50.0
                elif enemy_max_counter >= 2.0:
                    team_fitness += 25.0
                else:
                    # No super effective move found!
                    team_has_counter_for_all = False

            # If this team cannot hit at least one enemy Pokemon for super effective damage
            if not team_has_counter_for_all:
                team_fitness -= 100.0

            for my_id, my_item in team:
                worst_incoming = 1.0
                for e_id, _ in valid_enemy_team:
                    for e_attack_type in enemy_types_map[int(e_id)]:
                        current_incoming = 1.0
                        for my_type in my_defensive_types_map[int(my_id)]:
                            eff = constants.GEN3_DEFENCE_CHART.get(my_type, {}).get(
                                e_attack_type, 1.0
                            )
                            current_incoming *= eff

                        if current_incoming > worst_incoming:
                            worst_incoming = current_incoming
                # Penalize for weaknesses: 4x is a disaster, 2x is bad
                if worst_incoming >= 4.0:
                    team_fitness -= 400.0
                elif worst_incoming >= 2.0:
                    team_fitness -= 10.0

            return team_fitness

        for gen in tqdm(
            range(generations), desc="Evolving Optimal Counter-Teams", unit="gen"
        ):
            scores = [calculate_fitness(team) for team in population]

            ranked_indices = np.argsort(scores)[::-1]
            population = [population[i] for i in ranked_indices]

            next_gen = population[: max(2, int(pop_size * 0.2))]

            while len(next_gen) < pop_size:
                p1, p2 = random.sample(population[: len(next_gen)], 2)

                # Crossover logic
                child = p1[:3] + p2[3:]

                child_pids = [p[0] for p in child]
                if len(set(child_pids)) < 6:
                    # Clean out duplicates and replace randomly from valid pool
                    unique_child = []
                    seen = set()
                    for pid, item in child:
                        if pid not in seen:
                            unique_child.append((pid, item))
                            seen.add(pid)
                    while len(unique_child) < 6:
                        rand_pid = int(np.random.choice(valid_pool))
                        if rand_pid not in seen:
                            unique_child.append(
                                (rand_pid, str(np.random.choice(available_items)))
                            )
                            seen.add(rand_pid)
                    child = unique_child

                if np.random.rand() < 0.1:  # Mutate Species safely
                    mut_idx = np.random.choice(range(6))
                    current_pids = {p[0] for i, p in enumerate(child) if i != mut_idx}
                    while True:
                        rand_pid = int(np.random.choice(valid_pool))
                        if rand_pid not in current_pids:
                            child[mut_idx] = (
                                rand_pid,
                                str(np.random.choice(available_items)),
                            )
                            break

                next_gen.append(child)
            population = next_gen

        final_scores = {tuple(t): calculate_fitness(t) for t in population}

        # Filter for Unique Species Compositions
        unique_species_teams = {}
        for team, score in sorted(
            final_scores.items(), key=lambda x: x[1], reverse=True
        ):
            species_signature = tuple(sorted([p[0] for p in team]))
            if species_signature not in unique_species_teams:
                unique_species_teams[species_signature] = list(team)
            if len(unique_species_teams) == 3:
                break

        # Identify the Gym Leader's lead Pokemon
        enemy_lead_id, enemy_lead_item = valid_enemy_team[0]
        enemy_lead_types = enemy_types_map[int(enemy_lead_id)]

        optimized_lead_teams = []
        for team in unique_species_teams.values():

            def sort_key(pkmn):
                my_id_int = int(pkmn[0])
                my_item_str = str(pkmn[1])

                # 1. Base Neural Network Score
                nn_score = self._matchup_cache.get(
                    (my_id_int, my_item_str, enemy_lead_id, enemy_lead_item), (0.0, 0)
                )[0]

                # 2. Tie-Breaker: Type Advantage (Checks if this Pokemon has a super-effective type)
                type_advantage = 1.0
                for attack_type in my_attack_types_map.get(my_id_int, []):
                    eff = 1.0
                    for e_type in enemy_lead_types:
                        eff *= constants.GEN3_ATTACK_CHART.get(attack_type, {}).get(
                            e_type, 1.0
                        )
                    if eff > type_advantage:
                        type_advantage = eff

                # If NN score is tied at 0, the type_advantage decimal pushes the super-effective Pokemon to the front!
                return nn_score + (type_advantage * 0.001)

            sorted_team = sorted(team, key=sort_key, reverse=True)
            optimized_lead_teams.append(sorted_team)

        return optimized_lead_teams

    @staticmethod
    def assign_items_based_on_moves(team_pids, master_df):
        """
        Assigns held items based on a Pokémon's stats and innate typing,
        since numerical move damage is not yet available.
        """
        assigned_items = {}

        type_boost_items = {
            "fighting": "Black Belt",
            "dark": "Black Glasses",
            "bug": "Silver Powder",
            "steel": "Metal Coat",
            "water": "Mystic Water",
            "grass": "Miracle Seed",
            "electric": "Magnet",
            "rock": "Hard Stone",
            "fire": "Charcoal",
        }

        for pid in team_pids:
            row = master_df.loc[pid]

            if row.get("hp", 0) + row.get("defence", 0) > 200:
                assigned_items[pid] = (
                    "Leftovers" if int(pid) % 2 == 0 else "Sitrus Berry"
                )
                continue

            if row.get("speed", 0) > 105:
                assigned_items[pid] = "Lum Berry"
                continue

            assigned = False
            for t_col in constants.TYPE_COLS:
                if row.get(t_col, 0) > 0:
                    type_name = t_col.replace("type_", "").lower()
                    if type_name in type_boost_items:
                        assigned_items[pid] = type_boost_items[type_name]
                        assigned = True
                        break

            if not assigned:
                assigned_items[pid] = "Silk Scarf"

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
        level_cap=int,
    ) -> list[str]:

        leader_title = enemy_leader_name.title()

        # Team Names and types
        team_names = []
        top_player_types = set()
        for idx, (my_id, _) in enumerate(recommended_team):
            my_id_int = int(my_id)
            name_lookup = self.master_df.loc[my_id_int, "name"]
            team_names.append(str(name_lookup).capitalize())

            # Only grab types for the top 2 Pokémon to keep the prompt focused
            if idx < 2:
                for t_col in constants.TYPE_COLS:
                    if self.master_df.loc[my_id_int, t_col] > 0:
                        top_player_types.add(t_col.replace("type_", "").title())

        player_types_str = "/".join(top_player_types)

        # Enemy Gym Type
        all_enemy_types = []
        for enemy_id, _ in enemy_team:
            types = [
                t_col.replace("type_", "").lower()
                for t_col in constants.TYPE_COLS
                if self.master_df.loc[int(enemy_id), t_col] > 0
            ]
            all_enemy_types.extend(types)

        type_counts = Counter(all_enemy_types)
        dominant_type = (
            type_counts.most_common(1)[0][0].title() if type_counts else "Mixed"
        )

        # Predict Lead Win Percentage
        lead_key = (
            int(recommended_team[0][0]),
            str(recommended_team[0][1]),
            int(enemy_team[0][0]),
            str(enemy_team[0][1]),
        )
        predicted_win_percentage = round(
            self._matchup_cache.get(lead_key, (0.0, 0))[0] * 100, 1
        )

        # Prompt
        system_instructions = """You are a Natural Language Generation (NLG) module for a Pokemon AI pipeline.
        Your only job is to translate the provided simulation metrics into exactly THREE concise battle tips.
        Do NOT invent typings, moves, or lore. Use ONLY the data provided.

        STRICT FORMATTING RULES:
        - Output exactly three bullet points.
        - DO NOT include introductory text (e.g., "Here are your tips:"). Start immediately with the first bullet.
        - Bullet 1: Recommend deploying the lead Pokemon to counter the Gym's theme using their specific typings.
        - Bullet 2: State the Neural Network's lead advantage percentage and what it means for early-game momentum.
        - Bullet 3: Explicitly state the target Level Cap and recommend pacing the team to match it.

        YOUR TURN:"""

        data_context = f"""
        [LIVE SIMULATION METRICS]:
        - Enemy Gym Leader: {leader_title}
        - Enemy Gym Theme: {dominant_type}-type
        - Top Player Pokemon: {team_names[0]} and {team_names[1]}
        - Player Innate Typings: {player_types_str}
        - Simulated Lead Win Advantage: {predicted_win_percentage}%
        - Target Level Cap: {level_cap}
        """

        try:
            response = ollama.chat(
                model="llama3",
                messages=[
                    {"role": "system", "content": system_instructions},
                    {"role": "user", "content": data_context},
                ],
                options={"temperature": 0.2},
            )

            raw_text = response["message"]["content"]
            ai_tips = [
                line.strip("*•- ")
                for line in raw_text.strip().split("\n")
                if line.strip()
            ]

            return ai_tips[:3]

        except Exception as e:
            log.error(f"Local AI inference failed: {e}")
            return [
                f"Deploy {team_names[0]} to counter {leader_title}'s {dominant_type} types.",
                f"The network predicts a {predicted_win_percentage}% lead advantage.",
                f"Ensure your team is trained to at least Level {level_cap}.",
            ]
