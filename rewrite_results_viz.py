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
    "if not traces_cog.empty:\n",
    "    # Focus entirely on county 55 (constrained maps)\n",
    "    traces_cog = traces_cog[traces_cog['surcharge_label'] == 'county 55'].copy()\n",
    "print(f\"Loaded {len(master_df)} summaries and {len(traces_cog)} COG traces.\")\n",
    "\n",
    "def get_opt_type(strat):\n",
    "    if strat == 'neutral': return 'Neutral Baseline'\n",
    "    if strat == 'simple_37_5': return 'TCP Optimized'\n",
    "    if strat == 'simple_cs_37_5': return 'CS Optimized'\n",
    "    return 'Other'\n"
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
    "## 3. Top 20% vs Worst 20% (Evaluated Per Map)\n",
    "Averages destroy the story. Here we explicitly evaluate the best and worst maps for specific COI definitions. Does maximizing TCP flip seats depending on the community map chosen?"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "if not traces_cog.empty:\n",
    "    target_maps = ['economy', 'all_maps', 'superclean']\n",
    "    for cmap in target_maps:\n",
    "        print('='*50)\n",
    "        print(f\"Top 20% vs Worst 20% TCP Maps | COI Map: {cmap.upper()}\")\n",
    "        print('='*50)\n",
    "        df_opt = traces_cog[(traces_cog['strategy'] == 'simple_37_5') & (traces_cog['coi_map'] == cmap)].copy()\n",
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
    "## 4. Single Map Deep Dive\n",
    "Choose your specific map to analyze the Partisan Probability Distribution and S-Curve."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "TARGET_MAP = 'economy'\n",
    "\n",
    "if not traces_cog.empty:\n",
    "    plot_data = traces_cog[traces_cog['coi_map'] == TARGET_MAP].copy()\n",
    "    plot_data['Optimization'] = plot_data['strategy'].apply(get_opt_type)\n",
    "    plot_data = plot_data[plot_data['Optimization'].isin(['Neutral Baseline', 'TCP Optimized', 'CS Optimized'])]\n",
    "    \n",
    "    if not plot_data.empty:\n",
    "        n_approx = len(plot_data) // 3\n",
    "        plot_data = plot_data.sample(n=min(100000, len(plot_data)), random_state=42)\n",
    "        \n",
    "        g = sns.displot(\n",
    "            data=plot_data, x='dem_wins', hue='Optimization',\n",
    "            kind='hist', multiple='dodge', stat='percent', common_norm=False, discrete=True, shrink=0.8, palette='Set1', height=5, aspect=1.5\n",
    "        )\n",
    "        g.set_axis_labels('Democratic Seats Won', 'Probability (%)')\n",
    "        plt.subplots_adjust(top=0.9)\n",
    "        g.fig.suptitle(f'Partisan Probability Distribution | Map: {TARGET_MAP.upper()} (Sample Size: ~{n_approx:,})', fontsize=14)\n",
    "        plt.show()\n",
    "\n",
    "        rank_cols = [c for c in plot_data.columns if c.startswith('rank_') and c.endswith('_dem_share')]\n",
    "        if rank_cols:\n",
    "            melted_s = plot_data.melt(id_vars=['step', 'Optimization', 'replica'], value_vars=rank_cols, var_name='district_rank', value_name='dem_share')\n",
    "            melted_s['district_rank'] = melted_s['district_rank'].str.extract(r'rank_(\\d+)_').astype(int)\n",
    "            \n",
    "            plt.figure(figsize=(10, 6))\n",
    "            sns.boxplot(data=melted_s, x='district_rank', y='dem_share', hue='Optimization', palette='Set2', fliersize=1, linewidth=1)\n",
    "            plt.axhline(0.5, color='red', linestyle='--', alpha=0.5)\n",
    "            plt.title(f'Democratic Share by District (Ranked) | Map: {TARGET_MAP.upper()}', fontsize=14)\n",
    "            plt.xlabel('District (Ranked by Democratic Share)')\n",
    "            plt.ylabel('Democratic Vote Share')\n",
    "            plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')\n",
    "            plt.show()\n"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 5. The 3-Map Comparison\n",
    "Side-by-side comparison of `Economy`, `All Maps`, and `Superclean` to definitively show how differing community definitions alter partisan bias."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "if not traces_cog.empty:\n",
    "    target_maps = ['economy', 'all_maps', 'superclean']\n",
    "    plot_data = traces_cog[traces_cog['coi_map'].isin(target_maps)].copy()\n",
    "    plot_data['Optimization'] = plot_data['strategy'].apply(get_opt_type)\n",
    "    plot_data = plot_data[plot_data['Optimization'].isin(['Neutral Baseline', 'TCP Optimized', 'CS Optimized'])]\n",
    "    \n",
    "    if not plot_data.empty:\n",
    "        n_approx = len(plot_data) // 3 // 3\n",
    "        plot_data = plot_data.sample(n=min(200000, len(plot_data)), random_state=42)\n",
    "        \n",
    "        g = sns.displot(\n",
    "            data=plot_data, x='dem_wins', hue='Optimization', col='coi_map', col_order=target_maps,\n",
    "            kind='hist', multiple='dodge', stat='percent', common_norm=False, discrete=True, shrink=0.8, palette='Set1', height=4, aspect=1.2\n",
    "        )\n",
    "        g.set_axis_labels('Democratic Seats Won', 'Probability (%)')\n",
    "        plt.subplots_adjust(top=0.85)\n",
    "        g.fig.suptitle(f'Partisan Probability Distribution (Comparison) | Sample Size = ~{n_approx:,} maps per strategy', fontsize=16)\n",
    "        plt.show()\n",
    "\n",
    "        rank_cols = [c for c in plot_data.columns if c.startswith('rank_') and c.endswith('_dem_share')]\n",
    "        if rank_cols:\n",
    "            melted_s = plot_data.melt(id_vars=['step', 'coi_map', 'Optimization'], value_vars=rank_cols, var_name='district_rank', value_name='dem_share')\n",
    "            melted_s['district_rank'] = melted_s['district_rank'].str.extract(r'rank_(\\d+)_').astype(int)\n",
    "            \n",
    "            g = sns.catplot(\n",
    "                data=melted_s, x='district_rank', y='dem_share', hue='Optimization', col='coi_map', col_order=target_maps,\n",
    "                kind='box', palette='Set2', fliersize=1, height=4, aspect=1.2, linewidth=0.8\n",
    "            )\n",
    "            for ax in g.axes.flat: ax.axhline(0.5, color='red', linestyle='--', alpha=0.5)\n",
    "            g.fig.suptitle('Democratic Share by District (Ranked)', fontsize=16, y=1.05)\n",
    "            g.set_axis_labels('District (Ranked)', 'Democratic Vote Share')\n",
    "            plt.show()\n"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 6. The Mega Grid (All Maps)\n",
    "The complete dataset across all 6 community maps for exhaustive reference."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "if not traces_cog.empty:\n",
    "    plot_data = traces_cog.copy()\n",
    "    plot_data['Optimization'] = plot_data['strategy'].apply(get_opt_type)\n",
    "    plot_data = plot_data[plot_data['Optimization'].isin(['Neutral Baseline', 'TCP Optimized', 'CS Optimized'])]\n",
    "    \n",
    "    if not plot_data.empty:\n",
    "        n_approx = len(plot_data) // plot_data['coi_map'].nunique() // 3\n",
    "        plot_data = plot_data.sample(n=min(200000, len(plot_data)), random_state=42)\n",
    "        \n",
    "        g = sns.displot(\n",
    "            data=plot_data, x='dem_wins', hue='Optimization', col='coi_map', col_wrap=3,\n",
    "            kind='hist', multiple='dodge', stat='percent', common_norm=False, discrete=True, shrink=0.8, palette='Set1', height=4, aspect=1.2\n",
    "        )\n",
    "        g.set_axis_labels('Democratic Seats Won', 'Probability (%)')\n",
    "        plt.subplots_adjust(top=0.9)\n",
    "        g.fig.suptitle(f'Partisan Probability Distribution (All Maps) | Sample Size = ~{n_approx:,} maps per strategy', fontsize=16)\n",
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
