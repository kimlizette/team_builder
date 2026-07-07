import ast

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import OneHotEncoder

from src import constants, helper


class PokemonFeatureEngineer:
    def __init__(self, abilities_df, moves_df, items_df, berries_df):
        self.abilities_df = abilities_df
        self.moves_df = moves_df
        self.items_df = items_df
        self.berries_df = berries_df
        self.tfidf_vectorizer = TfidfVectorizer()
        self.type_encoder = OneHotEncoder(sparse_output=False, handle_unknown="ignore")

    def _vectorize_df(self, df: pd.DataFrame, prefix: str, vectorizer) -> pd.DataFrame:
        matrix = vectorizer.fit_transform(df["description"]).toarray()
        features = pd.DataFrame(
            matrix,
            columns=[f"{prefix}_{w}" for w in vectorizer.get_feature_names_out()],
            index=df["name"],
        )
        return features

    def build_text_features(
        self,
    ) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        ability_vect = TfidfVectorizer(stop_words="english", max_features=50)
        move_vect = TfidfVectorizer(stop_words="english", max_features=50)
        item_vect = TfidfVectorizer(stop_words="english", max_features=40)

        ability_features = self._vectorize_df(
            self.abilities_df, "ability", ability_vect
        )

        move_matrix = move_vect.fit_transform(self.moves_df["effect"]).toarray()
        moves_features = pd.DataFrame(
            move_matrix,
            columns=[f"move_{w}" for w in move_vect.get_feature_names_out()],
            index=self.moves_df["name"],
        )

        item_features = self._vectorize_df(self.items_df, "item", item_vect)

        berry_matrix = item_vect.transform(self.berries_df["description"]).toarray()
        berry_features = pd.DataFrame(
            berry_matrix,
            columns=[f"item_{w}" for w in item_vect.get_feature_names_out()],
            index=self.berries_df["name"],
        )

        return ability_features, moves_features, item_features, berry_features

    def encode_pokemon_types(self, pokemon_df: pd.DataFrame) -> pd.DataFrame:
        categories = [list(constants.TYPE_COLS)]

        encoder_t1 = OneHotEncoder(
            categories=categories, sparse_output=False, handle_unknown="ignore"
        )
        encoder_t2 = OneHotEncoder(
            categories=categories, sparse_output=False, handle_unknown="ignore"
        )

        t1_encoded = encoder_t1.fit_transform(pokemon_df[["type1"]])

        t2_filled = pokemon_df[["type2"]].fillna("missing")
        t2_encoded = encoder_t2.fit_transform(t2_filled)

        combined_type_matrix = (t1_encoded + t2_encoded).clip(max=1.0)

        # Structure into a clean DataFrame using your type categories
        type_features_df = pd.DataFrame(
            combined_type_matrix,
            columns=[f"{t}" for t in constants.TYPE_COLS],
            index=pokemon_df["name"],
        )

        return type_features_df

    def save_engineered_datasets(
        self,
        abilities: pd.DataFrame,
        moves: pd.DataFrame,
        items: pd.DataFrame,
        berries: pd.DataFrame,
        types: pd.DataFrame,
        pokemon_df: pd.DataFrame,
    ):
        helper.df_to_csv(abilities, "abilities_vect")
        helper.df_to_csv(moves, "moves_vect")
        helper.df_to_csv(items, "items_vect")
        helper.df_to_csv(berries, "berries_vect")
        helper.df_to_csv(types, "types_encoded")

        self._save_master_csv(pokemon_df, types, abilities, moves)

    def _save_master_csv(
        self,
        pokemon_df: pd.DataFrame,
        types_df: pd.DataFrame,
        abilities_df: pd.DataFrame,
        moves_df: pd.DataFrame,
    ):
        identifier_columns = ["pid", "name"]

        stats_only = pokemon_df[identifier_columns + constants.STATS_COLS]
        stats = stats_only.reset_index(drop=True)
        types = types_df.reset_index(drop=True)

        pokemon_df["primary_ability"] = pokemon_df["abilities"].apply(
            lambda x: (
                eval(x)[0].strip().lower()
                if isinstance(x, str) and x.startswith("[")
                else str(x).strip().lower()
            )
        )

        abilities_lookup = abilities_df.copy()
        abilities_lookup.index = (
            abilities_lookup.index.astype(str).str.strip().str.lower()
        )
        abilities = abilities_lookup.reindex(pokemon_df["primary_ability"]).fillna(0.0)
        abilities = abilities.reset_index(drop=True)

        moves_lookup = moves_df.copy()
        if "name" in moves_lookup.columns:
            moves_lookup = moves_lookup.set_index("name")
        moves_lookup.index = moves_lookup.index.astype(str).str.strip().str.lower()

        def parse_and_sum_moves(move: str) -> pd.Series:
            """Extracts the move names from the list and searches the dictionary for them."""
            try:
                move_list = ast.literal_eval(move) if isinstance(move, str) else move
                if not isinstance(move_list, list) or len(move_list) == 0:
                    return pd.Series(0.0, index=moves_lookup.columns)

                # Check if those specific move names exist in the dictionary
                valid_moves = [m for m in move_list if m in moves_lookup.index]

                if not valid_moves:
                    return pd.Series(0.0, index=moves_lookup.columns)

                # Sum the vectors for all the matched moves
                return moves_lookup.loc[valid_moves].sum()
            except Exception:
                return pd.Series(0.0, index=moves_lookup.columns)

        # Apply the search function specifically to the pokemon_df["moves"] column
        moves = pokemon_df["moves"].apply(parse_and_sum_moves)
        moves = moves.reset_index(drop=True)

        defense_cols = [col for col in pokemon_df.columns if col.startswith("defense_")]
        attack_cols = [col for col in pokemon_df.columns if col.startswith("attack_")]
        interactions = pokemon_df[defense_cols + attack_cols].reset_index(drop=True)

        master_df = pd.concat(
            [
                stats,
                types,
                interactions,
                abilities,
                moves,
            ],
            axis=1,
        )

        helper.df_to_csv(master_df, "master")


