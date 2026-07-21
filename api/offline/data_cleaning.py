import logging
import re

import numpy as np
import pandas as pd

from src import constants, helper

logging.basicConfig(level=logging.INFO)
log: logging.Logger = logging.getLogger(__name__)


class TrainerCleaner:
    """Handles the cleaning and parsing of trainer HTML data."""

    def clean(self, raw_trainers: list) -> list:
        """
        Cleans and formats the raw trainer data, ensuring that held items are correctly assigned based on Pokémon IDs.

        Args:
            raw_trainers (list): list of raw trainer data extracted from the HTML table

        Returns:
            list: list of cleaned trainer data with held items assigned
        """
        trainers_data: list = self._parse_trainers(raw_trainers)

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

    def _parse_trainers(self, raw_trainers: list) -> list:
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


class AssetCleaner:
    """Handles parsing and NLP vocabulary normalization for Moves, Items, and Berries."""

    def clean_assets(self, raw_assets: list) -> pd.DataFrame:
        """
        Cleans and formats the asset data (items or berries) to extract relevant information and convert it into a DataFrame.
        Normalises text columns, fixes text errors, removes unwanted entries and drops unnecessary columns.

        Args:
            raw_assets (list): list of raw asset data extracted from the HTML table

        Returns:
            pd.DataFrame: cleaned and formatted asset data
        """
        asset_df = self._parse_assets(raw_assets)
        asset_df = asset_df[
            ~asset_df["name"].str.contains(r"\?", regex=True, na=False)
        ].copy()

        asset_df["name"] = helper.normalise_text("name", asset_df)
        asset_df["description"] = helper.normalise_text("description", asset_df)

        asset_df = self._change_assets_vocab(asset_df)

        return asset_df.drop(columns=["id"]).reset_index(drop=True)

    def clean_moves(self, raw_moves: list) -> pd.DataFrame:
        """
        Cleans and formats the move data to extract relevant information and convert it into a DataFrame.
        Normalises text columns, fixes text errors and drops unnecessary columns.

        Args:
            raw_moves (list): list of raw move data extracted from the HTML table

        Returns:
            pd.DataFrame: cleaned and formatted move data
        """
        moves_df = self._parse_moves(raw_moves)

        moves_df["name"] = helper.normalise_text("name", moves_df)
        moves_df["type"] = helper.normalise_text("type", moves_df)
        moves_df["effect"] = helper.normalise_text("effect", moves_df)

        moves_df = self._change_moves_vocab(moves_df)

        return moves_df.drop(columns=["cat"])

    def _parse_assets(self, raw_assets: list) -> pd.DataFrame:
        """
        Parses the raw asset data to extract relevant information and convert it into a DataFrame.
        Skips entries that are related to contests descriptions.

        Args:
            raw_assets (list): list of raw asset data extracted from the HTML table

        Returns:
            pd.DataFrame: parsed asset data
        """
        skip_pattern = re.compile(
            r"contests|ingredient|friendly|wild|sold|sell|evolve|escape|mail|"
            r"cave|lovely|glare|strike|friendship|flinching|money|evolution|"
            r"box|chanseys|dittos|cubone|farfetchds|strange|level|exp|critical",
            re.IGNORECASE,
        )
        skip_names = {"choice band", "metal powder"}

        asset_data: list[dict] = []

        for row in raw_assets.find_all("tr")[1:]:
            cells = row.find_all("td")
            if len(cells) < 4:
                continue

            name = cells[2].get_text(" ", strip=True)

            if name.lower() in skip_names:
                continue

            description = cells[3].get_text(" ", strip=True)

            if skip_pattern.search(description):
                continue

            asset_data.append(
                {
                    "id": cells[0].get_text(" ", strip=True),
                    "name": name,
                    "description": description,
                }
            )

        return pd.DataFrame(asset_data)

    def _change_assets_vocab(
        self, df: pd.DataFrame, column_name: str = "description"
    ) -> pd.DataFrame:
        """
        Change words for synonyms to help improve the performance of the TF-IDF similarity finder for
        Asset recommendation.

        Args:
            df (pd.DataFrame): df to update
            column_name (str, optional): Defaults to "description".

        Returns:
            pd.DataFrame: updated df.
        """
        replacements = {
            r"awakens(?:\s+(?:a\s+)?sleeping)?": "heals sleep",
            r"(?:a\s+)?po(?:is|si)on(?:ed|ing)?": "poison",
            r"defrosts pokemon|defrosts a frozen": "heals freeze",
            r"paralyzed": "paralysis",
            r"^.*?\bthat\b\s*": "",
            r"(?i)(?:of\s+a\s+)?pokemon(?:\s+of\s+a)?": "",
            r" s ": " of ",
            r"a hold item that |hold item:": "",
            r"sp def": "sp_def",
            r"sp atk": "sp_atk",
        }

        df[column_name] = df[column_name].replace(replacements, regex=True)

        df[column_name] = (
            df[column_name].str.replace(r"\s+", " ", regex=True).str.strip()
        )

        return df

    def _parse_moves(self, raw_moves: list) -> pd.DataFrame:
        """
        Parses the raw move data to extract relevant information and convert it into a DataFrame.
        Skips moves that are of the "status" category.

        Args:
            raw_moves (list): list of raw move data extracted from the HTML table

        Returns:
            pd.DataFrame: parsed move data
        """
        move_data: list[dict] = []

        for row in raw_moves.find_all("tr")[1:]:
            cells = row.find_all("td")

            # Early exits
            if len(cells) < 7:
                continue

            effect_text = cells[6].get_text(" ", strip=True)
            if not effect_text:
                continue

            category = cells[2].get("data-sort-value", "").strip().lower()
            if category == "status":
                continue

            move_data.append(
                {
                    "name": cells[0].get_text(" ", strip=True).lower(),
                    "type": cells[1].get_text(" ", strip=True).lower(),
                    "effect": effect_text.lower(),
                    "cat": category,
                }
            )

        return pd.DataFrame(move_data)

    def _change_moves_vocab(
        self, df: pd.DataFrame, column_name: str = "effect"
    ) -> pd.DataFrame:
        # Pandas applies these in order. Specific phrases go first, general cleanup goes last.
        replacements = {
            r"\b2\b": "two",
            r"\b3\b": "three",
            r"\b4\b": "four",
            r"\b5\b": "five",
            r"power doubles if user.*": "power doubles if user has status problem",
            r"(?:may\s+)?(?:badly\s+)?poison\s+opponent": "inflicts poison",
            r"(?:may\s+)?burn\s+opponent": "inflicts burn",
            r"(?:may\s+)?paralyze\s+opponent": "inflicts paralysis",
            r"(?:may\s+)?confuse\s+opponent": "inflicts confusion",
            r"paralysis opponent": "inflicts paralysis",
            r"special attack": "sp_atk",
            r"special defense": "sp_def",
            r"\blowers?\s+users?\b": "lowers users stat",
            r"\blowers?\s+opponents?\b": "lowers opponents",
            r"\braises?\b": "raises",
            r"paralyzed?|is paralysis": "paralysis",
            r"poisoned": "poison",
            r"burned": "burn",
            r"\bmay\b": "",
            r"\bsharply\b": "",
            r"\bbadly\b": "",
        }

        df[column_name] = df[column_name].replace(replacements, regex=True)

        df[column_name] = (
            df[column_name].str.replace(r"\s+", " ", regex=True).str.strip()
        )

        return df


