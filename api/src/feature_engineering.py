import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import OneHotEncoder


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
        unique_types = pokemon_df["type1"].dropna().unique()
        categories = [list(unique_types)]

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
            columns=[f"type_{t}" for t in unique_types],
            index=pokemon_df["name"],
        )

        return type_features_df