def transform_dominant_features(
    X: np.ndarray, bio_feature_cols: list, player_1_block_length: int
) -> np.ndarray:
    X_transformed = X.copy()

    # Defense transformation
    defense_cols = [col for col in bio_feature_cols if col.startswith("defense_")]
    if defense_cols:
        def_start_idx = bio_feature_cols.index(defense_cols[0])
        def_end_idx = def_start_idx + len(defense_cols)

        for idx in range(def_start_idx, def_end_idx):
            # Player 1 Defense
            col_data_p1 = X_transformed[:, idx]
            safe_defense_p1 = np.where(col_data_p1 == 0.0, 0.25, col_data_p1)
            X_transformed[:, idx] = 1.0 / safe_defense_p1

            # Player 2 Defense
            p2_idx = idx + player_1_block_length
            col_data_p2 = X_transformed[:, p2_idx]
            safe_defense_p2 = np.where(col_data_p2 == 0.0, 0.25, col_data_p2)
            X_transformed[:, p2_idx] = 1.0 / safe_defense_p2

    # Attack transformation
    attack_cols = [col for col in bio_feature_cols if col.startswith("attack_")]
    if attack_cols:
        atk_start_idx = bio_feature_cols.index(attack_cols[0])
        atk_end_idx = atk_start_idx + len(attack_cols)

        for idx in range(atk_start_idx, atk_end_idx):
            # Player 1 Attack
            X_transformed[:, idx] = np.square(X_transformed[:, idx])

            # Player 2 Attack
            p2_idx = idx + player_1_block_length
            X_transformed[:, p2_idx] = np.square(X_transformed[:, p2_idx])

    return X_transformed
