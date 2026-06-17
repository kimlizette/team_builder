import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import OneHotEncoder
from src import constants, helper


class PokemonFeatureEngineer:
    def __init__(self, abilities_df, items_df, berries_df):
        self.abilities_df = abilities_df
        self.items_df = items_df
        self.berries_df = berries_df
        self.tfidf_vectorizer = TfidfVectorizer()
        self.type_encoder = OneHotEncoder(sparse_output=False, handle_unknown="ignore")

    def _vectorize_df(self, df: pd.DataFrame, prefix: str) -> pd.DataFrame:
        matrix = self.tfidf_vectorizer.fit_transform(df["description"]).toarray()
        features = pd.DataFrame(
            matrix,
            columns=[
                f"{prefix}_{w}" for w in self.tfidf_vectorizer.get_feature_names_out()
            ],
            index=df["name"],
        )
        return features

    def build_text_features(self) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        ability_features = self._vectorize_df(self.abilities_df, "ability")
        item_features = self._vectorize_df(self.items_df, "item")
        berry_features = self._vectorize_df(self.berries_df, "berry")

        return ability_features, item_features, berry_features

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
        items: pd.DataFrame,
        berries: pd.DataFrame,
        types: pd.DataFrame,
        pokemon_df: pd.DataFrame,
    ):
        helper.df_to_csv(abilities, "abilities_vect")
        helper.df_to_csv(items, "items_vect")
        helper.df_to_csv(berries, "berries_vect")
        helper.df_to_csv(types, "types_encoded")

        self._save_master_csv(pokemon_df, types)

    def _save_master_csv(self, pokemon_df: pd.DataFrame, types_df: pd.DataFrame):
        identifier_columns = ["pokedex_number", "name"]

        stats_only_df = pokemon_df[identifier_columns + constants.STATS_COLS]

        stats_only_clean = stats_only_df.reset_index(drop=True)
        types_clean = types_df.reset_index(drop=True)

        stats_and_types_df = pd.concat([stats_only_clean, types_clean], axis=1)
        helper.df_to_csv(stats_and_types_df, "master")
