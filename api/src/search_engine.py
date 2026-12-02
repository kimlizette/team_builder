import logging
import os
import random
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from tqdm import tqdm

from src import constants
from src.feature_engineering import transform_dominant_features

logging.basicConfig(level=logging.INFO)
log: logging.Logger = logging.getLogger(__name__)


class PokemonGeneticOptimizer:
    """
    A genetic algorithm-based optimser for generating Pokémon teams that counter a given opponent's team.
    """

    def __init__(
        self, model, master_df: pd.DataFrame, combined_assets_df: pd.DataFrame
    ):
        """
        Initialises the optimiser with a trained model, a master DataFrame of Pokémon data,
        and a combined DataFrame of assets (items and berries).

        Args:
            model: The trained machine learning model used for predicting matchups.
            master_df (pd.DataFrame): The master DataFrame containing Pokémon data.
            combined_assets_df (pd.DataFrame): The DataFrame containing combined assets (items and berries).
        """
        self.storage_dir = Path(__file__).resolve().parent.parent / "storage"
        self.model = model
        self.master_df = (
            master_df.set_index("pid", drop=False)
            if "pid" in master_df.columns
            else master_df
        )
        self.assets_df = combined_assets_df.copy()
        self.assets_df.index = self.assets_df.index.astype(str).str.strip().str.lower()

        self.num_padding_features = combined_assets_df.shape[1]
        self.zero_padding = np.zeros(self.num_padding_features)

        self._matchup_cache = {}
        # History tracking for GA visualization
        self.history_max_fitness = []
        self.history_avg_fitness = []

    def _get_interaction_vector(
        self, p1_types_bin: list[float], p2_types_bin: list[float]
    ) -> list[float]:
        """
        Computes the interaction vector between two Pokémon based on their types.

        Args:
            p1_types_bin (list[float]): Player 1's type binary vector.
            p2_types_bin (list[float]): Player 2's type binary vector.

        Returns:
            list[float]: The interaction vector representing the matchup dynamics.
        """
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
            offensive_v.append(multiplier)

        # Defensive Vector
        defensive_v = []
        for t in type_names:
            multiplier = 1.0
            for my_type, my_weight in p1_weighted.items():
                base_mult = constants.GEN3_DEFENCE_CHART.get(my_type, {}).get(t, 1.0)
                adjusted_mult = max(0.0, 1.0 + (base_mult - 1.0) * my_weight)
                multiplier *= adjusted_mult
            defensive_v.append(multiplier)

        return np.concatenate([offensive_v, defensive_v])

    def run_genetic_algorithm(
        self,
        available_pool: list[int],
        enemy_team: list[int],
        starter_id: int,
        level_cap: int = 15,
        generations: int = 30,
        pop_size: int = 50,
    ) -> list:
        """
        Runs a genetic algorithm to generate optimal Pokémon teams that counter a given enemy team.

        Args:
            available_pool (list[int]): list of available Pokémon IDs (pids) to choose from.
            enemy_team (list[int]): list of enemy Pokémon IDs (pids).
            starter_id (int): the ID of the starter Pokémon.
            level_cap (int, optional): the maximum level for the generated teams. Defaults to 15.
            generations (int, optional): the number of generations for the genetic algorithm. Defaults to 30.
            pop_size (int, optional): the population size for the genetic algorithm. Defaults to 50.

        Returns:
            list: list of optimal Pokémon teams, each represented as a list of Pokémon IDs (pids).
        """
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

        enemy_types_map = {}
        for enemy in enemy_team:
            enemy_id = enemy[0] if isinstance(enemy, tuple) else enemy
            enemy_types_map[int(enemy_id)] = [
                t_col.replace("type_", "").lower()
                for t_col in constants.TYPE_COLS
                if self.master_df.loc[int(enemy_id), t_col] > 0
            ]

        # Dynamic opponent type detector
        all_enemy_types = []
        for enemy_id, enemy_item in valid_enemy_team:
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
            int(enemy_id): self.master_df.loc[[int(enemy_id)], bio_feature_cols]
            .values[0]
            .astype(float)
            for enemy_id, enemy_item in valid_enemy_team
        }
        asset_vectors = {"none": self.zero_padding}
        for _, item in valid_enemy_team:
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
                    asset_vectors[item_key] = self.zero_padding

        # Batch predict
        missing_matchup_rows = []
        missing_matchup_keys = []

        for my_id in valid_pool:
            for enemy_id, enemy_item in valid_enemy_team:
                cache_key = (int(my_id), int(enemy_id), str(enemy_item))

                if cache_key in self._matchup_cache:
                    continue

                my_bio_clean = player_bios[my_id]
                enemy_bio_clean = enemy_bios[enemy_id]
                enemy_asset = asset_vectors[
                    str(enemy_item).strip().lower() if enemy_item else "none"
                ]

                row = np.concatenate(
                    [my_bio_clean, self.zero_padding, enemy_bio_clean, enemy_asset]
                )
                row_matrix = np.array([row])

                player_1_block_length = len(my_bio_clean) + len(self.zero_padding)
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

            # Dynamic scaling based on the Gym Leader's level cap
        if level_cap <= 20:  # Early Game (e.g., Roxanne, Brawly)
            req_core_bst = 250
            req_cores = 1
            req_stat_sum = 200
            req_offense = 40
            unevolved_penalty = 0
        elif level_cap <= 40:  # Mid Game (e.g., Wattson, Flannery, Norman)
            req_core_bst = 350
            req_cores = 2
            req_stat_sum = 300
            req_offense = 60
            unevolved_penalty = -100
        else:  # Late Game (e.g., Tate & Liza, Wallace, Elite Four)
            req_core_bst = 450
            req_cores = 2
            req_stat_sum = 380
            req_offense = 75
            unevolved_penalty = -200

        # GA evolution loop
        def generate_unique_team():
            pids = np.random.choice(valid_pool, 6, replace=(len(valid_pool) < 6))
            return [int(pid) for pid in pids]

        population = [generate_unique_team() for _ in range(pop_size)]

        def calculate_fitness(team):
            team_fitness: int = 0

            # Reward having the starter, but allow it to be dropped if it's a massive liability
            team_pids = set(team)
            if starter_id in team_pids:
                team_fitness += 100

            pokemon_usefulness = {p: False for p in team}
            team_has_counter_for_all = True

            bsts = [self.master_df.loc[int(p), "bst"] for p in team]
            # A team must have at least 2 "Core" Pokemon (BST > 450)
            cores = sum(1 for bst in bsts if bst >= req_core_bst)
            if cores < req_cores:
                team_fitness -= 500

            if len(team_pids) < min(6, len(valid_pool)):
                return -99999  # Instantly disqualify duplicate structures

            # Job quota
            if is_themed_battle:
                primary_counters = 0
                secondary_counters = 0
                counter_attack_types = set()

                for my_id in team:
                    my_id_int = int(my_id)
                    hits_primary = False
                    hits_secondary = False

                    for attack_type in my_attack_types_map[my_id_int]:
                        if (
                            dominant_type
                            and constants.GEN3_ATTACK_CHART.get(attack_type, {}).get(
                                dominant_type, 1.0
                            )
                            >= 2
                        ):
                            hits_primary = True
                            counter_attack_types.add(attack_type)
                        if (
                            secondary_type
                            and constants.GEN3_ATTACK_CHART.get(attack_type, {}).get(
                                secondary_type, 1.0
                            )
                            >= 2
                        ):
                            hits_secondary = True

                    if hits_primary:
                        primary_counters += 1
                    if hits_secondary:
                        secondary_counters += 1

                # Enforce Quota: Require 2-3 Primary Counters and 1-2 Secondary Counters
                if primary_counters < 2:
                    team_fitness -= 300
                elif primary_counters > 4:
                    team_fitness -= 150

                if secondary_type and secondary_counters < 1:
                    team_fitness -= 200

                # Diversity bonus for attacking the main threat from multiple angles
                if len(counter_attack_types) > 1:
                    team_fitness += len(counter_attack_types) * 50
            else:
                # Rainbow team
                pass

            for enemy_id, enemy_item in valid_enemy_team:
                enemy_max_counter = 0.0
                e_types = enemy_types_map[int(enemy_id)]

                # Find the best offensive multiplier this team has for this specific enemy
                for my_id in team:
                    row = self.master_df.loc[int(my_id)]
                    score, tip = self._matchup_cache[
                        (int(my_id), int(enemy_id), str(enemy_item))
                    ]  # Multiplies NN Regression result
                    team_fitness += score * 200

                    # Penalty for not being fully evolved
                    if row.get("fully_evolved", 1) == 0:
                        team_fitness += unevolved_penalty

                    # Penalty for level cap violation
                    if row.get("evolution_level", 0) > level_cap:
                        team_fitness -= 100

                    my_id_int = int(my_id)
                    stats = self.master_df.loc[my_id_int, constants.STATS_COLS]

                    if stats.sum() < req_stat_sum:
                        team_fitness -= 50

                    max_offense = max(stats.iloc[1], stats.iloc[3])

                    if max_offense < req_offense:
                        # Exempt the starter from being penalized for low base stats
                        if my_id_int != starter_id:
                            team_fitness -= 300
                    elif max_offense > 100:
                        team_fitness += 20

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
                    team_fitness += 50
                elif enemy_max_counter >= 2.0:
                    team_fitness += 25
                else:
                    # No super effective move found!
                    team_has_counter_for_all = False

            # If this team cannot hit at least one enemy Pokemon for super effective damage
            if not team_has_counter_for_all:
                team_fitness -= 100

            for my_id in team:
                worst_incoming = 1.0
                for e_id in valid_enemy_team:
                    for e_attack_type in enemy_types_map[int(e_id[0])]:
                        current_incoming = 1.0
                        for my_type in my_defensive_types_map[(my_id)]:
                            eff = constants.GEN3_DEFENCE_CHART.get(my_type, {}).get(
                                e_attack_type, 1.0
                            )
                            current_incoming *= eff

                        if current_incoming > worst_incoming:
                            worst_incoming = current_incoming
                # Penalize for weaknesses: 4x is a disaster, 2x is bad
                if worst_incoming >= 4.0:
                    team_fitness -= 400
                elif worst_incoming >= 2.0:
                    team_fitness -= 10

            return team_fitness

        patience = 8
        generations_without_improvement = 0
        overall_best_fitness = -float("inf")

        self.history_max_fitness = []
        self.history_avg_fitness = []

        for gen in tqdm(
            range(generations), desc="Evolving Optimal Counter-Teams", unit="gen"
        ):
            scores = [calculate_fitness(team) for team in population]
            self.history_max_fitness.append(max(scores))
            self.history_avg_fitness.append(sum(scores) / len(scores))
            current_best = max(scores)

            # Early stopping if current_best > overall_best_fitness:
            if current_best > overall_best_fitness:
                overall_best_fitness = current_best
                generations_without_improvement = 0  # Reset patience
            else:
                generations_without_improvement += 1

            if generations_without_improvement >= patience:
                log.info(
                    f"Early stopping triggered at Generation {gen}. No improvement for {patience} generations."
                )
                break

            ranked_indices = np.argsort(scores)[::-1]
            population = [population[i] for i in ranked_indices]
            next_gen = population[: max(2, int(pop_size * 0.2))]

            while len(next_gen) < pop_size:
                p1, p2 = random.sample(population[: len(next_gen)], 2)

                # Crossover logic
                child = p1[:3] + p2[3:]

                if len(set(child)) < 6:
                    # Clean out duplicates and replace randomly from valid pool
                    unique_child = []
                    seen = set()
                    for pid in child:
                        if pid not in seen:
                            unique_child.append(pid)
                            seen.add(pid)
                    while len(unique_child) < 6:
                        rand_pid = int(np.random.choice(valid_pool))
                        if rand_pid not in seen:
                            unique_child.append(rand_pid)
                            seen.add(rand_pid)
                    child = unique_child

                if np.random.rand() < 0.1:  # Mutate Species safely
                    mut_idx = np.random.choice(range(6))
                    current_pids = {p for i, p in enumerate(child) if i != mut_idx}
                    while True:
                        rand_pid = int(np.random.choice(valid_pool))
                        if rand_pid not in current_pids:
                            child[mut_idx] = rand_pid
                            break

                next_gen.append(child)
            population = next_gen

        final_scores = {tuple(t): calculate_fitness(t) for t in population}

        # Filter for Unique Species Compositions
        unique_species_teams = {}
        for team, score in sorted(
            final_scores.items(), key=lambda x: x[1], reverse=True
        ):
            species_signature = tuple(sorted(team))
            if species_signature not in unique_species_teams:
                unique_species_teams[species_signature] = list(team)
            if len(unique_species_teams) == 3:
                break

        # Identify the Gym Leader's lead Pokemon
        enemy_lead_id = valid_enemy_team[0]
        enemy_lead_types = enemy_types_map[int(enemy_lead_id[0])]

        optimized_lead_teams = []
        for team in unique_species_teams.values():

            def sort_key(pkmn_id):
                my_id_int = int(pkmn_id)
                # Base Neural Network Score
                nn_score = self._matchup_cache.get(
                    (my_id_int, enemy_lead_id), (0.0, 0)
                )[0]

                # Tie-Breaker: Type Advantage (Checks if this Pokemon has a super-effective type)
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
    def assign_items_based_on_moves(team_pids: list, master_df: pd.DataFrame):
        """
        Assigns held items based on a Pokémon's stats and innate typing,
        since numerical move damage is not yet available.

        Args:
            team_pids (list): List of Pokémon IDs (pids) in the team.
            master_df (pd.DataFrame): The master DataFrame containing Pokémon data.

        Returns:
            _type_: A dictionary mapping Pokémon IDs to their assigned held items.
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

        # Map Baseline (No Item) Scores
        for (
            my_id,
            my_item,
            enemy_id,
            enemy_item,
        ), cache_data in self._matchup_cache.items():
            score = cache_data[0] if isinstance(cache_data, tuple) else cache_data
            if str(my_item).strip().lower() == "none":
                baseline_scores[(my_id, enemy_id)] = score

        # Calculate Item Lift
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
        recommended_team: list,
        enemy_team: list[int],
        enemy_leader_name: str,
        level_cap: int,
    ) -> list[str]:
        """
        Generates dynamic battle tips based on the recommended team, enemy team, and other contextual information.

        Args:
            recommended_team (list): list of recommended Pokémon IDs (pids) for the player's team.
            enemy_team (list[int]): enemy Pokémon IDs (pids) for the Gym Leader's team.
            enemy_leader_name (str): leader name of the Gym Leader.
            level_cap (int): The maximum level for the battle.

        Returns:
            list[str]: A list of dynamic battle tips.
        """
        leader_title = enemy_leader_name.title()

        # Team Names and types
        team_names = []
        top_player_types = set()
        for idx, my_id in enumerate(recommended_team):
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
        for enemy in enemy_team:
            enemy_id = enemy[0] if isinstance(enemy, tuple) else enemy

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

        enemy_lead = enemy_team[0]
        if isinstance(enemy_lead, tuple):
            enemy_lead_id = enemy_lead[0]
            enemy_lead_item = (
                str(enemy_lead[1]).strip().lower()
                if len(enemy_lead) > 1 and enemy_lead[1]
                else "none"
            )
        else:
            enemy_lead_id = enemy_lead
            enemy_lead_item = "none"

        lead_key = (int(recommended_team[0]), int(enemy_lead_id), enemy_lead_item)

        matchup_data = self._matchup_cache.get(lead_key, (0.0, 0))
        predicted_win_percentage = round(matchup_data[0] * 100, 1)
        tip_class_id = matchup_data[1]

        tactical_mapping = {
            0: "Even Matchup: Player 1 and Player 2 biometrics are closely matched, and scaled type interactions provide no major advantage to either side.",
            1: "Walled & Vulnerable: Player 1 biometrics are too weak to overcome Player 2, a state severely compounded by disadvantageous scaled type interactions.",
            2: "Offensive Advantage: Dominant Player 1 biometrics and highly favorable scaled type interactions allow for a decisive sweep against Player 2.",
        }
        predicted_tactics = tactical_mapping.get(tip_class_id, "Standard Engagement")

        # Prompt
        system_instructions = """You are a Natural Language Generation (NLG) module for a Pokemon AI pipeline.
        Your only job is to translate the provided simulation metrics into exactly THREE concise battle tips.
        Do NOT invent typings, moves, or lore. Use ONLY the data provided.
        Contextual Rule: 'Player 1' always refers to the user's Pokémon, and 'Player 2' always refers to the enemy Gym Leader's Pokémon.

        STRICT FORMATTING RULES:
        - Output exactly three bullet points.
        - DO NOT include introductory text (e.g., "Here are your tips:"). Start immediately with the first bullet.
        - Bullet 1: Recommend deploying the lead Pokemon to counter the Gym's theme using their specific typings.
        - Bullet 2: State the Neural Network's lead advantage percentage AND strictly incorporate the 'Tactical Class' to explain HOW the player should manage biometrics and type interactions.
        - Bullet 3: Explicitly state the target Level Cap and recommend pacing the team to match it.

        YOUR TURN:"""

        data_context = f"""
        [LIVE SIMULATION METRICS]:
        - Enemy Gym Leader: {leader_title}
        - Enemy Gym Theme: {dominant_type}-type
        - Top Player Pokemon: {team_names[0]} and {team_names[1]}
        - Player Innate Typings: {player_types_str}
        - Simulated Lead Win Advantage: {predicted_win_percentage}%
        - Tactical Class: {predicted_tactics}
        - Target Level Cap: {level_cap}
        """

        try:
            raw_text = self._call_llm(system_instructions, data_context)
            ai_tips = [
                line.strip("*•- ")
                for line in raw_text.strip().split("\n")
                if line.strip()
            ]

            if ai_tips:
                return ai_tips[:3]

        except Exception as e:
            log.error(f"LLM inference failed: {e}")

        return [
            f"Deploy {team_names[0]} to counter {leader_title}'s {dominant_type} types.",
            f"The network predicts a {predicted_win_percentage}% advantage. Suggested Tactic: {predicted_tactics}.",
            f"Ensure your team is trained to at least Level {level_cap}.",
        ]

    def _call_llm(self, system_instructions: str, data_context: str) -> str:
        """Calls a hosted LLM (Gemini or Groq/OpenAI-compatible) if configured,
        falling back to local Ollama when running locally."""
        gemini_key = os.getenv("GEMINI_API_KEY")
        if gemini_key:
            model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
            url = (
                f"https://generativelanguage.googleapis.com/v1beta/models/"
                f"{model_name}:generateContent"
            )
            resp = requests.post(
                url,
                params={"key": gemini_key},
                json={
                    "systemInstruction": {"parts": [{"text": system_instructions}]},
                    "contents": [{"parts": [{"text": data_context}]}],
                    "generationConfig": {"temperature": 0.2},
                },
                timeout=15,
            )
            resp.raise_for_status()
            data = resp.json()
            return data["candidates"][0]["content"]["parts"][0]["text"]

        groq_or_llm_key = os.getenv("GROQ_API_KEY") or os.getenv("LLM_API_KEY")
        if groq_or_llm_key:
            base_url = os.getenv(
                "LLM_BASE_URL", "https://api.groq.com/openai/v1/chat/completions"
            )
            model_name = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
            resp = requests.post(
                base_url,
                headers={
                    "Authorization": f"Bearer {groq_or_llm_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": model_name,
                    "messages": [
                        {"role": "system", "content": system_instructions},
                        {"role": "user", "content": data_context},
                    ],
                    "temperature": 0.2,
                },
                timeout=15,
            )
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]["content"]

        # Optional local fallback when running with Ollama installed
        import ollama

        response = ollama.chat(
            model=os.getenv("OLLAMA_MODEL", "llama3"),
            messages=[
                {"role": "system", "content": system_instructions},
                {"role": "user", "content": data_context},
            ],
            options={"temperature": 0.2},
        )
        return response["message"]["content"]

    def plot_optimization_progress(self, opponent: str):
        """
        Generates a line plot showing the Genetic Algorithm's fitness
        improvements across generations.

        Args:
            opponent (str): name of the opponent.
        """
        if not hasattr(self, "history_max_fitness") or not self.history_max_fitness:
            log.warning("No GA history found. Run the genetic algorithm first.")
            return

        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        plt.figure(figsize=(10, 6))

        # Plot the tracked data
        plt.plot(
            self.history_max_fitness,
            label="Max Fitness (Best Team)",
            color="#2ca02c",
            linewidth=2.5,
        )
        plt.plot(
            self.history_avg_fitness,
            label="Average Fitness",
            color="#1f77b4",
            linestyle="--",
            linewidth=1.5,
        )

        # Formatting
        plt.title(
            f"Genetic Algorithm Optimisation Progress vs {opponent.capitalize()}",
            fontsize=14,
            fontweight="bold",
        )
        plt.xlabel("Generation", fontsize=12)
        plt.ylabel("Fitness Score", fontsize=12)
        plt.legend(loc="lower right")
        plt.grid(True, linestyle=":", alpha=0.7)
        plt.tight_layout()

        plt.savefig(self.storage_dir / "ga_optimization_progress.png", dpi=300)
        plt.close()
