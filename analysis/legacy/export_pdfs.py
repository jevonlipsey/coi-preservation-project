import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import os
import gc

# Setup
os.makedirs('figures', exist_ok=True)
sns.set_theme(style='whitegrid')

def get_opt_type(strat):
    if strat == 'neutral': return 'Neutral Baseline'
    if strat == 'simple_37_5': return 'TCP Optimized'
    if strat == 'simple_cs_37_5': return 'CS Optimized'
    return 'Other'

print("Loading traces_cog.parquet...")
if os.path.exists('traces_cog.parquet'):
    traces_cog = pd.read_parquet('traces_cog.parquet')
    
    print("Generating 3-Map Partisan Probability Chart...")
    plot_data = traces_cog[(traces_cog['surcharge_label'] == 'county 55') & (traces_cog['coi_map'].isin(['all_maps', 'economy', 'superclean']))].copy()
    plot_data['Optimization'] = plot_data['strategy'].apply(get_opt_type)
    plot_data = plot_data[plot_data['Optimization'].isin(['Neutral Baseline', 'TCP Optimized', 'CS Optimized'])]
    
    if not plot_data.empty:
        n_maps_approx = len(plot_data) // 3 // 3 # approx maps per map per strategy
        plot_data = plot_data.sample(n=min(200000, len(plot_data)), random_state=42)
        
        g = sns.displot(
            data=plot_data,
            x='dem_wins',
            hue='Optimization',
            col='coi_map',
            col_order=['economy', 'all_maps', 'superclean'],
            kind='hist',
            multiple='dodge',
            stat='percent',
            common_norm=False,
            discrete=True,
            shrink=0.8,
            palette='Set1',
            height=5,
            aspect=1.2,
            facet_kws={'sharey': False}
        )
        g.set_axis_labels('Democratic Seats Won', 'Probability (%)')
        plt.subplots_adjust(top=0.85)
        g.fig.suptitle(f'Partisan Shifts Based on COI Definition\\n(Sample Size: ~{n_maps_approx:,} maps per strategy)', fontsize=16)
        g.savefig('figures/partisan_probability_3_maps.pdf', dpi=300, bbox_inches='tight')
        plt.close()

    print("Generating 3-Map S-Curves...")
    rank_cols = [c for c in traces_cog.columns if c.startswith('rank_') and c.endswith('_dem_share')]
    if rank_cols and not plot_data.empty:
        melted_s = plot_data.melt(
            id_vars=['step', 'coi_map', 'Optimization', 'replica'],
            value_vars=rank_cols,
            var_name='district_rank', 
            value_name='dem_share'
        )
        melted_s['district_rank'] = melted_s['district_rank'].str.extract(r'rank_(\\d+)_').astype(int)
        
        g = sns.catplot(
            data=melted_s,
            x='district_rank',
            y='dem_share',
            hue='Optimization',
            col='coi_map',
            col_order=['economy', 'all_maps', 'superclean'],
            kind='box',
            palette='Set2',
            fliersize=1,
            height=5,
            aspect=1.2,
            linewidth=0.8
        )
        for ax in g.axes.flat:
            ax.axhline(0.5, color='red', linestyle='--', alpha=0.5)
        g.fig.suptitle('Partisan S-Curves: The 3-Map Story', fontsize=16, y=1.05)
        g.set_axis_labels('District (Ranked)', 'Dem Share')
        g.savefig('figures/scurve_3_maps.pdf', dpi=300, bbox_inches='tight')
        plt.close()

    del traces_cog
    del plot_data
    if 'melted_s' in locals(): del melted_s
    gc.collect()

print("PDF export complete! Check the 'figures' directory.")
