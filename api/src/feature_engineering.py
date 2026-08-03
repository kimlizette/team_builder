import ast

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import OneHotEncoder

from src import constants, helper


class PokemonFeatureEngineer:
    """
    Handles the transformation of raw Pokémon data into numerical feature matrices
    suitable for neural network ingestion.

    This class provides a unified pipeline for Natural Language Processing (NLP)
    on text-based assets (moves, items, berries) using Term Frequency-Inverse
    Document Frequency (TF-IDF), as well as One-Hot Encoding for categorical typings.
    """

    def __init__(
        self, moves_df: pd.DataFrame, items_df: pd.DataFrame, berries_df: pd.DataFrame
    ):
        """
        Initialises the feature engineering module with raw DataFrames.

        Args:
            moves_df (pd.DataFrame): Moves dataframe.
            items_df (pd.DataFrame): Items dataframe.
            berries_df (pd.DataFrame): Berries dataframe.
        """
        self.moves_df = moves_df
        self.items_df = items_df
        self.berries_df = berries_df
        self.tfidf_vectorizer = TfidfVectorizer()
        self.type_encoder = OneHotEncoder(sparse_output=False, handle_unknown="ignore")

    def build_text_features(
        self,
    ) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Builds a unified TF-IDF vocabulary across all text-based game assets to ensure
        consistent vector dimensionality.

        Applies custom stop-words to filter out highly frequent mechanical terminology
        (e.g., 'power', 'ratio', 'turn') that does not provide distinct strategic value.

        Returns:
            tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]: tuple containing the vectorised
            DataFrames for moves, items, and berries respectively.
             All three share the exact same column dimensions.
        """
        # Combine all text into one unified matrix
        all_text = pd.concat(
            [
                self.moves_df["effect"],
                self.items_df["description"],
                self.berries_df["description"],
            ]
        ).dropna()

        # Combine standard English stop words with Pokémon mechanical noise
        from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

        pokemon_noise = {
            "user",
            "users",
            "opponent",
            "opponents",
            "power",
            "ratio",
            "hit",
            "turn",
            "turns",
            "damage",
            "moves",
            "type",
            "causes",
            "same",
            "high",
            "higher",
            "depends",
        }
        custom_stop_words = list(ENGLISH_STOP_WORDS.union(pokemon_noise))

        # Train a single vectoriser
        master_vect = TfidfVectorizer(stop_words=custom_stop_words, max_features=None)
        master_vect.fit(all_text)

        feature_names = master_vect.get_feature_names_out()

        # Helper function to vectorize and keep the index
        def _vectorize_with_master(
            df: pd.DataFrame, text_col: str, index_col: str
        ) -> pd.DataFrame:
            matrix = master_vect.transform(df[text_col].fillna("")).toarray()
            return pd.DataFrame(
                matrix,
                columns=feature_names,
                index=df[index_col],
            )

        moves_features = _vectorize_with_master(self.moves_df, "effect", "name")
        item_features = _vectorize_with_master(self.items_df, "description", "name")
        berry_features = _vectorize_with_master(self.berries_df, "description", "name")

        return moves_features, item_features, berry_features

    def encode_pokemon_types(self, pokemon_df: pd.DataFrame) -> pd.DataFrame:
        """
        Transforms categorical dual-typings into a binary multi-label format using One-Hot Encoding.

        Args:
            pokemon_df (pd.DataFrame): Pokemon dataframe.

        Returns:
            pd.DataFrame: matrix of binary encoded type classifications, indexed by Pokémon name.
        """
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

        type_features_df = pd.DataFrame(
            combined_type_matrix,
            columns=[f"{t}" for t in constants.TYPE_COLS],
            index=pokemon_df["name"],
        )

        return type_features_df

    def save_engineered_datasets(
        self,
        moves: pd.DataFrame,
        items: pd.DataFrame,
        berries: pd.DataFrame,
        types: pd.DataFrame,
        pokemon_df: pd.DataFrame,
    ):
        """
        Save the dataframes as CSV files.

        Args:
            moves (pd.DataFrame): vectorised moves dataframe.
            items (pd.DataFrame): vectorised items dataframe.
            berries (pd.DataFrame): vectorised berries dataframe.
            types (pd.DataFrame): one hot encoded types dataframe.
            pokemon_df (pd.DataFrame): Pokemon dataframe.
        """
        helper.df_to_csv(moves, "moves_vect")
        helper.df_to_csv(items, "items_vect")
        helper.df_to_csv(berries, "berries_vect")
        helper.df_to_csv(types, "types_encoded")

        self._save_master_csv(pokemon_df, types, moves)

    def _save_master_csv(
        self,
        pokemon_df: pd.DataFrame,
        types_df: pd.DataFrame,
        moves_df: pd.DataFrame,
    ):
        """
        Creates a master dataframe by combining base stats, one-hot encoded typings,
        pre-calculated interaction metrics, and calculates a composite move vector
        by summing the TF-IDF arrays of a given entity's moveset.

        Args:
            pokemon_df (pd.DataFrame): Pokemon dataframe.
            types_df (pd.DataFrame): One-hot encoded types dataframe.
            moves_df (pd.DataFrame): Vectorised moves dataframe.
        """
        identifier_columns = ["pid", "name"]

        stats_only = pokemon_df[identifier_columns + constants.STATS_COLS]
        stats = stats_only.reset_index(drop=True)
        types = types_df.reset_index(drop=True)

        moves_lookup = moves_df.copy()
        if "name" in moves_lookup.columns:
            moves_lookup = moves_lookup.set_index("name")
        moves_lookup.index = moves_lookup.index.astype(str).str.strip().str.lower()

        def parse_and_sum_moves(move: str) -> pd.Series:
            # Extracts the move names from the list and searches the dictionary for them.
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

        defence_cols = [col for col in pokemon_df.columns if col.startswith("defence_")]
        attack_cols = [col for col in pokemon_df.columns if col.startswith("attack_")]
        interactions = pokemon_df[defence_cols + attack_cols].reset_index(drop=True)

        master_df = pd.concat(
            [
                stats,
                types,
                interactions,
                moves,
            ],
            axis=1,
        )

        helper.df_to_csv(master_df, "master")


def transform_dominant_features(
    X: np.ndarray, bio_feature_cols: list, player_1_block_length: int
) -> np.ndarray:
    """
    Applies non-linear transformations to the biological feature matrix to amplify
    extreme values for the neural network downstream.

    Args:
        X (np.ndarray): Raw numerical feature matrix.
        bio_feature_cols (list): List of column names for biological features.
        player_1_block_length (int): Length of the block for Player 1 features.

    Returns:
        np.ndarray: Transformed feature matrix.
    """
    X_transformed = X.copy()

    # Defence transformation
    defence_cols = [col for col in bio_feature_cols if col.startswith("defence_")]
    if defence_cols:
        def_start_idx = bio_feature_cols.index(defence_cols[0])
        def_end_idx = def_start_idx + len(defence_cols)

        for idx in range(def_start_idx, def_end_idx):
            # Player 1 Defence
            col_data_p1 = X_transformed[:, idx]
            safe_defence_p1 = np.where(col_data_p1 == 0.0, 0.25, col_data_p1)
            X_transformed[:, idx] = 1.0 / safe_defence_p1

            # Player 2 Defence
            p2_idx = idx + player_1_block_length
            col_data_p2 = X_transformed[:, p2_idx]
            safe_defence_p2 = np.where(col_data_p2 == 0.0, 0.25, col_data_p2)
            X_transformed[:, p2_idx] = 1.0 / safe_defence_p2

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