class PokemonCleaner:
    """
    Orchestrates the cleaning, formatting, and normalization of raw Pokémon Emerald data.
    """

    def __init__(self, pokemon_file: str):
        """
        Initialises the cleaning with the pokemon file name.

        Args:
            pokemon_file (str): name of the pokemon file
        """
        self.pokemon_file = pokemon_file

    def clean_pokemon(self, moves_df: pd.DataFrame) -> pd.DataFrame:
        """
        Cleans and formats the Pokémon data combining information from the moves datasets.
        Only keeps Pokemon from Pokemon Emerald, Generation 3 and other Pokemon from Gen 1 and 2.
        Reorders columns based on the NEW_COLUMN_ORDER constant.

        Args:
            moves_df (pd.DataFrame): DataFrame containing move data

        Returns:
            pd.DataFrame: cleaned and formatted Pokémon data
        """

        def _reorder_columns(df: pd.DataFrame) -> pd.DataFrame:
            """
            Local helper to calculate and apply final column ordering.

            Args:
                df (pd.DataFrame): pokemon_df

            Returns:
                pd.DataFrame: dataframe with ordered columns
            """
            defense_cols = sorted(
                [col for col in df.columns if col.startswith("defense_")]
            )
            attack_cols = sorted(
                [col for col in df.columns if col.startswith("attack_")]
            )

            new_order = (
                constants.BASE_COLS
                + constants.STATS_COLS
                + defense_cols
                + attack_cols
                + constants.SUFFIX_COLS
            )
            return df[new_order]

        return (
            self._clean_base_dataset()
            .pipe(self._clean_type_columns)
            .pipe(self._interaction_columns)
            .pipe(self._add_evolution_logic)
            .pipe(self._map_moves_by_type, moves_df=moves_df)
            .pipe(_reorder_columns)
        )

    def _clean_base_dataset(self):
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
        pokemon_df["name"] = helper.normalise_text("name", pokemon_df)
        pokemon_df["type1"] = helper.normalise_text("type1", pokemon_df)
        pokemon_df["type2"] = helper.normalise_text("type2", pokemon_df)

        return pokemon_df

    def _clean_type_columns(self, pokemon_df: pd.DataFrame) -> pd.DataFrame:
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

    def _interaction_columns(self, pokemon_df: pd.DataFrame) -> pd.DataFrame:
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
        """
        Maps evolutionary data to the Pokémon DataFrame using predefined constants.

        Args:
            pokemon_df (pd.DataFrame): Pokémon data

        Returns:
            pd.DataFrame: updated DataFrame with 'family_tree', 'evolution_level',
            and 'fully_evolved' columns
        """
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
        """
        Assigns a list of potential moves to each Pokémon based on their typing.

        Matches the Type 1 and Type 2 against the types of moves.

        Args:
            pokemon_df (pd.DataFrame): Pokemon data
            moves_df (pd.DataFrame): moves data

        Returns:
            pd.DataFrame: Updated pokemon_df with a 'moves' column containing lists of attack names
        """
        type_to_attacks = {}
        for _, row in moves_df.iterrows():
            move_type = str(row.get("type", "")).strip().lower()
            move_name = str(row.get("name", "")).strip()

            if move_type and move_name:
                if move_type not in type_to_attacks:
                    type_to_attacks[move_type] = []
                type_to_attacks[move_type].append(move_name)

        def _get_attacks_for_pokemon(p_row: pd.Series) -> list:
            """
            Extracts and combines all valid moves for a single Pokémon based on its types.

            Args:
                p_row (pd.Series): row from pokemon_df

            Returns:
                list: list of attack names corresponding to the type
            """
            t1 = str(p_row.get("type1", "")).strip().lower()
            t2 = str(p_row.get("type2", "")).strip().lower()
            combined_attacks = []

            if t1 in type_to_attacks:
                combined_attacks.extend(type_to_attacks[t1])
            if t2 in type_to_attacks and t2 != t1 and t2 not in ["none", "", "nan"]:
                combined_attacks.extend(type_to_attacks[t2])

            return combined_attacks

        pokemon_df["moves"] = pokemon_df.apply(_get_attacks_for_pokemon, axis=1)
        return pokemon_df


