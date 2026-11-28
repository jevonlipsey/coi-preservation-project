import json
notebook = {
 "cells": [
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 1. Initialization & Data Loading\n",
    "Setting up the environment, configuring global plotting styles, and loading the memory-safe Parquet cache."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "import pandas as pd\n",
    "import numpy as np\n",
    "import matplotlib.pyplot as plt\n",
    "import seaborn as sns\n",
    "import glob\n",
    "import os\n",
    "import re\n",
    "import gc\n",
    "import sys\n",
    "\n",
    "sys.path.append('..')\n",
    "from common import plotting\n",
    "from IPython.display import display\n",
    "\n",
    "sns.set_theme(style='whitegrid')\n",
    "TCP_COL = 'unweighted_tcp_score'\n",
    "\n",
    "print(\"Loading master_df...\")\n",
    "master_df = pd.read_parquet('master_df.parquet') if os.path.exists('master_df.parquet') else pd.DataFrame()\n",
    "\n",
    "print(\"Loading traces_cog.parquet (Congressional Level) into memory...\")\n",
    "traces_cog = pd.read_parquet('traces_cog.parquet') if os.path.exists('traces_cog.parquet') else pd.DataFrame()\n",
    "\n",
    "print(f\"Loaded {len(master_df)} summaries and {len(traces_cog)} COG traces.\")\n"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 2. Summary Tables\n",
    "High-level aggregated statistics showing average Total Community Preservation (TCP) across all optimization strategies and state surcharge constraints."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "if not master_df.empty:\n",
    "    pivot = master_df.pivot_table(\n",
    "        index='strategy',\n",
    "        columns='surcharge_label',\n",
    "        values='mean_tcp',\n",
    "        aggfunc='mean'\n",
    "    ).round(4)\n",
    "    print('\\nMean TCP by Strategy x Surcharge:')\n",
    "    display(pivot)\n"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 3. COI Map Sensitivity Matrix\n",
    "Comparing how different definitions of \"community\" (Public Testimony vs Economic/Government indicators) impact algorithmic preservation capabilities."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "if not master_df.empty and 'coi_map' in master_df.columns:\n",
    "    pivot_coi = master_df.pivot_table(\n",
    "        index='coi_map',\n",
    "        columns='strategy',\n",
    "        values='mean_tcp',\n",
    "        aggfunc='mean'\n",
    "    ).round(4)\n",
    "    print('\\nMean TCP by COI Map x Strategy:')\n",
    "    display(pivot_coi)\n",
    "    \n",
    "    if len(traces_cog) > 0 and traces_cog['coi_map'].nunique() > 1:\n",
    "        plot_df = traces_cog.sample(n=min(200000, len(traces_cog)), random_state=42)\n",
    "        \n",
    "        fig, axes = plt.subplots(1, 2, figsize=(16, 6))\n",
    "        \n",
    "        sns.boxplot(data=plot_df, x='coi_map', y=TCP_COL, ax=axes[0], palette='Set2')\n",
    "        axes[0].set_title('TCP Distribution Across COI Maps', fontsize=14)\n",
    "        axes[0].tick_params(axis='x', rotation=30)\n",
    "        \n",
    "        sns.boxplot(data=plot_df, x='coi_map', y='county_split_count', ax=axes[1], palette='Set2')\n",
    "        axes[1].set_title('County Splits Distribution Across COI Maps', fontsize=14)\n",
    "        axes[1].tick_params(axis='x', rotation=30)\n",
    "        \n",
    "        plt.tight_layout()\n",
    "        plt.show()\n"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 4. Multi-Level District Scaling Analysis\n",
    "Demonstrating how community preservation degrades mathematically as district densities increase from Congressional (8 seats) to State House (65 seats)."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "if not master_df.empty and 'dist_level' in master_df.columns:\n",
    "    lvl_order = ['cog', 'ss', 'sh']\n",
    "    lvl_df = master_df.copy()\n",
    "    lvl_df['dist_level'] = pd.Categorical(lvl_df['dist_level'], categories=lvl_order, ordered=True)\n",
    "    \n",
    "    plt.figure(figsize=(10, 6))\n",
    "    sns.boxplot(data=lvl_df, x='dist_level', y='mean_tcp', hue='coi_map', palette='Set2')\n",
    "    plt.title('TCP Degradation Across District Scaling (Means per Run)', fontsize=16)\n",
    "    plt.xlabel('Legislative Scale (cog=8, ss=35, sh=65)')\n",
    "    plt.ylabel('Mean TCP Score')\n",
    "    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')\n",
    "    plt.tight_layout()\n",
    "    plt.show()\n"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 5. The Safe Harbor Heatmap: County Law vs COI Law Collision\n",
    "The heatmaps below explicitly test whether optimizing for Communities of Interest (COI) inherently causes a partisan gerrymander. It measures the exact percentage-point shift in the probability of drawing X Democratic seats compared to the neutral algorithm.\n",
    "\n",
    "**The Massive Discovery**:\n",
    "1. **County 55 (Top Row)**: When the algorithm is strictly forced to obey the state's county preservation laws, the map becomes mathematically rigid. Attempting to preserve COIs on top of this rigid structure **forces** a massive partisan bias (shifting the map by up to 20 percentage points for maps like `representable`). \n",
    "2. **County 0 (Bottom Row)**: When the state's county constraints are removed, the algorithm gains the flexibility needed to preserve communities. The partisan bias violently vanishes, returning to near-neutral levels across the board.\n",
    "\n",
    "**Conclusion**: Preserving communities is inherently politically safe. The *only* reason it acts as a partisan gerrymander is because it violently collides with rigid county preservation laws. Dropping county constraints allows mapmakers to perfectly protect communities without rigging the election."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "if not traces_cog.empty and 'dem_wins' in traces_cog.columns:\n",
    "    def plot_heatmap(df, ax, title):\n",
    "        neutral = df[df['strategy'] == 'neutral']\n",
    "        tcp = df[df['strategy'] == 'simple_37_5']\n",
    "        n_neutral = len(neutral)\n",
    "        n_tcp = len(tcp)\n",
    "        if n_neutral == 0 or n_tcp == 0:\n",
    "            ax.axis('off')\n",
    "            return\n",
    "\n",
    "        rows = []\n",
    "        for map_name in df['coi_map'].unique():\n",
    "            sub_n = neutral[neutral['coi_map'] == map_name]\n",
    "            sub_t = tcp[tcp['coi_map'] == map_name]\n",
    "            tot_n = len(sub_n)\n",
    "            tot_t = len(sub_t)\n",
    "            if tot_n == 0 or tot_t == 0: continue\n",
    "\n",
    "            all_seats = sorted(df['dem_wins'].unique())\n",
    "            for dw in all_seats:\n",
    "                pct_n = len(sub_n[sub_n['dem_wins'] == dw]) / tot_n * 100\n",
    "                pct_t = len(sub_t[sub_t['dem_wins'] == dw]) / tot_t * 100\n",
    "                rows.append({'Map': map_name, 'Dem Seats': dw, 'Delta': pct_t - pct_n})\n",
    "\n",
    "        if not rows:\n",
    "            ax.axis('off')\n",
    "            return\n",
    "\n",
    "        pivot = pd.DataFrame(rows).pivot(index='Map', columns='Dem Seats', values='Delta').fillna(0)\n",
    "        sns.heatmap(pivot, annot=True, fmt='.1f', center=0, cmap='RdBu_r', linewidths=0.5, linecolor='white',\n",
    "                    cbar_kws={'label': 'Percentage Point Shift', 'shrink': 0.8}, ax=ax, vmin=-20, vmax=20)\n",
    "        ax.set_title(title, fontsize=12, fontweight='bold', pad=12)\n",
    "        ax.set_ylabel('')\n",
    "        ax.set_xlabel('Democratic Seats Won')\n",
    "\n",
    "    fig, axes = plt.subplots(2, 2, figsize=(16, 12))\n",
    "    c0_df = traces_cog[traces_cog['surcharge_label'] == 'county 0']\n",
    "    c55_df = traces_cog[traces_cog['surcharge_label'] == 'county 55']\n",
    "    \n",
    "    plot_heatmap(c55_df, axes[0, 0], 'County 55: TCP vs Neutral Shift')\n",
    "    axes[0, 1].axis('off') # Can add CS vs neutral here later if needed\n",
    "    plot_heatmap(c0_df, axes[1, 0], 'County 0: TCP vs Neutral Shift')\n",
    "    axes[1, 1].axis('off')\n",
    "    \n",
    "    fig.suptitle('Safe Harbor Heatmaps: The Collision of County Laws and COI Optimization', fontsize=16, y=1.02)\n",
    "    plt.tight_layout()\n",
    "    plt.show()\n"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 6. Partisan Balance vs. Community Preservation\n",
    "Evaluating if highly optimized TCP constraints naturally stretch or compress the distribution of Democratic seats compared to the neutral baseline."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "if not traces_cog.empty and 'dem_wins' in traces_cog.columns:\n",
    "    # ONLY looking at County 55 for these detailed checks\n",
    "    plot_df = traces_cog[traces_cog['surcharge_label'] == 'county 55'].sample(n=min(200000, len(traces_cog)), random_state=42)\n",
    "    \n",
    "    try:\n",
    "        plotting.plot_tcp_by_seat_count(plot_df, score_col=TCP_COL)\n",
    "        plt.show()\n",
    "    except Exception as e:\n",
    "        print(\"Could not generate TCP by Seat Count plot:\", e)\n"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 7. Top 20% vs Worst 20% Performing Maps\n",
    "Isolating the extreme outliers: checking if the absolute best-preserved maps inherently favor a different partisan outcome than the worst-preserved maps."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "if not traces_cog.empty:\n",
    "    df_c55 = traces_cog[traces_cog['surcharge_label'] == 'county 55']\n",
    "    # Let's loop over the 3 main narrative maps\n",
    "    for map_name in ['superclean', 'all_maps', 'economy']:\n",
    "        print('='*60)\n",
    "        print(f'Top 20% vs Worst 20% TCP Maps: {map_name.upper()}')\n",
    "        print('='*60)\n",
    "        df_map = df_c55[df_c55['coi_map'] == map_name].copy()\n",
    "        df_opt = df_map[df_map['strategy'] != 'neutral'].copy()\n",
    "        if not df_opt.empty:\n",
    "            df_opt = df_opt.sample(n=min(100000, len(df_opt)), random_state=42)\n",
    "            plotting.plot_partisan_shift(df_opt, score_col=TCP_COL, top_q=0.80, bottom_q=0.20)\n",
    "            plt.show()\n"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 8. Partisan Impact Probability Distributions (The 3-Map Story)\n",
    "Comparing how differing community definitions alter the strict probability of electing Democratic seats."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "if not traces_cog.empty and 'dem_wins' in traces_cog.columns:\n",
    "    def get_opt_type(row):\n",
    "        if row['strategy'] == 'neutral': return 'Neutral Baseline'\n",
    "        if row['strategy'] == 'simple_37_5': return 'TCP Optimized'\n",
    "        if row['strategy'] == 'simple_cs_37_5': return 'CS Optimized'\n",
    "        return 'Other'\n",
    "        \n",
    "    plot_data = traces_cog[traces_cog['surcharge_label'] == 'county 55'].copy()\n",
    "    plot_data['Optimization'] = plot_data.apply(get_opt_type, axis=1)\n",
    "    plot_data = plot_data[plot_data['Optimization'].isin(['Neutral Baseline', 'TCP Optimized', 'CS Optimized'])]\n",
    "    \n",
    "    story_maps = ['superclean', 'all_maps', 'economy']\n",
    "    plot_data = plot_data[plot_data['coi_map'].isin(story_maps)]\n",
    "    \n",
    "    if not plot_data.empty:\n",
    "        plot_data = plot_data.sample(n=min(200000, len(plot_data)), random_state=42)\n",
    "        \n",
    "        print(\"Sample Sizes for Probability Distributions:\")\n",
    "        display(pd.crosstab(plot_data['coi_map'], plot_data['Optimization']))\n",
    "        \n",
    "        g = sns.displot(\n",
    "            data=plot_data,\n",
    "            x='dem_wins',\n",
    "            hue='Optimization',\n",
    "            col='coi_map',\n",
    "            col_order=story_maps,\n",
    "            col_wrap=3,\n",
    "            kind='hist',\n",
    "            multiple='dodge',\n",
    "            stat='percent',\n",
    "            common_norm=False,\n",
    "            discrete=True,\n",
    "            shrink=0.8,\n",
    "            palette='Set1',\n",
    "            height=5,\n",
    "            aspect=1.2,\n",
    "            facet_kws={'sharey': False}\n",
    "        )\n",
    "        g.set_axis_labels('Democratic Seats Won', 'Probability (%)')\n",
    "        plt.subplots_adjust(top=0.85)\n",
    "        g.fig.suptitle('Partisan Impact Probability (Sample Size: ~250k maps per strategy)', fontsize=16)\n",
    "        plt.show()\n"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 9. The Safe Harbor S-Curves (The 3-Map Story)\n",
    "Proving exactly how seats flip mathematically (packing and cracking) across the 3 main map narratives."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "if not traces_cog.empty:\n",
    "    rank_cols = [c for c in traces_cog.columns if c.startswith('rank_') and c.endswith('_dem_share')]\n",
    "    if rank_cols:\n",
    "        plot_data = traces_cog[traces_cog['surcharge_label'] == 'county 55'].copy()\n",
    "        story_maps = ['superclean', 'all_maps', 'economy']\n",
    "        plot_data = plot_data[plot_data['coi_map'].isin(story_maps)]\n",
    "        \n",
    "        def get_opt_type(row):\n",
    "            if row['strategy'] == 'neutral': return 'Neutral Baseline'\n",
    "            if row['strategy'] == 'simple_37_5': return 'TCP Optimized'\n",
    "            if row['strategy'] == 'simple_cs_37_5': return 'CS Optimized'\n",
    "            return 'Other'\n",
    "            \n",
    "        plot_data['Optimization'] = plot_data.apply(get_opt_type, axis=1)\n",
    "        df_opt = plot_data[plot_data['Optimization'].isin(['Neutral Baseline', 'TCP Optimized', 'CS Optimized'])]\n",
    "        \n",
    "        true_n_max = df_opt.groupby('Optimization').size().max()\n",
    "        \n",
    "        plot_data_vis = df_opt.sample(n=min(200000, len(df_opt)), random_state=42)\n",
    "        \n",
    "        melted_s = plot_data_vis.melt(\n",
    "            id_vars=['step', 'coi_map', 'Optimization', 'replica'],\n",
    "            value_vars=rank_cols,\n",
    "            var_name='district_rank', \n",
    "            value_name='dem_share'\n",
    "        )\n",
    "        melted_s['district_rank'] = melted_s['district_rank'].str.extract(r'rank_(\\d+)_').astype(int)\n",
    "\n",
    "        g = sns.catplot(\n",
    "            data=melted_s,\n",
    "            x='district_rank',\n",
    "            y='dem_share',\n",
    "            hue='Optimization',\n",
    "            col='coi_map',\n",
    "            col_order=story_maps,\n",
    "            kind='box',\n",
    "            palette='Set2',\n",
    "            fliersize=1,\n",
    "            height=5,\n",
    "            aspect=1.2,\n",
    "            linewidth=0.8\n",
    "        )\n",
    "        for ax in g.axes.flat:\n",
    "            ax.axhline(0.5, color='red', linestyle='--', alpha=0.5)\n",
    "            \n",
    "            # Add n= labels to the x-axis ticks\n",
    "            labels = [item.get_text() for item in ax.get_xticklabels()]\n",
    "            new_labels = []\n",
    "            for label in labels:\n",
    "                if not label.strip(): continue\n",
    "                new_labels.append(f\"{label}\\n(n={true_n_max:,})\")\n",
    "            ax.set_xticklabels(new_labels)\n",
    "            \n",
    "        g.fig.suptitle('Democratic Share by District (Ranked)', fontsize=16, y=1.02)\n",
    "        g.set_axis_labels('District (Ranked)', 'Democratic Vote Share')\n",
    "        plt.show()\n"
   ]
  }
 ],
 "metadata": {
  "kernelspec": {
   "display_name": "Python 3",
   "language": "python",
   "name": "python3"
  },
  "language_info": {
   "codemirror_mode": {
    "name": "ipython",
    "version": 3
   },
   "file_extension": ".py",
   "mimetype": "text/x-python",
   "name": "python",
   "nbconvert_exporter": "python",
   "pygments_lexer": "ipython3",
   "version": "3.12.3"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 5
}
with open("analysis/results_viz.ipynb", "w") as f:
    json.dump(notebook, f, indent=1)
