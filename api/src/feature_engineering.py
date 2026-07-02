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
        identifier_columns = ["pokedex_number", "name"]
        stats_only_df = pokemon_df[identifier_columns + constants.STATS_COLS]

        pokemon_df["primary_ability"] = pokemon_df["abilities"].apply(
            lambda x: (
                eval(x)[0].strip().lower()
                if isinstance(x, str) and x.startswith("[")
                else str(x).strip().lower()
            )
        )

        abilities_lookup = abilities_df.copy()
        abilities_lookup.index = abilities_lookup.index.str.strip().str.lower()

        ability_features = abilities_lookup.reindex(
            pokemon_df["primary_ability"]
        ).fillna(0.0)
        ability_features = ability_features.reset_index(drop=True)

        stats_only_clean = stats_only_df.reset_index(drop=True)
        types_clean = types_df.reset_index(drop=True)

        moves_lookup = moves_df.copy()
        moves_lookup.index = moves_lookup.index.astype(str).str.strip().str.lower()

        clean_names = pokemon_df["name"].astype(str).str.strip().str.lower()
        pokemon_move_features = moves_lookup.reindex(clean_names).fillna(0.0)
        pokemon_move_features = pokemon_move_features.reset_index(drop=True)

        master_compiled_df = pd.concat(
            [stats_only_clean, types_clean, ability_features, pokemon_move_features],
            axis=1,
        )

        helper.df_to_csv(master_compiled_df, "master")