class DataCleaner:
    """Manages the execution flow of all data cleaners."""

    def __init__(self, pokemon_file: str):
        """
        Initialises the cleaners.

        Args:
            pokemon_file (str): pokemon file name
        """
        self.trainer_cleaner = TrainerCleaner()
        self.asset_cleaner = AssetCleaner()
        self.pokemon_cleaner = PokemonCleaner(pokemon_file)

    def run(
        self, trainers_raw: list, items_raw: list, berries_raw: list, moves_raw: list
    ) -> tuple:
        """
        Executes the complete data cleaning for all datasets.

        Args:
            trainers_raw (list): raw HTML data for trainers
            items_raw (list): raw HTML data for items
            berries_raw (list): raw HTML data for berries
            moves_raw (list): raw HTML data for moves

        Returns:
            tuple: tuple containing the cleaned data structures
        """
        log.info("Starting Data Pipeline Execution...")

        trainers_data = self.trainer_cleaner.clean(trainers_raw)
        items_df = self.asset_cleaner.clean_assets(items_raw)
        berries_df = self.asset_cleaner.clean_assets(berries_raw)
        moves_df = self.asset_cleaner.clean_moves(moves_raw)
        pokemon_df = self.pokemon_cleaner.clean_pokemon(moves_df)

        self._save_cleaned_datasets(
            pokemon_df, items_df, berries_df, moves_df, trainers_data
        )

        return pokemon_df, items_df, berries_df, moves_df, trainers_data

    def _save_cleaned_datasets(
        self,
        pokemon: pd.DataFrame,
        items: pd.DataFrame,
        berries: pd.DataFrame,
        moves: pd.DataFrame,
        trainers: list,
    ):
        """
        Exports all cleaned datasets to their respective storage formats (CSV or JSON).

        Args:
            pokemon (pd.DataFrame): cleaned pokemon df
            items (pd.DataFrame): cleaned items df
            berries (pd.DataFrame): cleaned berries df
            moves (pd.DataFrame): cleaned moves df
            trainers (list): cleaned trainers dict
        """
        helper.df_to_csv(pokemon, "pokemon_clean")
        helper.df_to_csv(items, "items_clean")
        helper.df_to_csv(berries, "berries_clean")
        helper.df_to_csv(moves, "moves_clean")
        helper.dict_to_json(trainers, "trainers_clean")
