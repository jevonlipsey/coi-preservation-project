import os
import glob
import sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common.chainio import read_chain, list_chains
import re
import pyarrow as pa
import pyarrow.parquet as pq
from tqdm import tqdm

RESULTS_DIR = 'analysis/results'
STRIDE = 10
TCP_COL = 'unweighted_tcp_score'

def build_cache():
    csv_files = [str(p) for p in list_chains(RESULTS_DIR)]   # csv or compacted parquet
    if not csv_files:
        print(f"No CSVs found in {RESULTS_DIR}")
        return
        
    print(f"Found {len(csv_files)} CSV files. Building cache with STRIDE={STRIDE}...")

    STRATEGY_LIST = [
        'simple_cs_37_5', 'simple_12_5', 'simple_25', 'simple_37_5', 'simple_50', 'neutral',
    ]
    CLASS_MAP = {
        'simple': 'Simple',
        'neutral': 'Baseline',
    }

    summary_rows = []
    
    writers = {}

    for fpath in tqdm(csv_files):
        try:
            df = read_chain(fpath)
        except Exception as e:
            print(f"Error reading {fpath}: {e}")
            continue
            
        if df.empty:
            continue
            
        basename = os.path.basename(fpath)
        normalized_path = fpath.replace('\\', '/')
        
        objective = 'unknown'
        if '/tcp/' in normalized_path:
            objective = 'tcp'
        elif '/cs/' in normalized_path:
            objective = 'cs'

        coi_map = 'unknown'
        for m in ['representable', 'people_based', 'superclean', 'community', 'economy', 'government_based', 'all_maps', 'mixed_fillers', 'aggregated']:
            if f'/{m}/' in normalized_path or f'_{m}_' in basename:
                coi_map = m
                break

        dist_level = 'unknown'
        for lvl in ['cog', 'ss', 'sh']:
            if f'/{lvl}/' in normalized_path or f'_{lvl}_' in basename:
                dist_level = lvl
                break

        strategy = 'unknown'
        for s in STRATEGY_LIST:
            if f'_{s}_' in basename or s == basename.split('_')[0]: 
                strategy = s
                break
        
        strategy_class = CLASS_MAP.get(strategy.split('_')[0], 'Unknown')

        county_surcharge = 0
        coi_surcharge = 0
        match = re.search(r'county_(\d+)_coi_(\d+)', normalized_path)
        if match:
            county_surcharge = int(match.group(1))
            coi_surcharge = int(match.group(2))
        
        surcharge_label = f'county {county_surcharge}'
        if coi_surcharge > 0:
            surcharge_label += f', coi {coi_surcharge}'
            
        replica = 'v1'
        match = re.search(r'_v(\d+)\.(csv|parquet)', basename)
        if match:
            replica = f'v{match.group(1)}'

        share_cols = [c for c in df.columns if 'dem_share' in c]
        mean_dem_wins = df['dem_wins'].mean() if 'dem_wins' in df.columns else None

        summary_rows.append({
            'objective': objective,
            'coi_map': coi_map,
            'dist_level': dist_level,
            'strategy': strategy,
            'strategy_class': strategy_class,
            'county_surcharge': county_surcharge,
            'coi_surcharge': coi_surcharge,
            'surcharge_label': surcharge_label,
            'replica': replica,
            'mean_tcp': df[TCP_COL].mean() if TCP_COL in df.columns else None,
            'max_tcp': df[TCP_COL].max() if TCP_COL in df.columns else None,
            'min_tcp': df[TCP_COL].min() if TCP_COL in df.columns else None,
            'mean_county_splits': df['county_split_count'].mean() if 'county_split_count' in df.columns else None,
            'mean_dem_wins': mean_dem_wins,
        })

        if 'accepted' in df.columns:
            df['rolling_accept_rate'] = df['accepted'].rolling(1000, min_periods=1).mean()
        else:
            if TCP_COL in df.columns and 'county_split_count' in df.columns:
                is_accepted = (df[TCP_COL].diff() != 0) | (df['county_split_count'].diff() != 0)
                df['rolling_accept_rate'] = is_accepted.astype(int).rolling(1000, min_periods=1).mean()
            else:
                df['rolling_accept_rate'] = 0.0

        cols_to_keep = ['step', 'rolling_accept_rate']
        if TCP_COL in df.columns: cols_to_keep.append(TCP_COL)
        if 'county_split_count' in df.columns: cols_to_keep.append('county_split_count')
        if 'communities_split' in df.columns: cols_to_keep.append('communities_split')
        if 'weighted_tcp_score' in df.columns: cols_to_keep.append('weighted_tcp_score')
        if 'dem_wins' in df.columns: cols_to_keep.append('dem_wins')
        cols_to_keep.extend(share_cols)

        # Apply stride
        t = df[cols_to_keep].iloc[::STRIDE].copy()

        if share_cols:
            t['mean_dem_share'] = t[share_cols].mean(axis=1)
            # Add sorted ranks for S-Curve plot
            shares_only = t[share_cols].values.copy()
            shares_only.sort(axis=1)
            for i in range(shares_only.shape[1]):
                t[f'rank_{i+1}_dem_share'] = shares_only[:, i]

        if 'weighted_tcp_score' not in t.columns and TCP_COL in t.columns:
            t['weighted_tcp_score'] = t[TCP_COL]

        t['strategy'] = strategy
        t['strategy_class'] = strategy_class
        t['county_surcharge'] = county_surcharge
        t['surcharge_label'] = surcharge_label
        t['replica'] = replica
        t['objective'] = objective
        t['coi_map'] = coi_map
        t['dist_level'] = dist_level

        table = pa.Table.from_pandas(t)
        if dist_level not in writers:
            schema = table.schema
            writers[dist_level] = pq.ParquetWriter(f'traces_{dist_level}.parquet', schema)
        writers[dist_level].write_table(table)

    for lvl, w in writers.items():
        w.close()
        print(f"Successfully created traces_{lvl}.parquet")
    
    master_df = pd.DataFrame(summary_rows)
    master_df.to_parquet('master_df.parquet')
    print("Successfully created master_df.parquet")

if __name__ == "__main__":
    build_cache()
