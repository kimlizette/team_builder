import ast
import re
import pandas as pd
from pathlib import Path
import logging
import fastapi
import src.constants as constants

logging.basicConfig(level=logging.DEBUG)
log: logging.Logger = logging.getLogger(__name__)


class PokemonDataCleaner:
    def __init__(self, raw_pokemon_csv_path: Path):
        self.raw_pokemon_path: Path = raw_pokemon_csv_path
        self.output_dir = Path("output")
        try:
            if not self.raw_pokemon_path.exists():
                raise FileNotFoundError
            if not self.raw_pokemon_path.is_file():
                raise IsADirectoryError("Path is a directory, not a file.")

        except FileNotFoundError:
            log.error(
                f"Missing required data asset: '{self.raw_pokemon_path.resolve()}'"
            )
            raise fastapi.HTTPException(
                status_code=500, detail=f"Data asset missing: {self.raw_pokemon_path}"
            )
        except IsADirectoryError as dir_err:
            log.error(f"Invalid file type configuration: {dir_err}")
            raise fastapi.HTTPException(
                status_code=500,
                detail="Invalid target dataset path configuration format.",
            )
        except PermissionError:
            log.error(
                f"Missing systemic file read authorizations layer permissions: '{self.raw_pokemon_path}'"
            )
            raise fastapi.HTTPException(
                status_code=500, detail="Permissions error checking input files."
            )

    @staticmethod
    def normalise_text(column: str, df: pd.DataFrame) -> pd.Series:
        return (
            df[column]
            .astype(str)
            .str.lower()
            .str.replace(".", "", regex=False)
            .str.strip()
        )

    def clean_pokemon_base_dataset(self):
        pokemon_df = pd.read_csv(self.raw_pokemon_path)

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
        pokemon_df["abilities"] = self.normalise_text("abilities", pokemon_df)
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
            for pokemon in trainer["pokemon_team"]:
                pid: int = pokemon["pokedex_id"]
                if pid == 356:  # only add item to second Dusclops
                    if not skipped_first_dusclops:
                        skipped_first_dusclops = True
                        continue
                    pokemon["held_item"] = "sitrus berry"
                elif pokemon["pokedex_id"] in constants.BOSS_ITEMS:
                    pokemon["held_item"] = constants.BOSS_ITEMS[pokemon["pokedex_id"]]
        return self._add_rivals(trainers_data)

    def _add_rivals(self, trainers_data: list) -> list[dict]:
        rivals = [
            {
                "trainer_name": "rival1",
                "pokemon_team": [
                    {"pokedex_id": 252, "pokemon_lvl": 5},
                    {"pokedex_id": 255, "pokemon_lvl": 5},
                    {"pokedex_id": 258, "pokemon_lvl": 5},
                ],
            },
            {
                "trainer_name": "rival2",
                "pokemon_team": [
                    {"pokedex_id": 278, "pokemon_lvl": 18},
                    {"pokedex_id": 270, "pokemon_lvl": 18},
                    {"pokedex_id": 273, "pokemon_lvl": 18},
                    {"pokedex_id": 253, "pokemon_lvl": 20},
                    {"pokedex_id": 256, "pokemon_lvl": 20},
                    {"pokedex_id": 259, "pokemon_lvl": 20},
                ],
            },
            {
                "trainer_name": "rival3",
                "pokemon_team": [
                    {"pokedex_id": 279, "pokemon_lvl": 29},
                    {"pokedex_id": 271, "pokemon_lvl": 29},
                    {"pokedex_id": 274, "pokemon_lvl": 29},
                    {"pokedex_id": 322, "pokemon_lvl": 29},
                    {"pokedex_id": 253, "pokemon_lvl": 31},
                    {"pokedex_id": 256, "pokemon_lvl": 31},
                    {"pokedex_id": 259, "pokemon_lvl": 31},
                ],
            },
            {
                "trainer_name": "rival4",
                "pokemon_team": [
                    {"pokedex_id": 279, "pokemon_lvl": 31},
                    {"pokedex_id": 271, "pokemon_lvl": 32},
                    {"pokedex_id": 274, "pokemon_lvl": 32},
                    {"pokedex_id": 322, "pokemon_lvl": 32},
                    {"pokedex_id": 253, "pokemon_lvl": 34},
                    {"pokedex_id": 256, "pokemon_lvl": 34},
                    {"pokedex_id": 259, "pokemon_lvl": 34},
                ],
            },
            {
                "trainer_name": "rival5",
                "pokemon_team": [
                    {"pokedex_id": 279, "pokemon_lvl": 41},
                    {"pokedex_id": 272, "pokemon_lvl": 42},
                    {"pokedex_id": 275, "pokemon_lvl": 42},
                    {"pokedex_id": 323, "pokemon_lvl": 42},
                    {"pokedex_id": 254, "pokemon_lvl": 44},
                    {"pokedex_id": 257, "pokemon_lvl": 44},
                    {"pokedex_id": 260, "pokemon_lvl": 44},
                ],
            },
        ]
        trainers_data.extend(rivals)
        return trainers_data

    def _parse_table_dataframe(self, table) -> pd.DataFrame:
        extracted: list[dict] = []
        for row in table.find_all("tr")[1:]:
            cells = row.find_all("td")
            if len(cells) >= 4:
                extracted.append(
                    {
                        "id": cells[0].get_text(" ", strip=True),
                        "name": cells[2].get_text(" ", strip=True),
                        "description": cells[3].get_text(" ", strip=True),
                    }
                )
        return pd.DataFrame(extracted)

    def clean_items(self, items_table) -> pd.DataFrame:
        items_df = self._parse_table_dataframe(items_table)
        items_df = items_df[
            ~items_df["name"].str.contains(r"\?", regex=True, na=False)
        ].reset_index(drop=True)
        items_df["name"] = self.normalise_text("name", items_df).str.replace(
            "é", "e", regex=False
        )
        items_df["description"] = self.normalise_text(
            "description", items_df
        ).str.replace("é", "e", regex=False)
        return items_df

    def clean_berries(self, berries_table) -> pd.DataFrame:
        berries_df = self._parse_table_dataframe(berries_table)
        berries_df["name"] = self.normalise_text("name", berries_df).str.replace(
            "é", "e", regex=False
        )
        berries_df["description"] = self.normalise_text(
            "description", berries_df
        ).str.replace("é", "e", regex=False)
        berries_df["description"] = berries_df["description"].str.replace(
            r"^p o k e block", "pokeblock", regex=True
        )
        berries_df["description"] = berries_df["description"].str.replace(
            "sp def", "special defense", regex=False
        )
        berries_df["description"] = berries_df["description"].str.replace(
            "&", "and", regex=False
        )
        return berries_df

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
        abilities_df["description"] = self.normalise_text(
            "description", abilities_df
        ).str.replace("é", "e", regex=False)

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

    def filter_generation_abilities(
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
        """
        Dynamically filters the Pokemon DataFrame based on game progression milestones
        and strictly limits starter lines to the user's chosen choice.
        """
        # Step 1: Handle Milestone Progression Filtering
        if not encounter_id:
            log.info(
                "No specific encounter provided. Defaulting to full pool milestone context."
            )
            filtered_df = pokemon_df.copy()
        else:
            # Force conversion to lowercase to align directly with your lowercase dictionary keys
            encounter_key = encounter_id.strip().lower()

            if encounter_key not in constants.CATCHABLE_MILESTONES:
                log.warning(
                    f"Encounter '{encounter_key}' not found in config mapping keys. Using full milestone pool."
                )
                filtered_df = pokemon_df.copy()
            else:
                # Due to the CHRONOLOGICAL_ORDER loop script, this list safely holds all historical IDs!
                allowed_ids = constants.CATCHABLE_MILESTONES[encounter_key]
                filtered_df = pokemon_df[
                    pokemon_df["pokedex_number"].isin(allowed_ids)
                ].copy()

        # Step 2: Handle Starter Selection Isolation
        if starter_id in constants.STARTERS:
            all_starter_groups = constants.STARTERS.keys()
            omitted_ids = []

            for s_key in all_starter_groups:
                if s_key != starter_id:
                    # Collect the unselected starter tracks to throw them out
                    omitted_ids.extend(constants.STARTERS[s_key])

            # Strip the other two starters and their evolutions out completely
            filtered_df = filtered_df[
                ~filtered_df["pokedex_number"].isin(omitted_ids)
            ].copy()
            log.info(
                f"Isolated starter family '{starter_id}'. Dropped unselected lines: {omitted_ids}"
            )

        log.info(f"Final filtered candidate pool contains {len(filtered_df)} records.")
        return filtered_df

    def save_cleaned_datasets(
        self, pokemon, items, berries, abilities
    ):  # TODO - remove
        pokemon.to_csv(self.output_dir / "pokemon_clean.csv", index=False)
        items.to_csv(self.output_dir / "items_clean.csv", index=False)
        berries.to_csv(self.output_dir / "berries_clean.csv", index=False)
        abilities.to_csv(self.output_dir / "abilities_clean.csv", index=False)
