# python -m src.poke_service
import logging
import os
from pathlib import Path

import numpy as np
import pandas as pd

from src import constants, helper
from src.asset_recommender import AssetRecommender
from src.model_inference import load_matchup_model
from src.search_engine import PokemonGeneticOptimizer

logging.basicConfig(level=logging.INFO)
log: logging.Logger = logging.getLogger(__name__)


storage_dir: Path = Path(__file__).resolve().parent.parent / "storage"

# Assets
log.debug("Loading AI assets")
model = load_matchup_model(storage_dir / "matchup_evaluator.keras")


def get_trainer_team_details(
    trainer_name: str,
    trainer_teams_list: list,
    pokemon_df: pd.DataFrame,
    starter_id: int,
    custom_team_ids: list[int] | None = None,
) -> pd.DataFrame:
    """
    Retrieves the details of a trainer's team based on their name and other criteria.

    Args:
        trainer_name (str): list of trainer names to search for.
        trainer_teams_list (list): list of trainer team dictionaries containing team details.
        pokemon_df (pd.DataFrame): Pokemon dataframe
        starter_id (int): The Pokedex ID of the chosen starter
        custom_team_ids (list[int] | None, optional): A list of Pokedex IDs for the custom team. Defaults to None.

    Returns:
        pd.DataFrame: A DataFrame containing the details of the requested trainer's team.
    """
    target_name = str(trainer_name).strip().lower()

    # Custom
    if target_name == "custom":
        if not custom_team_ids:
            log.error(
                "Trainer name set to 'custom' but no custom_team_ids list was provided"
            )
            raise ValueError(
                "A list of Pokedex IDs must be supplied when requesting a 'custom' team"
            )
        pokemon_team_list = [{"pokedex_id": int(pid)} for pid in custom_team_ids]

    # May / Brandon
    elif "rival" in target_name:
        trainer_data = None
        for item in constants.RIVALS:
            if item.get("trainer_name", "").strip().lower() == target_name:
                trainer_data = item
                break

        if not trainer_data:
            log.error(f"Failed to find data for: '{trainer_name}'")
            raise ValueError(f"'{trainer_name}' data not found")

        pokemon_team_list = [
            slot
            for slot in trainer_data["pokemon_team"]
            if slot.get("player_starter_dependency") == starter_id
        ]
        log.info(f"Rival team sorted for for starter: {starter_id}")

    # Gym Leaders / Elite Four / Champion
    else:
        trainer_data = None
        for item in trainer_teams_list:
            if item.get("trainer_name", "").strip().lower() == target_name:
                trainer_data = item
                break

        if not trainer_data:
            log.error(f"Failed to find trainer profile for: '{trainer_name}'")
            raise ValueError(
                f"Trainer '{trainer_name}' could not be discovered inside the database."
            )

        pokemon_team_list = trainer_data["pokemon_team"]

    # Merge trainers team with pokemon_df
    indexed_pokemon = (
        pokemon_df.set_index("pid", drop=False)
        if "pid" in pokemon_df.columns
        else pokemon_df
    )

    team_rows = []
    for slot in pokemon_team_list:
        pid = slot.get("pokedex_id")

        if pid not in indexed_pokemon.index:
            log.warning(f"Pokedex ID {pid} missing in pokedex_df")
            continue

        pokemon_stats = indexed_pokemon.loc[pid].copy()

        if isinstance(pokemon_stats, pd.DataFrame):
            pokemon_stats = pokemon_stats.iloc[0]

        row_dict = pokemon_stats.to_dict()

        row_dict.update(slot)
        team_rows.append(row_dict)

    result_df = pd.DataFrame(team_rows)

    if result_df.empty:
        return pd.DataFrame(columns=["pokedex_id", "pokemon_lvl", "held_item"])

    front_cols = ["pokedex_id", "pokemon_lvl", "held_item"]
    front_cols = [col for col in front_cols if col in result_df.columns]
    other_cols = [col for col in result_df.columns if col not in front_cols]

    return result_df[front_cols + other_cols]


