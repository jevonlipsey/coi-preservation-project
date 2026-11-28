import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import os
import warnings

# Suppress seaborn categorical warnings
warnings.filterwarnings('ignore', category=FutureWarning, module='seaborn')

os.makedirs("figures", exist_ok=True)
sns.set_theme(style="whitegrid", context="talk")

def plot_histograms(df, maps_to_plot, surcharge_val):
    print(f"Calculating means for County {surcharge_val}...")
    means = df.groupby(["coi_map", "Optimization"])["dem_wins"].mean().reset_index()

    fig, axes = plt.subplots(1, 3, figsize=(20, 6), sharey=True)
    colors = {"Neutral Baseline": "#4C72B0", "TCP Optimized": "#DD8452"}

    for i, m in enumerate(maps_to_plot):
        ax = axes[i]
        map_data = df[df["coi_map"] == m]

        sns.histplot(
            data=map_data,
            x="dem_wins",
            hue="Optimization",
            multiple="dodge",
            stat="percent",
            common_norm=False,
            discrete=True,
            shrink=0.8,
            palette=colors,
            ax=ax,
            alpha=0.8,
            legend=False # turn off automatic legend
        )

        # Get means
        mean_neutral = means[(means["coi_map"] == m) & (means["Optimization"] == "Neutral Baseline")]["dem_wins"].values[0]
        mean_tcp = means[(means["coi_map"] == m) & (means["Optimization"] == "TCP Optimized")]["dem_wins"].values[0]

        # Draw vertical dashed lines for means
        ax.axvline(mean_neutral, color=colors["Neutral Baseline"], linestyle="--", linewidth=3, label=f"Neutral Mean: {mean_neutral:.2f}")
        ax.axvline(mean_tcp, color=colors["TCP Optimized"], linestyle="--", linewidth=3, label=f"Optimized TCP Mean: {mean_tcp:.2f}")

        # Clean titles (NO EDITORIALIZING)
        title_map = {
            "economy": "Economy",
            "representable": "Representable",
            "all_maps": "All Maps",
        }
        ax.set_title(title_map[m], fontsize=18, fontweight="bold")
        ax.set_xlabel("Democratic Seats Won")
        if i == 0:
            ax.set_ylabel("Probability (%)")

        # Add explicit legend
        ax.legend(loc="upper right", fontsize=12)

    plt.suptitle(f"Shift in Mean Democratic Seats (County Surcharge: {surcharge_val})", fontsize=22, y=1.05)
    plt.tight_layout()
    plt.savefig(f"analysis/figures/presentation_histograms_county{surcharge_val}.pdf", dpi=300, bbox_inches="tight")
    plt.savefig(f"analysis/figures/presentation_histograms_county{surcharge_val}.png", dpi=300, bbox_inches="tight")
    print(f"Saved analysis/figures/presentation_histograms_county{surcharge_val}.pdf")

def main():
    print("Loading traces_cog.parquet...")
    if not os.path.exists("data/derived/legacy/traces_cog.parquet"):
        print("Error: data/derived/legacy/traces_cog.parquet not found!")
        return
        
    traces = pd.read_parquet("data/derived/legacy/traces_cog.parquet")

    maps_to_plot = ["economy", "representable", "all_maps"]
    df = traces[traces["coi_map"].isin(maps_to_plot)].copy()

    def get_opt_type(strat):
        if strat == "neutral": return "Neutral Baseline"
        if strat == "simple_37_5": return "TCP Optimized"
        return None

    df["Optimization"] = df["strategy"].apply(get_opt_type)
    df = df.dropna(subset=["Optimization"])

    for surcharge, val in [("county 55", "55"), ("county 0", "0")]:
        df_sub = df[df["surcharge_label"] == surcharge]
        if not df_sub.empty:
            plot_histograms(df_sub, maps_to_plot, val)

if __name__ == "__main__":
    main()
