import ast
import logging
import re

import numpy as np
import pandas as pd

from src import constants, helper

logging.basicConfig(level=logging.INFO)
log: logging.Logger = logging.getLogger(__name__)


class PokemonDataCleaner:
    def __init__(self, pokemon_file: str):
        self.pokemon_file = pokemon_file

    @staticmethod
    def normalise_text(column: str, df: pd.DataFrame) -> pd.Series:
        """
        Static function to normalise text in a DataFrame column.
        Lowercases, removes punctuation, replaces special characters, and trims whitespace.

        Args:
            column (str): column name to normalise
            df (pd.DataFrame): DataFrame containing the column to normalise

        Returns:
            pd.Series: Normalised column
        """
        return (
            df[column]
            .astype(str)
            .str.lower()
            .str.replace(".", "", regex=False)
            .str.replace(",", "", regex=False)
            .str.replace("-", " ", regex=False)
            .str.replace("'", "", regex=False)
            .str.replace("é", "e", regex=False)
            .str.replace("&", "and", regex=False)
            .str.strip()
        )

    def clean_trainers_and_held_items(self, raw_trainers: list) -> list:
        """
        Cleans and formats the raw trainer data, ensuring that held items are correctly assigned based on Pokémon IDs.

        Args:
            raw_trainers (list): list of raw trainer data extracted from the HTML table

        Returns:
            list: list of cleaned trainer data with held items assigned
        """
        trainers_data: list = self._parse_trainer_data(raw_trainers)

        skipped_first_dusclops: bool = False
        for trainer in trainers_data:
            trainer_key: str = trainer["trainer_name"]
            team_size: int = len(trainer["pokemon_team"])

            for idx, pokemon in enumerate(trainer["pokemon_team"]):
                pid: int = pokemon["pokedex_id"]

                if pid == 356:
                    if not skipped_first_dusclops:
                        skipped_first_dusclops = True
                        continue
                    pokemon["held_item"] = "sitrus berry"

                elif pid in constants.BOSS_ITEMS:
                    if trainer_key == "drake" and idx != team_size - 1:
                        continue
                    pokemon["held_item"] = constants.BOSS_ITEMS[pid]

        return self._add_rivals(trainers_data)

    def _parse_trainer_data(self, raw_trainers: list) -> list:
        """
        Parses the raw trainer data to extract trainer names and their Pokémon teams.

        Args:
            raw_trainers (list): list of raw trainer data extracted from the HTML table

        Returns:
            list: list of dictionaries containing trainer names and their Pokémon teams
        """
        trainer_data: list[dict] = []
        for trainer in raw_trainers:
            trainer_name: str = trainer.find("span", class_="ent-name").text.strip()
            pokemon_team: list[dict] = []
            pokemon_list = trainer.find_all(
                "span", class_="infocard-lg-data text-muted"
            )

            for pokemon in pokemon_list:
                small_tags = pokemon.find_all("small")
                if len(small_tags) >= 2:
                    pokedex_id: int = int(small_tags[0].text.replace("#", "").strip())

                    level: int = int(
                        small_tags[1].text.lower().replace("level", "").strip()
                    )

                    pokemon_team.append(
                        {"pokedex_id": pokedex_id, "pokemon_lvl": level}
                    )

            trainer_data.append(
                {
                    "trainer_name": trainer_name.lower(),
                    "pokemon_team": pokemon_team,
                }
            )
        return trainer_data

    def _add_rivals(self, trainers_data: list) -> list:
        """
        Adds predefined rival trainers to the list of trainers.

        Args:
            trainers_data (list): list of cleaned trainer data

        Returns:
            list: list of trainers with rivals added
        """
        trainers_data.extend(constants.RIVALS)
        return trainers_data

    def clean_asset(self, raw_assets: list) -> pd.DataFrame:
        """
        Cleans and formats the asset data (items or berries) to extract relevant information and convert it into a DataFrame.
        Normalises text columns, fixes text errors, removes unwanted entries and drops unnecessary columns.

        Args:
            raw_assets (list): list of raw asset data extracted from the HTML table

        Returns:
            pd.DataFrame: cleaned and formatted asset data
        """
        asset_df = self._parse_assets_table(raw_assets)

        asset_df = asset_df[
            ~asset_df["name"].str.contains(r"\?", regex=True, na=False)
        ].reset_index(drop=True)

        asset_df["name"] = self.normalise_text("name", asset_df)
        asset_df["description"] = self.normalise_text("description", asset_df)

        asset_df["description"] = asset_df["description"].str.replace(
            r"^p o k e block", "pokeblock", regex=True
        )
        asset_df["description"] = asset_df["description"].str.replace(
            "sp def", "sp_def", regex=False
        )
        asset_df["description"] = asset_df["description"].str.replace(
            "sp atk", "sp_atk", regex=False
        )
        return asset_df.drop(columns=["id"])

    def _parse_assets_table(self, raw_assets: list) -> pd.DataFrame:
        """
        Parses the raw asset data to extract relevant information and convert it into a DataFrame.
        Skips entries that are related to contests descriptions.

        Args:
            raw_assets (list): list of raw asset data extracted from the HTML table

        Returns:
            pd.DataFrame: parsed asset data
        """
        asset_data: list[dict] = []
        for row in raw_assets.find_all("tr")[1:]:
            cells = row.find_all("td")
            if len(cells) >= 4:
                description = cells[3].get_text(" ", strip=True)
                if "contests" in description.lower():
                    continue
                asset_data.append(
                    {
                        "id": cells[0].get_text(" ", strip=True),
                        "name": cells[2].get_text(" ", strip=True),
                        "description": description,
                    }
                )
        return pd.DataFrame(asset_data)

    def clean_abilities(self, raw_abilities: list) -> pd.DataFrame:
        """
        Cleans and formats the ability data to extract relevant information and convert it into a DataFrame.
        Normalises text columns, fixes text errors and drops unnecessary columns.

        Args:
            raw_abilities (list): list of raw ability data extracted from the HTML table

        Returns:
            pd.DataFrame: cleaned and formatted ability data
        """
        abilities_df = self._parse_abilities_table(raw_abilities)

        abilities_df["name"] = self.normalise_text("name", abilities_df)
        abilities_df["description"] = self.normalise_text("description", abilities_df)

        abilities_df["description"] = abilities_df["description"].str.replace(
            "sp attack", "sp_atk", regex=False
        )
        abilities_df["description"] = abilities_df["description"].str.replace(
            "sp atk", "sp_atk", regex=False
        )
        abilities_df["name"] = abilities_df["name"].str.replace(
            "compoundeyes", "compound eyes", regex=False
        )
        abilities_df["name"] = abilities_df["name"].str.replace(
            "lightningrod", "lightning rod", regex=False
        )
        return (
            abilities_df[abilities_df["generation"] == 3]
            .drop(columns=["generation"])
            .reset_index(drop=True)
        )

    def _parse_abilities_table(self, raw_abilities: list) -> pd.DataFrame:
        """
        Parses the raw abilities data to extract relevant information and convert it into a DataFrame.

        Args:
            raw_abilities (list): list of raw ability data extracted from the HTML table

        Returns:
            pd.DataFrame: parsed ability data
        """
        ability_data: list[dict] = []
        for row in raw_abilities.find_all("tr")[1:]:
            cells = row.find_all("td")
            if len(cells) >= 4:
                ability_data.append(
                    {
                        "name": cells[0].get_text(" ", strip=True),
                        "description": cells[2].get_text(" ", strip=True),
                        "generation": int(cells[3].get_text(" ", strip=True)),
                    }
                )
        return pd.DataFrame(ability_data)

    def clean_moves(self, raw_moves: list) -> pd.DataFrame:
        """
        Cleans and formats the move data to extract relevant information and convert it into a DataFrame.
        Normalises text columns, fixes text errors and drops unnecessary columns.

        Args:
            raw_moves (list): list of raw move data extracted from the HTML table

        Returns:
            pd.DataFrame: cleaned and formatted move data
        """
        moves_df = self._parse_moves_table(raw_moves)

        moves_df["name"] = self.normalise_text("name", moves_df)
        moves_df["type"] = self.normalise_text("type", moves_df)
        moves_df["effect"] = self.normalise_text("effect", moves_df)

        moves_df["effect"] = moves_df["effect"].str.replace("2", "two", regex=False)
        moves_df["effect"] = moves_df["effect"].str.replace("3", "three", regex=False)
        moves_df["effect"] = moves_df["effect"].str.replace("4", "four", regex=False)
        moves_df["effect"] = moves_df["effect"].str.replace("5", "five", regex=False)
        return moves_df.drop(columns=["cat"])

    def _parse_moves_table(self, raw_moves: list) -> pd.DataFrame:
        """
        Parses the raw move data to extract relevant information and convert it into a DataFrame.
        Skips moves that are of the "status" category.

        Args:
            raw_moves (list): list of raw move data extracted from the HTML table

        Returns:
            pd.DataFrame: parsed move data
        """
        move_data: list = []
        for row in raw_moves.find_all("tr")[1:]:
            cells = row.find_all("td")
            if len(cells) >= 7:
                effect_text = cells[6].get_text(" ", strip=True)
                if not effect_text:
                    continue
                category_cell = cells[2]
                category = category_cell.get("data-sort-value", "").strip().lower()
                if category == "status":
                    continue
                move_data.append(
                    {
                        "name": cells[0].get_text(" ", strip=True).lower(),
                        "type": cells[1].get_text(" ", strip=True).lower(),
                        "effect": cells[6].get_text(" ", strip=True).lower(),
                        "cat": category,
                    }
                )
        return pd.DataFrame(move_data)

    def clean_pokemon(
        self, abilities_df: pd.DataFrame, moves_df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Cleans and formats the Pokémon data combining information from the abilities and moves datasets.
        Only keeps Pokemon from Pokemon Emerald, Generation 3 and other Pokemon from Gen 1 and 2.
        Reorders columns based on the NEW_COLUMN_ORDER constant.

        Args:
            abilities_df (pd.DataFrame): DataFrame containing ability data
            moves_df (pd.DataFrame): DataFrame containing move data

        Returns:
            pd.DataFrame: cleaned and formatted Pokémon data
        """
        pokemon_df = self._clean_pokemon_base_dataset()
        pokemon_df = self._clean_pokemon_type_two_column(pokemon_df)
        pokemon_df = self._defense_attack_columns(pokemon_df)
        pokemon_df = self._filter_generation_abilities(pokemon_df, abilities_df)
        pokemon_df = self._add_evolution_logic(pokemon_df)
        pokemon_df = self._map_moves_by_type(pokemon_df, moves_df)

        defense_cols = sorted(
            [col for col in pokemon_df.columns if col.startswith("defense_")]
        )
        attack_cols = sorted(
            [col for col in pokemon_df.columns if col.startswith("attack_")]
        )

        new_order = (
            constants.BASE_COLS
            + constants.STATS_COLS
            + defense_cols
            + attack_cols
            + constants.SUFFIX_COLS
        )

        return pokemon_df[new_order]

    def _clean_pokemon_base_dataset(self):
        """
        Cleans the base Pokemon dataset.
        Pokemon from Pokemon Emerald, Generation 3 and other Pokemon from Gen 1 and 2 are kept.
        Adds a flag for unobtainable Pokemon and normalises text columns.
        Removes Fairy type from Type 2 column and cleans identical Type 2 column.

        Returns:
            pd.DataFrame: cleaned and formatted Pokémon data
        """
        pokemon_df: pd.DataFrame = helper.csv_to_df(self.pokemon_file)

        # Rename columns
        pokemon_df = pokemon_df.rename(columns={"pokedex_number": "pid"})
        pokemon_df = pokemon_df.rename(
            columns=lambda x: (
                x.replace("against_", "defense_") if "against_" in x else x
            )
        )
        pokemon_df = pokemon_df.rename(columns={"defense_fight": "defense_fighting"})
        pokemon_df = pokemon_df.drop(columns=["defense_fairy"])

        pokemon_df = pokemon_df[
            (pokemon_df["generation"] == 3)
            | (pokemon_df["pid"].isin(constants.EMERALD_IDS))
        ]
        pokemon_df = pokemon_df.reset_index(drop=True)

        # Flag Unobtainable Pokémon
        pokemon_df["obtainable"] = True

        pokemon_df.loc[
            pokemon_df["pid"].isin(constants.UNOBTAINABLE_IDS), "obtainable"
        ] = False

        # Normalise text columns
        pokemon_df["name"] = self.normalise_text("name", pokemon_df)
        pokemon_df["abilities"] = pokemon_df["abilities"].str.lower()
        pokemon_df["type1"] = self.normalise_text("type1", pokemon_df)
        pokemon_df["type2"] = self.normalise_text("type2", pokemon_df)

        return pokemon_df

    def _clean_pokemon_type_two_column(self, pokemon_df: pd.DataFrame) -> pd.DataFrame:
        """
        Cleans the Type 2 column in the Pokémon DataFrame.
        If Type 1 and Type 2 are identical, Type 2 is set to None.
        Remove Type 2 for specified Pokemon as they didn't have a second type in Gen 3.

        Args:
            pokemon_df (pd.DataFrame): DataFrame containing Pokémon data
        Returns:
            pd.DataFrame: Pokemon DataFrame with cleaned Type 2 column
        """
        # Clean identical Type 2 column
        pokemon_df.loc[
            pokemon_df["type1"] == pokemon_df["type2"],
            "type2",
        ] = None

        # Remove Type 2 for specified Pokemon
        pure_type_gen3_ids = [
            27,  # Sandshrew
            28,  # Sandslash
            37,  # Vulpix
            38,  # Ninetales
        ]
        pokemon_df.loc[pokemon_df["pid"].isin(pure_type_gen3_ids), "type2"] = None

        # Remove Type 2 Fairy
        pokemon_df.loc[pokemon_df["type2"] == "fairy", "type2"] = None
        return pokemon_df

    def _defense_attack_columns(self, pokemon_df: pd.DataFrame) -> pd.DataFrame:
        """
        Defense columns are updated for the Pokemon where Type 2 was removed.
        Attack columns are created.


        Args:
            pokemon_df (pd.DataFrame): DataFrame containing Pokémon data

        Returns:
            pd.DataFrame: Pokemon DataFrame with renamed defense columns
        """
        all_types = constants.TYPE_COLS

        # Defense columns update
        target_ids = [27, 28, 37, 38, 39, 40, 174, 183, 184, 280, 281, 282, 298, 303]
        for atk_type in all_types:
            def_col = f"defense_{atk_type}"

            if def_col in pokemon_df.columns:
                pokemon_df.loc[pokemon_df["pid"].isin(target_ids), def_col] = (
                    pokemon_df.loc[pokemon_df["pid"].isin(target_ids), "type1"]
                    .str.lower()
                    .map(
                        lambda def_type: constants.GEN3_DEFENSE_CHART.get(
                            def_type, {}
                        ).get(atk_type, 1.0)
                    )
                )

        # Attack columns creation
        t1_clean = pokemon_df["type1"]
        t2_clean = pokemon_df["type2"].fillna("")
        for target_type in all_types:
            mult1 = t1_clean.map(
                lambda t: (
                    constants.GEN3_ATTACK_CHART.get(t, {}).get(target_type, 1.0)
                    if t != ""
                    else 0.0
                )
            )

            mult2 = t2_clean.map(
                lambda t: (
                    constants.GEN3_ATTACK_CHART.get(t, {}).get(target_type, 1.0)
                    if t != ""
                    else 1.0
                )
            )
            pokemon_df[f"attack_{target_type}"] = np.maximum(mult1, mult2)

        return pokemon_df

    def _add_evolution_logic(self, pokemon_df: pd.DataFrame) -> pd.DataFrame:
        pokemon_df["family_tree"] = pokemon_df["pid"].map(
            lambda x: constants.EVOLUTION_MAP.get(int(x), {}).get("family_tree", int(x))
        )
        pokemon_df["evolution_level"] = pokemon_df["pid"].map(
            lambda x: constants.EVOLUTION_MAP.get(int(x), {}).get("evolution_level", 0)
        )
        pokemon_df["fully_evolved"] = pokemon_df["pid"].map(
            lambda x: int(
                constants.EVOLUTION_MAP.get(int(x), {}).get("fully_evolved", 1)
            )
        )
        return pokemon_df

    def _map_moves_by_type(
        self, pokemon_df: pd.DataFrame, moves_df: pd.DataFrame
    ) -> pd.DataFrame:
        type_to_attacks = {}
        for _, row in moves_df.iterrows():
            move_type = str(row.get("type", "")).strip().lower()
            move_name = str(row.get("name", "")).strip()

            if move_type and move_name:
                if move_type not in type_to_attacks:
                    type_to_attacks[move_type] = []
                type_to_attacks[move_type].append(move_name)

        def get_attacks_for_pokemon(p_row):
            t1 = str(p_row.get("type1", "")).strip().lower()
            t2 = str(p_row.get("type2", "")).strip().lower()
            combined_attacks = []

            if t1 in type_to_attacks:
                combined_attacks.extend(type_to_attacks[t1])
            if t2 in type_to_attacks and t2 != t1 and t2 not in ["none", "", "nan"]:
                combined_attacks.extend(type_to_attacks[t2])

            return combined_attacks

        pokemon_df["moves"] = pokemon_df.apply(get_attacks_for_pokemon, axis=1)
        return pokemon_df

    def _filter_generation_abilities(
        self, pokemon_df: pd.DataFrame, abilities_df: pd.DataFrame
    ) -> pd.DataFrame:
        pokemon_df["abilities"] = pokemon_df["abilities"].astype(object)
        valid_gen3_abilities = set(abilities_df["name"].str.strip().unique())

        for idx in pokemon_df.index:
            raw_val = pokemon_df.at[idx, "abilities"]
            if isinstance(raw_val, str):
                try:
                    current_list = ast.literal_eval(raw_val)
                except (ValueError, SyntaxError):
                    current_list = re.findall(r"'(.*?)'", raw_val)
            elif isinstance(raw_val, (list, tuple, set, pd.Series)):
                current_list = list(raw_val)
            else:
                current_list = [str(raw_val)]

            filtered_list = []
            for ab in current_list:
                try:
                    candidate = str(ab).strip()
                except Exception:
                    continue
                if candidate in valid_gen3_abilities or candidate == "immunity":
                    filtered_list.append(candidate)
            pokemon_df.at[idx, "abilities"] = str(filtered_list)

        return pokemon_df

    def filter_by_encounter(
        self, pokemon_df: pd.DataFrame, encounter_id: str | None, starter_id: int | None
    ) -> pd.DataFrame:
        if not encounter_id:
            log.info(
                "No specific encounter provided. Defaulting to full pool milestone context."
            )
            filtered_df = pokemon_df.copy()
        else:
            encounter_key = encounter_id.strip().lower()

            if encounter_key not in constants.CATCHABLE_MILESTONES:
                log.warning(
                    f"Encounter '{encounter_key}' not found in config mapping keys. Using full milestone pool."
                )
                filtered_df = pokemon_df.copy()
            else:
                allowed_ids = constants.CATCHABLE_MILESTONES[encounter_key]
                filtered_df = pokemon_df[pokemon_df["pid"].isin(allowed_ids)].copy()

        if starter_id in constants.STARTERS:
            all_starter_groups = constants.STARTERS.keys()
            omitted_ids = []

            for s_key in all_starter_groups:
                if s_key != starter_id:
                    # Collect the unselected starter tracks to throw them out
                    omitted_ids.extend(constants.STARTERS[s_key])

            filtered_df = filtered_df[~filtered_df["pid"].isin(omitted_ids)].copy()
            log.info(
                f"Isolated starter family '{starter_id}'. Dropped unselected lines: {omitted_ids}"
            )

        log.info(f"Final filtered candidate pool contains {len(filtered_df)} records.")
        return filtered_df

    def save_cleaned_datasets(
        self,
        pokemon: pd.DataFrame,
        items: pd.DataFrame,
        berries: pd.DataFrame,
        abilities: pd.DataFrame,
        moves: pd.DataFrame,
        trainers: list,
    ):
        helper.df_to_csv(pokemon, "pokemon_clean")
        helper.df_to_csv(items, "items_clean")
        helper.df_to_csv(berries, "berries_clean")
        helper.df_to_csv(abilities, "abilities_clean")
        helper.df_to_csv(moves, "moves_clean")
        helper.dict_to_json(trainers, "trainers_clean")
