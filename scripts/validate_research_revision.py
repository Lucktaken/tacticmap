"""Check preservation, fixture dependencies and portable research handoff objects."""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from tacticmap.research_revision import adjusted, classifier_probabilities
from tacticmap.storage import sha256, write_json, utc_now


def main():
    root=Path(__file__).resolve().parents[1];out=root/'reports/revision_v2'
    lock=json.loads((out/'revision_lock.json').read_text(encoding='utf-8'))
    assert sha256(root/'configs/research_revision_v2.json')==lock['protocol_sha256']
    for path,digest in lock['protected_v1_sha256'].items():
        assert sha256(root/path)==digest,'Protected v1 evidence changed: '+path
    source=pd.read_parquet(root/'data/processed/team_match_features.parquet')
    source=source[source.context.eq('all')].copy();source.team_id=source.team_id.astype(str)
    strength=pd.read_csv(root/'reports/opponent_strength.csv',dtype={'team_id':str})
    source=source.merge(strength[['match_id','team_id','opponent_prematch_ppg']],on=['match_id','team_id'],how='left',validate='one_to_one')
    max_errors=[]
    for provider,season in [('wyscout','England_2017/2018'),('statsbomb','Premier League_2015/2016')]:
        predictions=pd.read_csv(out/f'{provider}_match_predictions.csv')
        keys=None
        for _,rows in predictions.groupby(['algorithm','representation']):
            current=set(zip(rows.match_id,rows.team))
            if keys is None:keys=current
            assert current==keys
            assert len(rows)==228 and rows.match_id.nunique()==114 and rows.team.nunique()==20
            assert rows.groupby('match_id').size().eq(2).all()
        audit=pd.read_csv(out/f'{provider}_clubunit_residual_audit.csv')
        conditional=audit[~audit.representation.eq('raw_16')]
        assert conditional.training_possession_r.abs().max()<1e-10
        data=source[source.provider.eq(provider)&source.competition_season.eq(season)&source.split.eq('holdout')]
        exports=json.loads((out/f'fitted/{provider}_classifier_export.json').read_text(encoding='utf-8'))
        bundles=joblib.load(root/f'artifacts/revision_v2/{provider}_classifiers.joblib')
        for key,export in exports.items():
            if export['algorithm']!='multinomial_logistic':continue
            x=adjusted(data,export['adjustment'])
            z=(x-export['scale_mean'])/export['scale_std']
            scores=z@np.asarray(export['coefficients']).T+export['intercepts']
            scores-=scores.max(axis=1,keepdims=True)
            probability=np.exp(scores);probability/=probability.sum(axis=1,keepdims=True)
            expected=classifier_probabilities(data,bundles[key])
            error=float(np.max(np.abs(probability-expected)))
            assert error<1e-12
            max_errors.append({'provider':provider,'model':key,'max_probability_error':error})
    boundary=pd.read_csv(out/'axis_boundary_audit.csv')
    assert boundary.p_boundary.between(-1e-12,1+1e-12).all()
    assert len(pd.read_csv(out/'software_profile_summaries.csv'))==1920
    paired=pd.read_csv(out/'paired_classification_with_holm.csv')
    assert len(paired)==12 and (paired.holm_p_across_12>=paired.fixture_sign_flip_p-1e-12).all()
    write_json(out/'validation_receipt.json',{'checked_at_utc':utc_now(),'protected_v1_files_unchanged':len(lock['protected_v1_sha256']),
        'identical_match_test_sets':True,'fixture_dependency_checks':'passed','club_unit_residual_orthogonality':'passed',
        'portable_logistic_checks':max_errors,'software_summary_rows':1920,
        'scope':'Numerical/preservation checks, not independent expert validation or author approval'})
    print('Validated protected v1 artifacts, identical fixture test sets, unit adjustment and eight portable logistic exports.')


if __name__=='__main__':main()
