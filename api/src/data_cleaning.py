import ast
import logging
import re

import pandas as pd

from src import constants, helper

logging.basicConfig(level=logging.INFO)
log: logging.Logger = logging.getLogger(__name__)


class PokemonDataCleaner:
    def __init__(self, pokemon_file: str):
        self.pokemon_file = pokemon_file

    @staticmethod
    def normalise_text(column: str, df: pd.DataFrame) -> pd.Series:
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
        trainers_data: list[dict] = []
        for index, trainer in enumerate(raw_trainers, start=1):
            trainer_name: str = trainer.find("span", class_="ent-name").text.strip()
            pokemon_team: list[dict] = []
            pokemon_list = trainer.find_all(
                "span", class_="infocard-lg-data text-muted"
            )

            for pokemon in pokemon_list:
                pokedex_id: int = int(
                    pokemon.find_all("small")[0].text.replace("#", "").strip()
                )
                level: int = int(
                    pokemon.find_all("small")[1]
                    .text.strip()
                    .lower()
                    .replace("level", "")
                )
                pokemon_team.append({"pokedex_id": pokedex_id, "pokemon_lvl": level})

            trainers_data.append(
                {
                    "trainer_name": trainer_name.lower(),
                    "pokemon_team": pokemon_team,
                }
            )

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

    def _add_rivals(self, trainers_data: list) -> list[dict]:
        trainers_data.extend(constants.RIVALS)
        return trainers_data

    def _parse_assets_table(self, table) -> pd.DataFrame:
        extracted: list[dict] = []
        for row in table.find_all("tr")[1:]:
            cells = row.find_all("td")
            if len(cells) >= 4:
                description = cells[3].get_text(" ", strip=True)
                if "contests" in description.lower():
                    continue
                extracted.append(
                    {
                        "id": cells[0].get_text(" ", strip=True),
                        "name": cells[2].get_text(" ", strip=True),
                        "description": description,
                    }
                )
        return pd.DataFrame(extracted)

    def clean_items(self, items_table) -> pd.DataFrame:
        items_df = self._parse_assets_table(items_table)
        items_df = items_df[
            ~items_df["name"].str.contains(r"\?", regex=True, na=False)
        ].reset_index(drop=True)
        items_df["name"] = self.normalise_text("name", items_df)
        items_df["description"] = self.normalise_text("description", items_df)
        items_df["description"] = items_df["description"].str.replace(
            "sp def", "sp_def", regex=False
        )
        items_df["description"] = items_df["description"].str.replace(
            "sp atk", "sp_atk", regex=False
        )
        return items_df.drop(columns=["id"])

    def clean_berries(self, berries_table) -> pd.DataFrame:
        berries_df = self._parse_assets_table(berries_table)
        berries_df["name"] = self.normalise_text("name", berries_df)
        berries_df["description"] = self.normalise_text("description", berries_df)
        berries_df["description"] = berries_df["description"].str.replace(
            r"^p o k e block", "pokeblock", regex=True
        )
        berries_df["description"] = berries_df["description"].str.replace(
            "sp def", "sp_def", regex=False
        )
        berries_df["description"] = berries_df["description"].str.replace(
            "sp atk", "sp_atk", regex=False
        )
        return berries_df.drop(columns=["id"])

    def clean_abilities(self, table_element) -> pd.DataFrame:
        extracted: list[dict] = []
        for row in table_element.find_all("tr")[1:]:
            cells = row.find_all("td")
            if len(cells) >= 4:
                extracted.append(
                    {
                        "name": cells[0].get_text(" ", strip=True),
                        "description": cells[2].get_text(" ", strip=True),
                        "generation": int(cells[3].get_text(" ", strip=True)),
                    }
                )
        abilities_df = pd.DataFrame(extracted)
        abilities_df["name"] = self.normalise_text("name", abilities_df)
        abilities_df["description"] = self.normalise_text("description", abilities_df)
        abilities_df["description"] = abilities_df["description"].str.replace(
            "sp attack", "sp_atk", regex=False
        )
        abilities_df["description"] = abilities_df["description"].str.replace(
            "sp atk", "sp_atk", regex=False
        )

        # Fix abilities names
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

    def clean_moves(self, table_element) -> pd.DataFrame:
        extracted: list[dict] = []
        for row in table_element.find_all("tr")[1:]:
            cells = row.find_all("td")
            if len(cells) >= 7:
                effect_text = cells[6].get_text(" ", strip=True)
                if not effect_text:
                    continue
                category_cell = cells[2]
                category = category_cell.get("data-sort-value", "").strip().lower()
                if category == "status":
                    continue
                extracted.append(
                    {
                        "name": cells[0].get_text(" ", strip=True).lower(),
                        "type": cells[1].get_text(" ", strip=True).lower(),
                        "effect": cells[6].get_text(" ", strip=True).lower(),
                        "cat": category,
                    }
                )

        moves_df = pd.DataFrame(extracted)
        moves_df["name"] = self.normalise_text("name", moves_df)
        moves_df["type"] = self.normalise_text("type", moves_df)
        moves_df["effect"] = self.normalise_text("effect", moves_df)

        moves_df["effect"] = moves_df["effect"].str.replace("2", "two", regex=False)
        moves_df["effect"] = moves_df["effect"].str.replace("3", "three", regex=False)
        moves_df["effect"] = moves_df["effect"].str.replace("4", "four", regex=False)
        moves_df["effect"] = moves_df["effect"].str.replace("5", "five", regex=False)
        return moves_df.drop(columns=["cat"])

    def clean_pokemon(
        self, abilities_df: pd.DataFrame, moves_df: pd.DataFrame
    ) -> pd.DataFrame:
        pokemon_df = self._clean_pokemon_base_dataset()
        pokemon_df = self._filter_generation_abilities(pokemon_df, abilities_df)
        pokemon_df = self._add_fully_evolved_flag(pokemon_df)
        return self._map_moves_by_type(pokemon_df, moves_df)

    def _add_fully_evolved_flag(self, pokemon_df: pd.DataFrame) -> pd.DataFrame:
        fully_evolved_ids = set(constants.FULLY_EVOLVED_IDS)
        pokemon_df["fully_evolved"] = (
            pokemon_df["pokedex_number"]
            .apply(lambda x: x in fully_evolved_ids)
            .astype(int)
        )
        return pokemon_df

    def _clean_pokemon_base_dataset(self):
        pokemon_df: pd.DataFrame = helper.csv_to_df(self.pokemon_file)

        pokemon_df = pokemon_df[
            (pokemon_df["generation"] == 3)
            | (pokemon_df["pokedex_number"].isin(constants.GEN3_FILTER))
        ]
        pokemon_df = pokemon_df.reset_index(drop=True)

        # Flag Unobtainable Pokémon
        pokemon_df["obtainable"] = True

        pokemon_df.loc[
            pokemon_df["pokedex_number"].isin(constants.UNOBTAINABLE_IDS), "obtainable"
        ] = False

        # Normalise text columns
        pokemon_df["name"] = self.normalise_text("name", pokemon_df)
        pokemon_df["abilities"] = pokemon_df["abilities"].str.lower()
        pokemon_df["type1"] = self.normalise_text("type1", pokemon_df)
        pokemon_df["type2"] = self.normalise_text("type2", pokemon_df)

        # Clean Fairy Pokémon
        pokemon_df.loc[pokemon_df["type2"] == "fairy", "type2"] = None

        # Clean identical Type 2 column
        pokemon_df.loc[
            pokemon_df["type1"] == pokemon_df["type2"],
            "type2",
        ] = None

        # Order columns
        new_order = constants.NEW_COLUMN_ORDER
        return pokemon_df[new_order]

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
                filtered_df = pokemon_df[
                    pokemon_df["pokedex_number"].isin(allowed_ids)
                ].copy()

        if starter_id in constants.STARTERS:
            all_starter_groups = constants.STARTERS.keys()
            omitted_ids = []

            for s_key in all_starter_groups:
                if s_key != starter_id:
                    # Collect the unselected starter tracks to throw them out
                    omitted_ids.extend(constants.STARTERS[s_key])

            filtered_df = filtered_df[
                ~filtered_df["pokedex_number"].isin(omitted_ids)
            ].copy()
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
