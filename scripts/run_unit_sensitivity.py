"""Unit-aligned conditional discovery and like-for-like full-season v1 axes."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from tacticmap.research_revision import discovery, pooled_clubs, original_attack
from tacticmap.storage import sha256, write_json


def legacy_axes(frame,provider,ref,specs,config,output):
    train=pooled_clubs(frame[frame.split.eq('train')])
    pooled_attack_cutoff=float(np.median(original_attack(train,ref)+ref['transition_cutoff']))
    pooled_defense_cutoff=float(np.median(train.defensive_activity_height))
    ids=sorted(frame.match_id.unique()); lookup={m:i for i,m in enumerate(ids)}
    rng=np.random.default_rng(config['seed']+11)
    counts=rng.multinomial(len(ids),np.full(len(ids),1/len(ids)),size=config['axes']['bootstrap_fixtures'])
    populations=[{'id':'club:'+team,'team':team,'coach':'','kind':'club_season','rows':rows} for team,rows in frame.groupby('team',sort=True)]
    for spec in specs:
        if spec['provider']==provider and spec['role']=='focal_quadrant':
            populations.append({**spec,'kind':'verified_coach_spell','rows':frame[frame.team.eq(spec['team']) & frame.coach.eq(spec['coach'])]})
    output_rows=[]
    for pop in populations:
        rows=pop['rows'].reset_index(drop=True)
        if rows.empty: continue
        weights=counts[:,[lookup[m] for m in rows.match_id]]
        q=rows.quick_progressions_10.sum()/rows.eligible_recoveries.sum()
        s=rows.transition_shots_10.sum()/rows.shots.sum()
        attack=float(np.mean((np.array([q,s])-ref['means'])/ref['scale']))
        locations=[np.asarray(v,float) for v in rows.def_x]
        defense=float(np.median(np.concatenate(locations)))
        bq=weights@rows.quick_progressions_10.to_numpy()/ (weights@rows.eligible_recoveries.to_numpy())
        bs=weights@rows.transition_shots_10.to_numpy()/ (weights@rows.shots.to_numpy())
        ba=((np.column_stack([bq,bs])-ref['means'])/ref['scale']).mean(axis=1)
        bd=[]
        for w in weights:
            ix=np.repeat(np.arange(len(rows)),w)
            bd.append(np.median(np.concatenate([locations[j] for j in ix])) if len(ix) else np.nan)
        bd=np.asarray(bd)
        for mode,ac,dc in [('original_v1_cutoffs',ref['transition_cutoff'],ref['defense_cutoff']),('pooled_training_club_cutoffs',pooled_attack_cutoff,pooled_defense_cutoff)]:
            values=np.column_stack([ba-ac,bd-dc]); point=[attack-ac,defense-dc]
            low,high=np.nanquantile(values,[.025,.975],axis=0)
            probabilities={name:float(np.mean((values[:,0]*a>0)&(values[:,1]*d>0))) for a,d,name in [(1,1,'transition_high'),(1,-1,'transition_deep'),(-1,1,'organized_high'),(-1,-1,'organized_deep')]}
            row={'provider':provider,'id':pop['id'],'team':pop['team'],'coach':pop['coach'],'kind':pop['kind'],
                 'cutoffs':mode,'matches':len(rows),'attack':point[0],'defense':point[1],
                 'attack_low':low[0],'attack_high':high[0],'defense_low':low[1],'defense_high':high[1],
                 'modal_quadrant':max(probabilities,key=probabilities.get),'modal_frequency':max(probabilities.values()),
                 'attack_cutoff':ac,'defense_cutoff':dc,'scope':'Full-season descriptive original two-component axis; not a new predictive test'}
            row.update({'p_'+k:v for k,v in probabilities.items()});output_rows.append(row)
    pd.DataFrame(output_rows).to_csv(output/f'{provider}_legacy_full_season_axes.csv',index=False)


def main():
    root=Path(__file__).resolve().parents[1]
    config=json.loads((root/'configs/research_revision_v2.json').read_text(encoding='utf-8'))
    setting=root/'configs/research_unit_sensitivity.json'
    output=root/'reports/revision_v2'; artifacts=root/'artifacts/revision_v2'
    table=pd.read_parquet(root/'data/processed/team_match_features.parquet')
    table=table[table.context.eq('all')].copy();table.team_id=table.team_id.astype(str)
    strength=pd.read_csv(root/'reports/opponent_strength.csv',dtype={'team_id':str})
    table=table.merge(strength[['match_id','team_id','opponent_prematch_ppg']],on=['match_id','team_id'],validate='one_to_one',how='left')
    specs=json.loads((root/'configs/cohorts.json').read_text(encoding='utf-8'))['profiles']
    v1=json.loads((root/'artifacts/model/models.json').read_text(encoding='utf-8'))
    with threadpool_limits(limits=1):
        for provider,season in config['references'].items():
            frame=table[table.provider.eq(provider)&table.competition_season.eq(season)].copy()
            discovery(frame[frame.split.eq('train')].reset_index(drop=True),provider,config,output,artifacts,'club_profile','clubunit_')
            legacy_axes(frame,provider,v1[provider]['axis_reference'],specs,config,output)
    write_json(output/'unit_sensitivity_receipt.json',{'protocol_sha256':sha256(setting),'base_protocol_sha256':sha256(root/'configs/research_revision_v2.json'),
        'scope':'Retrospective targeted unit-alignment sensitivity; preserves first-pass match-adjusted outputs'})


if __name__=='__main__': main()
