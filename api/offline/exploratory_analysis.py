import logging
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from wordcloud import WordCloud

from src import constants

logging.basicConfig(level=logging.INFO)
log: logging.Logger = logging.getLogger(__name__)


class PokemonExploratoryAnalyzer:
    """
    Generates and exports Exploratory Data Analysis (EDA) visualizations for the Pokémon datasets.
    """

    def __init__(
        self, color_primary: str = "#4A90E2", color_secondary: str = "#B9EDAE"
    ):
        """
        Initialises the exploratory analyzer with custom plotting colors and sets up the
        storage directory and base Seaborn visual theme.

        Args:
            color_primary (str, optional): colour for the plots. Defaults to "#4A90E2"
            color_secondary (str, optional): colour for the plots. Defaults to "#B9EDAE"
        """
        self.color_primary = color_primary
        self.color_secondary = color_secondary
        self.storage_dir = Path("storage")
        sns.set_theme(style="whitegrid")

    def plot_type_distribution(self, pokemon_df: pd.DataFrame):
        """
        Generates and saves a stacked bar chart of Pokémon type distributions.

        Calculates the frequency of both type1 and type2 across the dataset,
        sorts them by total count in descending order, and exports the resulting
        visualization as 'type_distribution.png'.

        Args:
            pokemon_df (pd.DataFrame): cleaned pokemon_df
        """
        log.debug("Generating Pokémon Type Distribution chart")

        type1_counts = pokemon_df["type1"].value_counts()
        type2_counts = pokemon_df["type2"].value_counts()

        type_distribution = (
            pd.DataFrame({"Type One": type1_counts, "Type Two": type2_counts})
            .fillna(0)
            .astype(int)
        )

        type_distribution["Total"] = (
            type_distribution["Type One"] + type_distribution["Type Two"]
        )
        type_distribution = type_distribution.sort_values(by="Total", ascending=False)

        sns.set_theme(style="whitegrid")
        fig, ax = plt.subplots(figsize=(10, 5))

        type_distribution[["Type One", "Type Two"]].plot(
            kind="bar",
            stacked=True,
            ax=ax,
            color=[self.color_primary, self.color_secondary],
            edgecolor="#717471",
            linewidth=0.5,
            width=0.7,
            grid=False,
        )

        ax.set_title(
            "Type Distribution (including dual-types)",
            fontsize=15,
        )
        ax.set_xlabel("Type")
        ax.set_ylabel("Number of Pokémon")
        plt.xticks(rotation=45, ha="right")

        ax.grid(axis="y", linestyle="--", alpha=0.3)
        plt.tight_layout()
        plt.savefig(self.storage_dir / "type_distribution.png", dpi=300)
        plt.close()

    def plot_stat_correlations(self, pokemon_df: pd.DataFrame):
        """
        Generates and saves a correlation heatmap for Pokémon base stats.

        Calculates the correlation matrix for the standard six base stats
        present in the dataset and visualizes their relationships using an
        annotated heatmap. The resulting plot is exported as 'stat_correlations.png'.

        Args:
            pokemon_df (pd.DataFrame): cleaned pokemon_df
        """
        log.debug("Generating Stats Heatmap")
        available_stats = [
            col for col in constants.STATS_COLS if col in pokemon_df.columns
        ]

        if not available_stats:
            log.warning("Base stats missing from df. Skipping correlation analysis.")
            return

        correlation_matrix = pokemon_df[available_stats].corr()

        plt.figure(figsize=(8, 6))
        sns.heatmap(
            correlation_matrix,
            annot=True,
            cmap="coolwarm",
            fmt=".2f",
            square=True,
            linewidths=0.5,
            cbar_kws={"shrink": 0.8},
        )
        plt.title(
            "Correlation Matrix: Base Stats Parameters Evaluation",
            fontsize=14,
        )
        plt.tight_layout()
        plt.savefig(self.storage_dir / "stat_correlations.png", dpi=300)
        plt.close()

    def plot_base_stats_distribution(self, pokemon_df: pd.DataFrame):
        """
        Generates and saves a boxplot distribution of Pokémon base stats.

        Visualizes the spread, central tendency, and potential outliers for the
        standard six base stat across the dataset. The resulting plot is exported
        as 'base_stats_boxplot.png'.

        Args:
            pokemon_df (pd.DataFrame): cleaned pokemon_df
        """
        log.debug("Generating Base Stats Boxplots")
        available_stats = [
            col for col in constants.STATS_COLS if col in pokemon_df.columns
        ]

        if not available_stats:
            log.warning("Base stats missing. Skipping distribution boxplots.")
            return

        plt.figure(figsize=(10, 6))
        sns.boxplot(
            data=pokemon_df[available_stats], palette="Set2", linewidth=1.2, fliersize=4
        )
        plt.title("Distribution of Base Stats (Identifying Outliers)", fontsize=14)
        plt.ylabel("Stat Value")
        plt.tight_layout()
        plt.savefig(self.storage_dir / "base_stats_boxplot.png", dpi=300)
        plt.close()

    def plot_bst_by_type(self, pokemon_df: pd.DataFrame):
        """
        Generates and saves a violin plot of Base Stat Total (BST) distribution by primary type.

        Args:
            pokemon_df (pd.DataFrame): cleaned pokemon_df
        """
        log.debug("Generating BST by Type Violin Plot")
        available_stats = [
            col for col in constants.STATS_COLS if col in pokemon_df.columns
        ]

        if not available_stats:
            log.warning("Base stats missing. Skipping BST analysis.")
            return

        plot_df = pokemon_df.copy()
        plot_df["bst"] = plot_df[available_stats].sum(axis=1)

        # Sort types by median BST for a cleaner chart
        type_order = (
            plot_df.groupby("type1")["bst"].median().sort_values(ascending=False).index
        )

        plt.figure(figsize=(12, 6))
        sns.violinplot(
            x="type1",
            y="bst",
            data=plot_df,
            order=type_order,
            color=self.color_primary,
            inner="quartile",
        )
        plt.title("Base Stat Total (BST) Distribution by Primary Type", fontsize=14)
        plt.xlabel("Primary Type")
        plt.ylabel("Base Stat Total")
        plt.xticks(rotation=45, ha="right")

        ax = plt.gca()
        ax.grid(axis="y", linestyle="--", alpha=0.3)
        plt.tight_layout()
        plt.savefig(self.storage_dir / "bst_by_type.png", dpi=300)
        plt.close()

    def plot_type_vulnerability_heatmap(self, pokemon_df: pd.DataFrame):
        """
        Generates and saves a heatmap of average defensive vulnerabilities by primary type.

        Args:
            pokemon_df (pd.DataFrame): cleaned pokemon_df
        """
        log.debug("Generating Type Vulnerability Heatmap")

        defence_cols = [col for col in pokemon_df.columns if col.startswith("defence_")]
        if not defence_cols:
            log.warning(
                "Defence multiplier columns missing. Skipping vulnerability heatmap."
            )
            return

        # Group by Primary Type and calculate the mean vulnerability
        vuln_matrix = pokemon_df.groupby("type1")[defence_cols].mean()

        # Clean up labels for readability
        vuln_matrix.columns = [
            col.replace("defence_", "").capitalize() for col in vuln_matrix.columns
        ]
        vuln_matrix.index = vuln_matrix.index.str.capitalize()

        plt.figure(figsize=(14, 10))
        sns.heatmap(
            vuln_matrix,
            cmap="RdYlGn_r",  # Red = High Vulnerability (>1), Green = Resistance (<1)
            annot=True,
            fmt=".1f",
            linewidths=0.5,
            cbar_kws={"label": "Average Damage Multiplier"},
        )
        plt.title("Average Defensive Vulnerabilities by Primary Type", fontsize=16)
        plt.xlabel("Incoming Attack Type")
        plt.ylabel("Defending Primary Type")
        plt.tight_layout()
        plt.savefig(self.storage_dir / "type_vulnerabilities.png", dpi=300)
        plt.close()

    def plot_trainer_level_curve(self, trainers_data: list):
        """
        Generates and saves a boxplot and stripplot of Pokémon levels for each trainer.

        Args:
            trainers_data (list): List of dictionaries containing trainer information and their Pokémon teams.
        """
        log.debug("Generating Trainer Level Progression Plot")
        if not trainers_data:
            log.warning("No trainer data provided. Skipping level curve plot.")
            return

        # Flatten the nested dictionary into a tabular format
        trainer_names = []
        levels = []

        for trainer in trainers_data:
            # Title case the names for a cleaner chart
            name = trainer.get("trainer_name", "Unknown").title()
            for pkmn in trainer.get("pokemon_team", []):
                trainer_names.append(name)
                levels.append(pkmn.get("pokemon_lvl", 0))

        df = pd.DataFrame({"Trainer": trainer_names, "Level": levels})

        # Extract unique trainers in chronological order of appearance
        unique_trainers = df["Trainer"].unique()

        plt.figure(figsize=(14, 6))

        # Boxplot shows the spread and median level of each team
        sns.boxplot(
            data=df,
            x="Trainer",
            y="Level",
            order=unique_trainers,
            color=self.color_primary,
            fliersize=0,
        )

        # Stripplot overlays the exact level of each individual Pokemon
        sns.stripplot(
            data=df,
            x="Trainer",
            y="Level",
            order=unique_trainers,
            color=".25",
            size=5,
            jitter=True,
        )

        plt.title("Trainer Level Progression Curve", fontsize=15)
        plt.xlabel("Gym Leader / Elite Four Member")
        plt.ylabel("Pokémon Level")
        plt.xticks(rotation=45, ha="right")
        plt.grid(axis="y", linestyle="--", alpha=0.5)

        plt.tight_layout()
        plt.savefig(self.storage_dir / "trainer_level_curve.png", dpi=300)
        plt.close()

    def plot_most_common_boss_pokemon(
        self, trainers_data: list, pokemon_df: pd.DataFrame, top_n: int = 10
    ):
        """
        Generates and saves a bar chart of the most frequently used Pokémon by major trainers.

        Args:
            trainers_data (list): List of dictionaries containing trainer information and their Pokémon teams.
            pokemon_df (pd.DataFrame): cleaned pokemon_df
            top_n (int, optional): Number of top Pokémon to display. Defaults to 10.
        """
        log.debug("Generating Most Common Boss Pokémon Plot")
        if not trainers_data or pokemon_df.empty:
            log.warning("Missing data. Skipping common boss pokemon plot.")
            return

        # Extract all used pokedex IDs across all trainers
        used_pids = []
        for trainer in trainers_data:
            for pkmn in trainer.get("pokemon_team", []):
                used_pids.append(pkmn.get("pokedex_id"))

        # Count frequencies
        pid_counts = pd.Series(used_pids).value_counts().head(top_n).reset_index()
        pid_counts.columns = ["pid", "count"]

        # Merge with pokemon_df to map IDs back to human-readable names
        merged = pid_counts.merge(pokemon_df[["pid", "name"]], on="pid", how="left")
        merged["name"] = merged["name"].str.title()

        plt.figure(figsize=(10, 6))
        sns.barplot(
            data=merged,
            y="name",
            x="count",
            color=self.color_primary,
            edgecolor="#717471",
        )

        plt.title(
            f"Top {top_n} Most Frequently Used Pokémon by Major Trainers", fontsize=14
        )
        plt.xlabel("Frequency (Total Appearances)")
        plt.ylabel("Pokémon")
        plt.grid(axis="x", linestyle="--", alpha=0.5)

        plt.tight_layout()
        plt.savefig(self.storage_dir / "trainer_common_pokemon.png", dpi=300)
        plt.close()

    def generate_description_wordcloud(
        self,
        text_df: pd.DataFrame,
        title: str,
        column_name: str = "description",
    ):
        log.debug(f"Generating WordCloud visual for {title} Descriptions")
        if column_name not in text_df.columns or text_df.empty:
            log.warning(f"Insufficient text for {title}. Skipping WordCloud.")
            return

        combined_text = " ".join(text_df[column_name].astype(str).tolist())

        # Initialize wordcloud configurations parameters
        wordcloud = WordCloud(
            width=800,
            height=400,
            background_color="white",
            colormap="brg",
        ).generate(combined_text)

        plt.figure(figsize=(10, 5))
        plt.imshow(wordcloud, interpolation="bilinear")
        plt.axis("off")
        plt.title(
            f"WordCloud for {title} Descriptions",
            fontsize=14,
        )
        plt.tight_layout()
        filename = f"wordcloud_{title.lower()}.png"
        plt.savefig(self.storage_dir / filename, dpi=300)
        plt.close()

    def generate_all_reports(
        self,
        pokemon_df: pd.DataFrame,
        items_df: pd.DataFrame,
        berries_df: pd.DataFrame,
        moves_df: pd.DataFrame,
        trainers_data: list,
    ):
        """
        Executes the full suite of exploratory data analysis visualisations.

        Args:
            pokemon_df (pd.DataFrame): Cleaned Pokémon dataset.
            items_df (pd.DataFrame): Cleaned Items dataset.
            berries_df (pd.DataFrame): Cleaned Berries dataset.
            moves_df (pd.DataFrame): Cleaned Moves dataset.
            trainers_data (list): Parsed list of trainer dictionaries.
        """
        # Base Stats and Type EDA
        self.plot_type_distribution(pokemon_df)
        self.plot_stat_correlations(pokemon_df)
        self.plot_base_stats_distribution(pokemon_df)
        self.plot_bst_by_type(pokemon_df)
        self.plot_type_vulnerability_heatmap(pokemon_df)

        # Wordclouds for Text Data
        self.generate_description_wordcloud(items_df, "Items")
        self.generate_description_wordcloud(berries_df, "Berries")
        self.generate_description_wordcloud(moves_df, "Moves", "effect")

        # Trainer Progression EDA
        self.plot_trainer_level_curve(trainers_data)
        self.plot_most_common_boss_pokemon(trainers_data, pokemon_df)

        log.info("All EDA visualisation have been successfully generated")