def _get_average_level(encounter_id: str) -> int | None:
    """
    Gets the average level of a trainer's team based on the encounter ID.

    Args:
        encounter_id (str): The encounter ID for which to get average level.

    Returns:
        int | None: The average level of the trainer's team, or None if not found.
    """
    try:
        opponent_data = helper.json_to_dict("trainers_clean")

        for trainer in opponent_data:
            if trainer.get("trainer_name") == encounter_id.lower():
                levels = [p.get("pokemon_lvl") for p in trainer.get("pokemon_team", [])]
                return round(np.mean(levels)) if levels else None

        return None
    except Exception as e:
        log.error(
            f"Error occurred while fetching average level for encounter '{encounter_id}': {e}"
        )
        return None


def filter_by_encounter(
    pokemon_df: pd.DataFrame, encounter_id: str, starter_id: int
) -> tuple[pd.DataFrame, int]:
    """
    Filters the Pokemon based on a game milestone and selected starter.

    Args:
        pokemon_df (pd.DataFrame): Pokemon data
        starter_id (int): The Pokedex ID of the chosen starter
            Unselected starter families will be removed from the pool
        encounter_id (str | None): The milestone key (gym battle) to filter catchable Pokémon
            If None, defaults to the full pool

    Returns:
        pd.DataFrame: filtered pokemon_df of available Pokemon
    """
    base_df = pokemon_df[pokemon_df["obtainable"]].copy()
    if encounter_id == "custom":
        log.info("Custom encounter provided. Defaulting to full pool milestone context")
        filtered_df = base_df.copy()

    else:
        encounter_key = encounter_id.strip().lower()
        if encounter_key in ["sidney", "phoebe", "glacia", "drake", "wallace"]:
            encounter_key = "elite four"

        if encounter_key not in constants.CATCHABLE_MILESTONES:
            log.warning(
                f"Encounter '{encounter_key}' not found in config mapping keys. Using full milestone pool."
            )
            filtered_df = base_df.copy()
        else:
            allowed_ids = constants.CATCHABLE_MILESTONES[encounter_key]
            filtered_df = base_df[base_df["pid"].isin(allowed_ids)].copy()

    avg_opponent_level = _get_average_level(encounter_id)
    log.info(f"Average opponent level: {avg_opponent_level}")

    level_cap = (avg_opponent_level + 2) if avg_opponent_level is not None else None
    # Consider only starter and its evolutions
    if starter_id in constants.STARTERS:
        all_starter_groups = constants.STARTERS.keys()
        omitted_ids = []

        for s_key in all_starter_groups:
            if s_key != starter_id:
                omitted_ids.extend(constants.STARTERS[s_key])

        filtered_df = filtered_df[~filtered_df["pid"].isin(omitted_ids)].copy()
        log.info(f"Dropping {omitted_ids} pokemon_ids")

    # Enrich the filtered dataframe with evolution metadata and prune within that pool.
    filtered_df = filtered_df.copy()
    filtered_df["family_tree"] = filtered_df["pid"].map(
        lambda x: constants.EVOLUTION_MAP.get(x, {}).get("family_tree", x)
    )
    filtered_df["evolution_level"] = filtered_df["pid"].map(
        lambda x: constants.EVOLUTION_MAP.get(x, {}).get("evolution_level", 0)
    )
    filtered_df["fully_evolved"] = filtered_df["pid"].map(
        lambda x: int(constants.EVOLUTION_MAP.get(x, {}).get("fully_evolved", 1))
    )

    stats_cols = [col for col in constants.STATS_COLS if col in filtered_df.columns]
    if stats_cols:
        filtered_df["bst"] = filtered_df[stats_cols].sum(axis=1)
    else:
        filtered_df["bst"] = 0

    pruned_ids = []

    for _, family in filtered_df.groupby("family_tree"):
        viable = (
            family
            if level_cap is None
            else family[family["evolution_level"] <= level_cap]
        )

        if viable.empty:
            continue

        fully_evolved = viable[viable["fully_evolved"] == 1]

        if not fully_evolved.empty:
            pruned_ids.append(int(fully_evolved.iloc[0]["pid"]))
        else:
            best_stage = viable.loc[viable["bst"].idxmax()]
            pruned_ids.append(int(best_stage["pid"]))

    filtered_df = filtered_df[filtered_df["pid"].isin(pruned_ids)].copy()

    log.info(f"Available Pokemon pool contains {len(filtered_df)} records")
    return filtered_df, level_cap


