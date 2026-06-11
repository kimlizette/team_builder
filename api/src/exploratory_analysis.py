from pathlib import Path
import logging
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from wordcloud import WordCloud

logging.basicConfig(level=logging.DEBUG)
log: logging.Logger = logging.getLogger(__name__)


class PokemonExploratoryAnalyzer:
    def __init__(self, color_primary="#4A90E2", color_secondary="#B9EDAE"):
        self.color_primary = color_primary
        self.color_secondary = color_secondary
        self.output_dir = Path("output")
        sns.set_theme(style="whitegrid")

    def plot_type_distribution(self, pokemon_df):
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
        plt.savefig(self.output_dir / "type_distribution.png", dpi=300)
        plt.close()

    def plot_stat_correlations(self, pokemon_df: pd.DataFrame):
        log.debug("Generating Stats Heatmap")
        base_stats_columns = [
            "hp",
            "speed",
            "attack",
            "defense",
            "sp_attack",
            "sp_defense",
        ]
        available_stats = [
            col for col in base_stats_columns if col in pokemon_df.columns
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
        plt.savefig(self.output_dir / "stat_correlations.png", dpi=300)
        plt.close()

    def generate_description_wordcloud(
        self, text_df: pd.DataFrame, title_context: str = "Dataset Items"
    ):
        """Generates a text parsing WordCloud map reflecting text patterns in descriptions."""
        log.debug(f"Generating WordCloud visual for {title_context} Descriptions")
        if "description" not in text_df.columns or text_df.empty:
            log.warning(f"Insufficient text for {title_context}. Skipping WordCloud.")
            return

        combined_text = " ".join(text_df["description"].astype(str).tolist())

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
            f"WordCloud for {title_context} Descriptions",
            fontsize=14,
        )
        plt.tight_layout()
        filename = f"wordcloud_{title_context.lower()}.png"
        plt.savefig(self.output_dir / filename, dpi=300)
        plt.close()
