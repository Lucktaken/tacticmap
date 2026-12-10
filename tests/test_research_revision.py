"""Leakage and dependency checks for the retrospective content revision."""
import copy

import numpy as np
import pandas as pd

from tacticmap.research_revision import adjusted, fit_adjustment, forward_folds, fixture_bootstrap_weights, fit_discovery_adjustment, discovery_profiles


def test_nuisance_effect_is_training_only_and_remains_fixed_on_query():
    train=pd.DataFrame({'possession_share':[.2,.4,.6,.8], 'height':[14.,18.,22.,26.]})
    fit=fit_adjustment(train,['height'],['possession_share'])
    snapshot=copy.deepcopy(fit)
    assert np.max(np.abs(adjusted(train,fit)))<1e-12
    query=pd.DataFrame({'possession_share':[.9,.1], 'height':[100.,100.]})
    assert np.allclose(adjusted(query,fit).ravel(),[72.,88.])
    assert fit==snapshot


def test_forward_folds_keep_opponents_together_and_preserve_time():
    rows=[]
    for i in range(20):
        for side in [0,1]:
            rows.append({'match_id':f'm{i:02}','date':f'2020-01-{i+1:02}','team':side})
    frame=pd.DataFrame(rows)
    folds=list(forward_folds(frame,[.4,.6,.8,1.]))
    assert len(folds)==3
    for fit,valid in folds:
        assert set(fit.match_id).isdisjoint(valid.match_id)
        assert fit.date.max()<valid.date.min()
        assert fit.groupby('match_id').size().eq(2).all()
        assert valid.groupby('match_id').size().eq(2).all()


def test_bootstrap_weights_share_whole_fixture_draws():
    frame=pd.DataFrame({'match_id':['a','a','b','b','c','c']})
    weights,ids=fixture_bootstrap_weights(frame,100,np.random.default_rng(1))
    assert ids==['a','b','c']
    assert np.array_equal(weights[:,0],weights[:,1])
    assert np.array_equal(weights[:,2],weights[:,3])
    assert np.all(weights.sum(axis=1)==len(frame))


def test_club_unit_adjustment_does_not_substitute_the_match_regression():
    rows=[]
    for team,base in enumerate([.2,.4,.6,.8]):
        for delta in [-.1,.1]:
            rows.append({'team':str(team),'possession_share':base+delta,'height':20+2*base+10*delta})
    frame=pd.DataFrame(rows)
    clubfit=fit_discovery_adjustment(frame,['height'],['possession_share'],'club_profile')
    matchfit=fit_discovery_adjustment(frame,['height'],['possession_share'],'team_match')
    assert np.max(np.abs(discovery_profiles(frame,clubfit,'club_profile').to_numpy()))<1e-12
    assert abs(clubfit['coefficients'][1][0]-matchfit['coefficients'][1][0])>.1