def run_team_generation_pipeline(
    starter_id: int, encounter_id: str, custom: list[int] | None = None
) -> dict:
    """
    Runs the team generation pipeline based on the provided starter ID, encounter ID, and optional custom team.

    Args:
        starter_id (int): The Pokedex ID of the chosen starter
        encounter_id (str): The encounter ID for which to generate a team
        custom (list[int] | None, optional): A list of Pokedex IDs for the custom team. Defaults to None.

    Returns:
        dict: A dictionary containing the details of the generated team.
    """
    pokemon_df = helper.csv_to_df("pokemon_clean")
    types_df = helper.csv_to_df("types_encoded")
    master_df = helper.csv_to_df("master")
    trainers_data = helper.json_to_dict("trainers_clean")

    pokemon_clean_track = pokemon_df.reset_index(drop=True)
    types_clean_track = types_df.reset_index(drop=True)
    pokemon_df = pd.concat([pokemon_clean_track, types_clean_track], axis=1)
    pokemon_df = pokemon_df.loc[:, ~pokemon_df.columns.duplicated()]

    feature_cols = [
        col
        for col in master_df.columns
        if col.startswith("ability_") or col.startswith("move_") or col == "pid"
    ]
    features_sub = master_df[feature_cols]
    pokemon_df = pd.merge(pokemon_df, features_sub, on="pid", how="left")

    pokemon_df["pid"] = pokemon_df["pid"].astype(int)
    pokemon_df = pokemon_df.set_index("pid", drop=False)

    moves_tfidf = helper.csv_to_df("moves_vect")
    items_tfidf = helper.csv_to_df("items_vect")
    berries_tfidf = helper.csv_to_df("berries_vect")

    moves_tfidf = moves_tfidf.select_dtypes(include=["number"])
    items_tfidf = items_tfidf.select_dtypes(include=["number"])
    berries_tfidf = berries_tfidf.select_dtypes(include=["number"])

    moves_raw = helper.csv_to_df("moves_clean")
    items_raw = helper.csv_to_df("items_clean")
    berries_raw = helper.csv_to_df("berries_clean")

    move_names = moves_raw["name"].astype(str).str.strip().str.lower().tolist()
    item_names = items_raw["name"].astype(str).str.strip().str.lower().tolist()
    berry_names = berries_raw["name"].astype(str).str.strip().str.lower().tolist()

    moves_tfidf.index = move_names
    items_tfidf.index = item_names
    berries_tfidf.index = berry_names

    combined_names = item_names + berry_names
    combined_assets_df = pd.concat([items_tfidf, berries_tfidf], axis=0)
    combined_assets_df.index = combined_names

    available_items = combined_assets_df.index.unique().tolist()
    if "none" not in available_items:
        available_items.append("none")

    available_pokemon_df, level_cap = filter_by_encounter(
        pokemon_df, encounter_id, starter_id
    )

    opponent_team_df = get_trainer_team_details(
        encounter_id, trainers_data, pokemon_df, starter_id, custom
    )

    log.info(f"Battling '{encounter_id}' with: {opponent_team_df['name'].tolist()}")

    # First battle logic remains unchanged
    if encounter_id.lower() == "rival1":
        starter_data = pokemon_df.loc[starter_id]
        starter_name = starter_data["name"].capitalize()
        starter_type = str(starter_data["type1"]).capitalize()

        return {
            "teams": [
                {
                    "name": "Your Starter",
                    "team": [
                        {
                            "name": starter_name,
                            "type": [starter_type],
                            "pokedexId": str(starter_id),
                        }
                    ],
                }
            ],
            "items": ["Potion"],
            "berries": ["You don't have any berries just yet"],
            "tips": ["It's your first battle, you got this!"],
        }

    available_pool_ids = available_pokemon_df["pid"].astype(int).tolist()
    if os.getenv("SAVE_DEBUG_ARTIFACTS") == "1":
        helper.df_to_csv(available_pokemon_df, "pool")

    enemy_team = []
    item_col = "item" if "item" in opponent_team_df.columns else "held_item"

    for _, row in opponent_team_df.iterrows():
        e_name = str(row.get("name", "")).strip().lower()
        e_item = str(row.get(item_col, "none")).strip().lower()
        if pd.isna(e_item) or not e_item:
            e_item = "none"

        match_rows = pokemon_df[pokemon_df["name"].str.lower() == e_name]
        if not match_rows.empty:
            enemy_pokedex_id = int(match_rows.iloc[0]["pid"])
            enemy_team.append((enemy_pokedex_id, e_item))
        else:
            p_id = row.get("pokedex_id", row.get("pid"))
            if pd.notna(p_id):
                enemy_team.append((int(p_id), e_item))

    log.info("Creating counter team")

    pokemon_df = pokemon_df.copy()
    bst_series = pokemon_df[constants.STATS_COLS].sum(axis=1).rename("bst")
    pokemon_df = pd.concat([pokemon_df, bst_series], axis=1)

    optimizer = PokemonGeneticOptimizer(
        model=model,
        master_df=pokemon_df,
        combined_assets_df=combined_assets_df,
    )
    top_teams = optimizer.run_genetic_algorithm(
        available_pool=available_pool_ids,
        enemy_team=enemy_team,
        starter_id=starter_id,
    )
    if os.getenv("SAVE_DEBUG_ARTIFACTS") == "1":
        optimizer.plot_optimization_progress(opponent=encounter_id)

    best_team = top_teams[0] if top_teams else []

    ai_battle_tips = optimizer.generate_dynamic_battle_tips(
        recommended_team=best_team,
        enemy_team=enemy_team,
        enemy_leader_name=encounter_id,
        level_cap=level_cap,
    )

    recommender = AssetRecommender(
        moves_vect=moves_tfidf, items_vect=items_tfidf, berries_vect=berries_tfidf
    )

    rec_items = []
    rec_berries = []

    if best_team and enemy_team:
        my_team_pids = [int(p) for p in best_team]

        ace_pid, ace_item = enemy_team[-1]

        raw_recs = recommender.recommend_assets(
            opponent_pid=ace_pid,
            pokemon_df=pokemon_df,
            my_team_pids=my_team_pids,
            opponent_held_item=ace_item,
            top_n=8,
        )

        for rec in raw_recs:
            if rec in item_names:
                rec_items.append(rec.title())
            elif rec in berry_names:
                rec_berries.append(rec.title())

    if not rec_items:
        rec_items = ["Hyper Potion", "Revive"]
    if not rec_berries:
        rec_berries = ["Sitrus Berry", "Lum Berry"]

    payload_teams = []
    indexed_lookup = pokemon_df.set_index("pid", drop=False)
    tier_labels = ["Most Optimal", "2nd Best Option", "3rd Best Option"]

    for idx, team_ids in enumerate(top_teams):
        team_members = []
        for pid in team_ids:
            pid_int = int(pid)
            meta = indexed_lookup.loc[pid_int]
            if isinstance(meta, pd.DataFrame):
                meta = meta.iloc[0]

            types_list = []
            types_list.append(str(meta["type1"]).capitalize())
            if pd.notna(meta.get("type2")):
                types_list.append(str(meta["type2"]).capitalize())

            team_members.append(
                {
                    "name": str(meta.get("name", "Unknown")).capitalize(),
                    "type": types_list,
                    "pokedexId": str(pid),
                }
            )
        payload_teams.append(
            {
                "name": tier_labels[idx]
                if idx < len(tier_labels)
                else f"Option {idx + 1}",
                "team": team_members,
            }
        )

    result = {
        "teams": payload_teams,
        "items": rec_items,
        "berries": rec_berries,
        "tips": ai_battle_tips,
    }

    log.info(result)
    return result


# run_team_generation_pipeline(252, "glacia")
