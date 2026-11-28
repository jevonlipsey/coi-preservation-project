import os
import gc
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

os.makedirs('Images', exist_ok=True)
sns.set_theme(style='whitegrid', font_scale=1.1)

def generate_chamber_scaling():
    print('Generating chamber scaling plot...')
    df = pd.read_parquet('data/derived/legacy/master_df.parquet')
    lvl_order = ['cog', 'ss', 'sh']
    lvl_df = df.copy()
    lvl_df['dist_level'] = pd.Categorical(lvl_df['dist_level'], categories=lvl_order, ordered=True)
    
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.boxplot(
        data=lvl_df, 
        x='dist_level', 
        y='mean_tcp', 
        hue='coi_map', 
        palette='tab10',
        ax=ax
    )
    ax.set_title('TCP Degradation Across Legislative District Scaling', fontsize=15, fontweight='bold', pad=12)
    ax.set_xlabel('Legislative Scale (cog = 8, ss = 35, sh = 65 Districts)', fontsize=12)
    ax.set_ylabel('Mean TCP Score', fontsize=12)
    ax.set_xticks(range(3))
    ax.set_xticklabels(['Congressional (8)', 'State Senate (35)', 'State House (65)'])
    ax.legend(title='COI Collection', bbox_to_anchor=(1.02, 1), loc='upper left', fontsize=10)
    plt.tight_layout()
    
    fig.savefig('Images/chamber_scaling.pdf', dpi=300, bbox_inches='tight')
    fig.savefig('Images/chamber_scaling.png', dpi=300, bbox_inches='tight')
    plt.close(fig)
    print('Saved Images/chamber_scaling.pdf and .png')

def generate_partisan_histograms():
    print('Generating partisan impact histograms...')
    cols = ['coi_map', 'strategy', 'surcharge_label', 'dem_wins']
    traces = pd.read_parquet('data/derived/legacy/traces_cog.parquet', columns=cols)
    
    maps_to_plot = ['economy', 'representable', 'all_maps']
    df = traces[(traces['coi_map'].isin(maps_to_plot)) & (traces['surcharge_label'] == 'county 55')].copy()
    
    def get_opt_type(s):
        if s == 'neutral': return 'Neutral Baseline'
        if s == 'simple_37_5': return 'TCP Optimized'
        return None
        
    df['Optimization'] = df['strategy'].apply(get_opt_type)
    df = df.dropna(subset=['Optimization'])
    
    means = df.groupby(['coi_map', 'Optimization'])['dem_wins'].mean().reset_index()
    
    fig, axes = plt.subplots(1, 3, figsize=(18, 5.5), sharey=True)
    colors = {'Neutral Baseline': '#4C72B0', 'TCP Optimized': '#DD8452'}
    title_map = {
        'economy': 'Economy COIs',
        'representable': 'Representable COIs',
        'all_maps': 'All Maps (Aggregated)'
    }
    
    for i, m in enumerate(maps_to_plot):
        ax = axes[i]
        m_data = df[df['coi_map'] == m]
        
        sns.histplot(
            data=m_data,
            x='dem_wins',
            hue='Optimization',
            multiple='dodge',
            stat='percent',
            common_norm=False,
            discrete=True,
            shrink=0.8,
            palette=colors,
            ax=ax,
            alpha=0.85,
            legend=False
        )
        
        mean_neu = means[(means['coi_map'] == m) & (means['Optimization'] == 'Neutral Baseline')]['dem_wins'].values[0]
        mean_tcp = means[(means['coi_map'] == m) & (means['Optimization'] == 'TCP Optimized')]['dem_wins'].values[0]
        
        ax.axvline(mean_neu, color=colors['Neutral Baseline'], linestyle='--', linewidth=2.5, label=f'Neutral Mean: {mean_neu:.2f}')
        ax.axvline(mean_tcp, color=colors['TCP Optimized'], linestyle='-', linewidth=2.5, label=f'TCP Mean: {mean_tcp:.2f}')
        
        ax.set_title(title_map[m], fontsize=15, fontweight='bold')
        ax.set_xlabel('Democratic Seats Won (out of 8)', fontsize=12)
        if i == 0:
            ax.set_ylabel('Empirical Probability (%)', fontsize=12)
        ax.legend(loc='upper right', fontsize=11)
        ax.set_xticks(range(2, 8))
        
    fig.suptitle('Partisan Shift in Congressional Seats under TCP Optimization (County Surcharge: 55)', fontsize=16, fontweight='bold', y=1.02)
    plt.tight_layout()
    fig.savefig('Images/partisan_histograms_c55.pdf', dpi=300, bbox_inches='tight')
    fig.savefig('Images/partisan_histograms_c55.png', dpi=300, bbox_inches='tight')
    plt.close(fig)
    print('Saved Images/partisan_histograms_c55.pdf and .png')

