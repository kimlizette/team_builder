# python -m src.asset_recommender
import ast
import logging

import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

logging.basicConfig(level=logging.INFO)
log: logging.Logger = logging.getLogger(__name__)


class AssetRecommender:
    """
    A recommendation engine that suggests held items and berries for a Pokémon
    team based on opponent' items, moves, and suggested team types.

    This class utilises TF-IDF vector embeddings of moves, items, and berries to compute
    a weighted query vector, returning the most relevant assets via cosine similarity.
    """

    def __init__(
        self,
        moves_vect: pd.DataFrame,
        items_vect: pd.DataFrame,
        berries_vect: pd.DataFrame,
    ):
        """
        Initialises the AssetRecommender with vectorized game data.

        Args:
            moves_vect (pd.DataFrame): Vectorised moves.
            items_vect (pd.DataFrame): Vectorised items.
            berries_vect (pd.DataFrame): Vectorised berries.
        """
        self.moves = moves_vect
        self.items = items_vect
        self.berries = berries_vect
        self.assets = pd.concat([self.items, self.berries])

    def _parse_list(self, data: str | list | float | None) -> list:
        """
        Safely parses stringified lists or comma-separated strings into a Python list.

        Args:
            data (str | list | float | None): The raw data to parse.

        Returns:
            list: A list of stripped, lowercase strings. Returns an empty list if
                  the input is null or unparseable.
        """

        if isinstance(data, list):
            return [str(i).strip().lower() for i in data]

        if pd.isna(data) or not isinstance(data, str):
            return []

        try:
            parsed = ast.literal_eval(data)
            return (
                [str(i).strip().lower() for i in parsed]
                if isinstance(parsed, list)
                else [str(parsed).strip().lower()]
            )
        except Exception:
            return [i.strip().lower() for i in data.split(",") if i.strip()]

    def recommend_assets(
        self,
        opponent_pid: int,
        pokemon_df: pd.DataFrame,
        my_team_pids: list,
        opponent_held_item: str,
        top_n: int = 8,
    ) -> list:
        """
        Generates asset (item/berry) recommendations using vector arithmetic and cosine similarity.

        The recommendation query vector is constructed by combining:
        1. Threat Vector (1.0 weight): Derived from the opponent's moveset.
        2. Item Counter Vector (1.5 weight): Derived from the opponent's held item.
        3. Team Synergy Vector (1.2 weight): Derived from the player's team typings.

        Args:
            opponent_pid (int): The Pokémon ID (pid) of the opponent.
            pokemon_df (pd.DataFrame): Pokémon dataframe.
            my_team_pids (list): A list of Pokémon IDs on the player's team.
            opponent_held_item (str): The item held by the opponent Pokémon.
            top_n (int, optional): The number of top recommendations to return. Defaults to 8.

        Returns:
            list: A list of recommended assets.
        """
        if "pid" in pokemon_df.columns:
            pokemon_df = pokemon_df.set_index("pid")

        threat_vector = np.zeros(self.assets.shape[1])
        item_counter_vector = np.zeros(self.assets.shape[1])
        team_synergy_vector = np.zeros(self.assets.shape[1])

        # Held item counter
        if opponent_held_item:
            if opponent_held_item in self.assets.index:
                item_counter_vector += self.assets.loc[opponent_held_item].values

        # Opponent moves counter
        if opponent_pid in pokemon_df.index:
            pokemon_row = pokemon_df.loc[opponent_pid]
            opponent_moves = self._parse_list(pokemon_row.get("moves", []))

            valid_moves = [m for m in opponent_moves if m in self.moves.index]
            if valid_moves:
                threat_vector += self.moves.loc[valid_moves].sum().values

        # Team synergy
        if my_team_pids:
            for pid in my_team_pids:
                pid = int(pid)
                if pid in pokemon_df.index:
                    team_member = pokemon_df.loc[pid]
                    types = [
                        str(team_member.get("type1", "")),
                        str(team_member.get("type2", "")),
                    ]

                    for t in types:
                        if t in self.assets.columns:
                            type_idx = self.assets.columns.get_loc(t)
                            team_synergy_vector[type_idx] += 1.0

        query_vector = (
            threat_vector + (item_counter_vector * 1.5) + (team_synergy_vector * 1.2)
        )

        if not query_vector.any():
            return []

        # Cosine similarity
        scores = cosine_similarity([query_vector], self.assets.values)
        recommendations = pd.Series(scores[0], index=self.assets.index).sort_values(
            ascending=False
        )

        valid_recs = recommendations[recommendations > 0.0]
        return valid_recs.head(top_n).index.tolist()
