import sys, json, pandas as pd, numpy as np
sys.path.insert(0, '.')
from gerrychain import Graph, Partition
from gerrychain.updaters import county_splits, cut_edges
from coi import scoring
rows=[]
maps=['all_maps','community','economy','government_based','mixed_fillers','people_based','representable','superclean']
for lvl in ['cog','ss','sh']:
    for m in maps:
        g=Graph.from_json(f'data/inputs/coi-graphs/co_{lvl}_{m}.json')
        g.graph['WEIGHT_MAP']=json.load(open('coi/weights/test_weights.json'))
        asg={n:g.nodes[n]['district_2021'] for n in g.nodes}
        bad=[n for n,v in asg.items() if v is None or (isinstance(v,float) and np.isnan(v))]
        ups={'_coi_state':scoring.coi_district_pops,'_partisan':scoring.partisan_data,
             'unweighted_tcp_score':scoring.calculate_unweighted_tcp,'weighted_tcp_score':scoring.calculate_weighted_tcp,
             'communities_split':scoring.communities_split,'community_fragments':scoring.community_fragments,
             'effective_splits':scoring.effective_splits,'sr_entropy':scoring.square_root_entropy,
             'shannon_entropy':scoring.shannon_entropy,'even_splits':scoring.even_splits,'cut_edges':cut_edges,
             'dem_wins':scoring.count_dem_wins,'dem_share':scoring.dem_share,
             'county_splits':county_splits('county_splits','COUNTYFP20'),'county_split_count':scoring.count_county_splits}
        p=Partition(g,assignment=asg,updaters=ups)
        pops=[sum(g.nodes[n]['TOTPOP'] for n in nodes) for nodes in p.parts.values()]
        r=dict(level=lvl,coi_map=m,n_parts=len(p.parts),n_bad=len(bad),
               maxdev=max(abs(x/np.mean(pops)-1) for x in pops))
        for k in ['unweighted_tcp_score','weighted_tcp_score','communities_split','community_fragments','effective_splits','sr_entropy','shannon_entropy','even_splits','dem_wins','county_split_count']:
            r[k]=p[k]
        r['cut_edges']=len(p['cut_edges']); r['shares']=json.dumps([round(x,4) for x in p['dem_share']])
        rows.append(r); print(r, flush=True)
pd.DataFrame(rows).to_parquet(f'{sys.argv[1]}/enacted.parquet')