def generate_scurves():
    print('Generating S-curve boxplots...')
    cols = ['step', 'coi_map', 'strategy', 'surcharge_label', 'replica']
    # find rank columns
    traces_head = pd.read_parquet('data/derived/legacy/traces_cog.parquet', columns=['coi_map'])
    import pyarrow.parquet as pq
    schema = pq.read_schema('data/derived/legacy/traces_cog.parquet')
    rank_cols = [n for n in schema.names if n.startswith('rank_') and n.endswith('_dem_share')]
    
    needed_cols = cols + rank_cols
    traces = pd.read_parquet('data/derived/legacy/traces_cog.parquet', columns=needed_cols)
    
    story_maps = ['economy', 'representable', 'all_maps']
    df = traces[(traces['surcharge_label'] == 'county 55') & (traces['coi_map'].isin(story_maps))].copy()
    
    def get_opt(s):
        if s == 'neutral': return 'Neutral Baseline'
        if s == 'simple_37_5': return 'TCP Optimized'
        return None
        
    df['Optimization'] = df['strategy'].apply(get_opt)
    df = df.dropna(subset=['Optimization'])
    
    df_sample = df.sample(n=min(150000, len(df)), random_state=42)
    
    melted = df_sample.melt(
        id_vars=['step', 'coi_map', 'Optimization', 'replica'],
        value_vars=rank_cols,
        var_name='district_rank',
        value_name='dem_share'
    )
    melted['district_rank'] = melted['district_rank'].str.extract(r'rank_(\d+)_').astype(int)
    
    title_map = {
        'economy': 'Economy COIs',
        'representable': 'Representable COIs',
        'all_maps': 'All Maps (Aggregated)'
    }
    melted['coi_map_title'] = melted['coi_map'].map(title_map)
    
    g = sns.catplot(
        data=melted,
        x='district_rank',
        y='dem_share',
        hue='Optimization',
        col='coi_map_title',
        col_order=['Economy COIs', 'Representable COIs', 'All Maps (Aggregated)'],
        kind='box',
        palette={'Neutral Baseline': '#4C72B0', 'TCP Optimized': '#DD8452'},
        fliersize=0.5,
        height=4.8,
        aspect=1.2,
        linewidth=0.8
    )
    for ax in g.axes.flat:
        ax.axhline(0.5, color='darkred', linestyle='--', linewidth=1.5, alpha=0.8)
        ax.set_xlabel('Ranked District (Least to Most Dem)', fontsize=11)
        ax.set_ylabel('Democratic Vote Share', fontsize=11)
        
    g.fig.subplots_adjust(top=0.85)
    g.fig.suptitle('District Partisan S-Curves: Vote Share Shifts by COI Collection', fontsize=15, fontweight='bold')
    g.savefig('Images/scurve_3_maps.pdf', dpi=300, bbox_inches='tight')
    g.savefig('Images/scurve_3_maps.png', dpi=300, bbox_inches='tight')
    plt.close()
    print('Saved Images/scurve_3_maps.pdf and .png')

def generate_mixing_plot():
    print('Generating mixing convergence plot...')
    import pyarrow.parquet as pq
    schema = pq.read_schema('data/derived/legacy/traces_cog.parquet')
    rank_cols = [n for n in schema.names if n.startswith('rank_') and n.endswith('_dem_share')]
    
    cols = ['strategy', 'surcharge_label', 'coi_map', 'replica'] + rank_cols
    df = pd.read_parquet('data/derived/legacy/traces_cog.parquet', columns=cols)
    sub = df[(df['surcharge_label'] == 'county 55') & (df['strategy'] == 'simple_37_5') & (df['coi_map'] == 'representable')].copy()
    
    sub_sample = sub.sample(n=min(50000, len(sub)), random_state=42)
    
    melted = sub_sample.melt(
        id_vars=['replica'],
        value_vars=rank_cols,
        var_name='district_rank',
        value_name='dem_share'
    )
    melted['district'] = melted['district_rank'].str.extract(r'rank_(\d+)_').astype(int)
    melted['Seed'] = melted['replica'].map({'v1': 'Seed 1', 'v2': 'Seed 2'})
    
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.boxplot(
        data=melted,
        x='district',
        y='dem_share',
        hue='Seed',
        palette={'Seed 1': '#4C72B0', 'Seed 2': '#DD8452'},
        fliersize=0.5,
        linewidth=0.9,
        ax=ax
    )
    ax.axhline(0.5, color='darkred', linestyle='--', linewidth=1.2, alpha=0.7)
    ax.set_title('MCMC Mixing Diagnostic: District Vote Share Across Independent Seeds', fontsize=14, fontweight='bold', pad=10)
    ax.set_xlabel('Ordered District (Least to Most Democratic)', fontsize=11)
    ax.set_ylabel('Democratic Vote Share', fontsize=11)
    ax.legend(title='Chain Run', loc='upper left', fontsize=10)
    plt.tight_layout()
    
    fig.savefig('Images/mixing_convergence.pdf', dpi=300, bbox_inches='tight')
    fig.savefig('Images/mixing_convergence.png', dpi=300, bbox_inches='tight')
    plt.close(fig)
    print('Saved Images/mixing_convergence.pdf and .png')

def main():
    generate_chamber_scaling()
    generate_partisan_histograms()
    generate_scurves()
    generate_mixing_plot()
    print('All figures successfully generated in Images/!')

if __name__ == '__main__':
    main()
