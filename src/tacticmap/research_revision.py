"""Retrospective research revision: validity, conditional structure and prediction.

This module writes separate v2 research outputs. It does not alter the frozen v1
model or add a software UI. The reviewed original holdout is exploratory evidence.
"""
from __future__ import annotations

import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist
from scipy.stats import pearsonr, spearmanr
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.covariance import LedoitWolf
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, adjusted_rand_score, balanced_accuracy_score, f1_score, log_loss, silhouette_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from .features import FEATURES, FAMILIES, pool
from .storage import sha256, utc_now, write_json


MODES = ['raw_16', 'possession_adjusted_15', 'context_adjusted_15']
NUISANCE = {'raw_16': [], 'two_feature_baseline': [],
            'possession_adjusted_15': ['possession_share'],
            'context_adjusted_15': ['possession_share', 'opponent_prematch_ppg', 'home']}


def correlation(a, b, method='pearson'):
    a, b = np.asarray(a, float), np.asarray(b, float)
    good = np.isfinite(a) & np.isfinite(b)
    if good.sum() < 4 or np.std(a[good]) < 1e-12 or np.std(b[good]) < 1e-12:
        return np.nan
    return float((pearsonr if method == 'pearson' else spearmanr)(a[good], b[good]).statistic)


def representation_fields(mode):
    if mode == 'two_feature_baseline':
        return ['possession_share', 'forward_pass_share']
    return [f for f in FEATURES if mode == 'raw_16' or f != 'possession_share']


def fit_adjustment(train, fields, nuisances):
    """OLS learns nuisance effects on training rows only; no club labels enter it."""
    y = train[fields].to_numpy(float)
    medians = np.nanmedian(y, axis=0)
    y = np.where(np.isfinite(y), y, medians)
    result = {'features': fields, 'target_medians': medians.tolist(), 'nuisance_fields': nuisances}
    if nuisances:
        z = train[nuisances].to_numpy(float)
        zmed = np.nanmedian(z, axis=0)
        z = np.where(np.isfinite(z), z, zmed)
        design = np.column_stack([np.ones(len(z)), z])
        coef = np.linalg.lstsq(design, y, rcond=None)[0]
        result.update(nuisance_medians=zmed.tolist(), coefficients=coef.tolist(), rank=int(np.linalg.matrix_rank(design)))
    return result


def expected(frame, adjustment):
    if not adjustment['nuisance_fields']:
        return np.zeros((len(frame), len(adjustment['features'])))
    z = frame[adjustment['nuisance_fields']].to_numpy(float)
    z = np.where(np.isfinite(z), z, adjustment['nuisance_medians'])
    return np.column_stack([np.ones(len(z)), z]) @ np.asarray(adjustment['coefficients'])


def adjusted(frame, adjustment):
    y = frame[adjustment['features']].to_numpy(float)
    y = np.where(np.isfinite(y), y, adjustment['target_medians'])
    return y - expected(frame, adjustment)


def club_vectors(frame, adjustment):
    values = pd.DataFrame(adjusted(frame, adjustment), columns=adjustment['features'], index=frame.index)
    values['team'] = frame.team.to_numpy()
    return values.groupby('team', sort=True)[adjustment['features']].mean()


def pooled_clubs(frame):
    records=[]
    for team,rows in frame.groupby('team',sort=True):
        stats=pool(rows)
        records.append({'team':team,**{f:stats[f] for f in FEATURES},'matches':len(rows)})
    return pd.DataFrame(records).set_index('team')


def original_attack(frame, axis_ref):
    return ((frame[axis_ref['components']].to_numpy(float) - axis_ref['means']) / axis_ref['scale']).mean(axis=1) - axis_ref['transition_cutoff']


def reliability(frame, provider, axis_ref, config, output):
    rng = np.random.default_rng(config['seed'])
    rows, opportunity = [], []
    fixtures = frame[['match_id', 'date']].drop_duplicates().sort_values(['date', 'match_id'])
    half_ids = set(fixtures.iloc[:len(fixtures)//2].match_id)
    for name, left, right in [
        ('original_train_vs_holdout', frame[frame.split.eq('train')], frame[frame.split.eq('holdout')]),
        ('chronological_early_half_vs_late_half', frame[frame.match_id.isin(half_ids)], frame[~frame.match_id.isin(half_ids)])]:
        a, b = pooled_clubs(left), pooled_clubs(right)
        teams = a.index.intersection(b.index)
        a, b = a.loc[teams], b.loc[teams]
        a['original_attack_index'], b['original_attack_index'] = original_attack(a, axis_ref), original_attack(b, axis_ref)
        for f in FEATURES + ['original_attack_index']:
            x, y = a[f].to_numpy(float), b[f].to_numpy(float)
            indices = rng.integers(0, len(teams), (config['reliability']['bootstrap_team_profiles'], len(teams)))
            bx,by=x[indices],y[indices]
            bx=bx-bx.mean(axis=1,keepdims=True);by=by-by.mean(axis=1,keepdims=True)
            denominator=np.sqrt(np.square(bx).sum(axis=1)*np.square(by).sum(axis=1))
            boot=np.divide((bx*by).sum(axis=1),denominator,out=np.full(len(indices),np.nan),where=denominator>1e-15)
            good = boot[np.isfinite(boot)]
            rows.append({'provider': provider, 'split_comparison': name, 'feature': f, 'clubs': len(teams),
                         'pearson': correlation(x,y), 'spearman': correlation(x,y,'spearman'),
                         'pearson_low': float(np.quantile(good,.025)) if len(good) else np.nan,
                         'pearson_high': float(np.quantile(good,.975)) if len(good) else np.nan,
                         'interval_scope': 'Club-profile bootstrap; temporal stability, not pure measurement reliability'})
        if name == 'original_train_vs_holdout':
            for team in teams:
                for f in FEATURES + ['original_attack_index']:
                    opportunity.append({'provider':provider,'team':team,'feature':f,'train':a.loc[team,f],'holdout':b.loc[team,f]})
    pd.DataFrame(rows).to_csv(output/f'{provider}_feature_reliability.csv',index=False)
    pd.DataFrame(opportunity).to_csv(output/f'{provider}_temporal_profiles.csv',index=False)
    counts=[]
    for split, group in frame.groupby('split'):
        for field in ['shots','recoveries','eligible_recoveries','pass_attempts','possessions']:
            counts.append({'provider':provider,'split':split,'denominator':field,'team_matches':len(group),
                           'median':group[field].median(),'q10':group[field].quantile(.1),'q90':group[field].quantile(.9)})
    pd.DataFrame(counts).to_csv(output/f'{provider}_opportunity_counts.csv',index=False)
    train=frame[frame.split.eq('train')]
    pooled=pooled_clubs(train)
    dominance=[]
    for unit, values in [('training_match',train),('pooled_training_club',pooled)]:
        for field in FEATURES+['original_attack_index']:
            y=original_attack(values,axis_ref) if field=='original_attack_index' else values[field]
            dominance.append({'provider':provider,'unit':unit,'feature':field,'observations':len(values),
                              'possession_pearson':correlation(values.possession_share,y)})
    pd.DataFrame(dominance).to_csv(output/f'{provider}_dominance_audit.csv',index=False)


def fit_groups(values, algorithm, config, rng_seed=None):
    scaler=StandardScaler().fit(values)
    x=scaler.transform(values)
    candidates=[]
    for k in config['clustering']['candidate_groups']:
        if algorithm=='ward_euclidean':
            estimator=AgglomerativeClustering(n_clusters=k,linkage='ward',compute_distances=True)
        else:
            estimator=KMeans(n_clusters=k,n_init=config['clustering']['kmeans_n_init'],random_state=rng_seed or config['seed'])
        labels=estimator.fit_predict(x)
        minimum=int(np.bincount(labels).min())
        score=float(silhouette_score(x,labels))
        candidates.append({'k':k,'minimum_clubs':minimum,'silhouette':score,'feasible':minimum>=config['clustering']['minimum_clubs_per_group'],
                           'labels':labels,'estimator':estimator})
    feasible=[r for r in candidates if r['feasible']]
    if not feasible:
        return None,candidates
    best_score=max(r['silhouette'] for r in feasible)
    chosen=min([r for r in feasible if r['silhouette']>=best_score-.01],key=lambda r:r['k'])
    labels=chosen['labels']
    medoids=[]
    for label in range(chosen['k']):
        ix=np.flatnonzero(labels==label)
        medoids.append(int(ix[np.argmin(cdist(x[ix],x[ix]).sum(axis=1))]))
    prototypes=x[medoids]
    assigned=cdist(x,prototypes).argmin(axis=1)
    model={'groups':chosen['k'],'silhouette':chosen['silhouette'],'scaler_mean':scaler.mean_.tolist(),
           'scaler_scale':scaler.scale_.tolist(),'prototypes':prototypes.tolist(),'medoid_clubs':[str(values.index[i]) for i in medoids],
           'hierarchical_labels':labels.tolist(),'prototype_labels':assigned.tolist(),'clubs':list(values.index),
           'assignment_fidelity':float(np.mean(assigned==labels))}
    if algorithm=='ward_euclidean':
        model.update(hierarchy_children=chosen['estimator'].children_.tolist(),hierarchy_distances=chosen['estimator'].distances_.tolist())
    for r in candidates:
        r['selected']=r is chosen
    return model,candidates


def cluster_assign(values, model):
    x=(np.asarray(values)-model['scaler_mean'])/model['scaler_scale']
    return cdist(x,model['prototypes']).argmin(axis=1)


def eta_squared(y, labels):
    y=np.asarray(y,float)
    total=float(np.square(y-y.mean()).sum())
    return float(sum(np.sum(labels==k)*(np.mean(y[labels==k])-y.mean())**2 for k in np.unique(labels))/total) if total>0 else np.nan


def discovery_profiles(frame, adjustment, unit):
    if unit=='club_profile':
        columns=list(dict.fromkeys(adjustment['features']+adjustment['nuisance_fields']))
        means=frame.groupby('team',sort=True)[columns].mean()
        return pd.DataFrame(adjusted(means,adjustment),columns=adjustment['features'],index=means.index)
    return club_vectors(frame,adjustment)


def fit_discovery_adjustment(frame, fields, nuisances, unit):
    if unit=='club_profile':
        columns=list(dict.fromkeys(fields+nuisances))
        return fit_adjustment(frame.groupby('team',sort=True)[columns].mean(),fields,nuisances)
    return fit_adjustment(frame,fields,nuisances)


def discovery(train, provider, config, output, artifacts, adjustment_unit='team_match', prefix=''):
    rng=np.random.default_rng(config['seed'])
    ids=np.array(sorted(train.match_id.unique()))
    blocks={k:g for k,g in train.groupby('match_id',sort=True)}
    indices=[rng.integers(0,len(ids),len(ids)) for _ in range(config['clustering']['fixture_pipeline_bootstraps'])]
    models={}; candidates=[]; summary=[]; assignments=[]; stability=[]; residual_audits=[]
    for mode in MODES:
        fields=representation_fields(mode)
        adjustment=fit_discovery_adjustment(train,fields,NUISANCE[mode],adjustment_unit)
        profiles=discovery_profiles(train,adjustment,adjustment_unit)
        possession=train.groupby('team',sort=True).possession_share.mean().reindex(profiles.index)
        if adjustment_unit=='club_profile':
            match_residual=profiles.to_numpy()
            residual_possession=possession
        else:
            match_residual=adjusted(train,adjustment)
            residual_possession=train.possession_share
        for j,f in enumerate(fields):
            residual_audits.append({'provider':provider,'representation':mode,'adjustment_unit':adjustment_unit,'feature':f,'training_possession_r':correlation(residual_possession,match_residual[:,j])})
        for algorithm in ['ward_euclidean','kmeans']:
            model,rows=fit_groups(profiles,algorithm,config)
            candidates.extend({'provider':provider,'representation':mode,'algorithm':algorithm,**{k:v for k,v in r.items() if k not in ['labels','estimator']}} for r in rows)
            if model is None:
                continue
            model.update(adjustment=adjustment,features=fields,adjustment_unit=adjustment_unit,profile_unit='Training club mean match-feature vector; nuisance fitted at '+adjustment_unit+' unit')
            key=mode+'__'+algorithm
            models[key]=model
            pc1=PCA(n_components=1).fit_transform(StandardScaler().fit_transform(profiles))[:,0]
            ratios=[]
            # Refit nuisance, club aggregation, scaler, K selection and prototypes in every resample.
            for b,ix in enumerate(indices):
                sampled=pd.concat([blocks[ids[i]] for i in ix],ignore_index=True)
                adj=fit_discovery_adjustment(sampled,fields,NUISANCE[mode],adjustment_unit)
                boot_profiles=discovery_profiles(sampled,adj,adjustment_unit)
                if len(boot_profiles)!=len(profiles):
                    continue
                fit,_=fit_groups(boot_profiles,algorithm,config,config['seed']+b+1)
                if fit is None:
                    continue
                original_in_boot=discovery_profiles(train,adj,adjustment_unit).reindex(profiles.index)
                labels=cluster_assign(original_in_boot,fit)
                ari=float(adjusted_rand_score(model['prototype_labels'],labels))
                ratios.append(ari)
                stability.append({'provider':provider,'representation':mode,'algorithm':algorithm,'bootstrap':b,'selected_k':fit['groups'],'ari':ari})
            null_scores=[]
            if algorithm=='ward_euclidean':
                covariance=LedoitWolf().fit(StandardScaler().fit_transform(profiles)).covariance_
                for b in range(config['clustering']['gaussian_null_repeats']):
                    null=pd.DataFrame(rng.multivariate_normal(np.zeros(len(fields)),covariance,size=len(profiles)),index=profiles.index)
                    _,ns=fit_groups(null,algorithm,config)
                    feasible=[r['silhouette'] for r in ns if r['feasible']]
                    null_scores.append(max(feasible) if feasible else np.nan)
            null=np.array(null_scores); null=null[np.isfinite(null)]
            # Compare maximum feasible silhouette to maximum-null selection, not a post-selection single K.
            observed_max=max(r['silhouette'] for r in rows if r['feasible'])
            summary.append({'provider':provider,'representation':mode,'algorithm':algorithm,'clubs':len(profiles),
                            'features':len(fields),'selected_k':model['groups'],'silhouette':model['silhouette'],
                            'bootstrap_median_ari':np.median(ratios) if ratios else np.nan,
                            'bootstrap_p10_ari':np.quantile(ratios,.1) if ratios else np.nan,
                            'valid_bootstraps':len(ratios),'possession_eta_squared':eta_squared(possession.to_numpy(),np.array(model['hierarchical_labels'])),
                            'abs_pc1_possession_r':abs(correlation(pc1,possession)),
                            'gaussian_null_p':(1+sum(null>=observed_max))/(len(null)+1) if len(null) else np.nan,
                            'null_repeats':len(null),'assignment_fidelity':model['assignment_fidelity']})
            for j,club in enumerate(profiles.index):
                for f in fields:
                    assignments.append({'provider':provider,'representation':mode,'algorithm':algorithm,'team':club,
                                        'group':model['hierarchical_labels'][j],'prototype_group':model['prototype_labels'][j],
                                        'feature':f,'profile_mean':profiles.loc[club,f],'possession_mean':possession.loc[club]})
            print('Discovered',provider,key,'K',model['groups'],flush=True)
    pd.DataFrame(candidates).to_csv(output/f'{provider}_{prefix}cluster_candidates.csv',index=False)
    pd.DataFrame(summary).to_csv(output/f'{provider}_{prefix}cluster_diagnostics.csv',index=False)
    pd.DataFrame(assignments).to_csv(output/f'{provider}_{prefix}cluster_profiles.csv',index=False)
    pd.DataFrame(stability).to_csv(output/f'{provider}_{prefix}cluster_bootstrap.csv',index=False)
    pd.DataFrame(residual_audits).to_csv(output/f'{provider}_{prefix}residual_audit.csv',index=False)
    write_json(artifacts/f'{provider}_{prefix}cluster_models.json',models)
    return models


def axis_values(rows, adjustment, window=10):
    total=rows.eligible_recoveries.sum()
    attack=float(rows[f'quick_progressions_{window}'].sum()/total) if total>0 else np.nan
    raw_def=np.concatenate([np.asarray(v,float) for v in rows.def_x])
    raw_height=float(np.median(raw_def)) if len(raw_def)>=5 else np.nan
    exp=expected(rows,adjustment)
    adjusted_attack=attack-float(np.dot(exp[:,0],rows.eligible_recoveries)/total) if total>0 else np.nan
    adjusted_locations=np.concatenate([np.asarray(v,float)-e for v,e in zip(rows.def_x,exp[:,1])])
    adjusted_height=float(np.median(adjusted_locations)) if len(adjusted_locations)>=5 else np.nan
    return np.array([attack,raw_height,adjusted_attack,adjusted_height])


def full_season_axes(frame, provider, config, specs, output, artifacts):
    train=frame[frame.split.eq('train')]
    fields=['quick_progression_rate','defensive_activity_height']
    adjustment=fit_adjustment(train,fields,['possession_share'])
    reference=np.stack([axis_values(rows,adjustment) for _,rows in train.groupby('team',sort=True)])
    centers=np.nanmedian(reference,axis=0)
    scales=np.nanstd(reference,axis=0);scales[scales<1e-12]=1
    populations=[{'id':'club:'+team,'team':team,'kind':'club_season','coach':'','rows':rows} for team,rows in frame.groupby('team',sort=True)]
    for spec in specs:
        if spec['provider']==provider and spec['competition_season']==frame.competition_season.iloc[0] and spec['role']=='focal_quadrant':
            subset=frame[frame.team.eq(spec['team']) & frame.coach.eq(spec['coach'])]
            populations.append({**spec,'kind':'verified_coach_spell','rows':subset})
    rng=np.random.default_rng(config['seed']+11)
    ids=np.array(sorted(frame.match_id.unique())); lookup={m:i for i,m in enumerate(ids)}
    counts=rng.multinomial(len(ids),np.full(len(ids),1/len(ids)),size=config['axes']['bootstrap_fixtures'])
    expected_signs={'Pep Guardiola':(-1,1),'Jurgen Klopp':(1,1),'Jose Mourinho':(1,-1),'Arsene Wenger':(-1,-1)}
    rows=[]
    for pop in populations:
        sample=pop['rows'].reset_index(drop=True)
        indices=np.array([lookup[m] for m in sample.match_id])
        point=axis_values(sample,adjustment)
        values=np.empty((len(counts),4))
        exp=expected(sample,adjustment)
        eligible=sample.eligible_recoveries.to_numpy(float)
        quick=sample.quick_progressions_10.to_numpy(float)
        raw_locations=[np.asarray(v,float) for v in sample.def_x]
        adjusted_locations=[v-exp[j,1] for j,v in enumerate(raw_locations)]
        for b,w in enumerate(counts[:,indices]):
            ix=np.repeat(np.arange(len(sample)),w)
            denominator=float(w@eligible)
            if not len(ix) or denominator<=0:
                values[b]=np.nan
                continue
            attack=float(w@quick/denominator)
            raw=np.concatenate([raw_locations[j] for j in ix])
            resid=np.concatenate([adjusted_locations[j] for j in ix])
            values[b]=[attack,np.median(raw) if len(raw)>=5 else np.nan,
                       attack-float(w@(eligible*exp[:,0])/denominator),np.median(resid) if len(resid)>=5 else np.nan]
        for mode,ix in [('raw_recovery_axis',[0,1]),('possession_adjusted_axis',[2,3])]:
            centered=(point[ix]-centers[ix])/scales[ix]
            boot=(values[:,ix]-centers[ix])/scales[ix]
            low,high=np.nanquantile(boot,[.025,.975],axis=0)
            good=np.isfinite(boot).all(axis=1)
            probs={}
            for a,d,name in [(1,1,'transition_high'),(1,-1,'transition_deep'),(-1,1,'organized_high'),(-1,-1,'organized_deep')]:
                probs[name]=float(np.mean((boot[good,0]*a>0)&(boot[good,1]*d>0)))
            signs=expected_signs.get(pop['coach'])
            clear=bool(signs and all(low[j]*signs[j]>0 and high[j]*signs[j]>0 for j in range(2)))
            row={'provider':provider,'population_id':pop['id'],'team':pop['team'],'coach':pop['coach'],'kind':pop['kind'],
                 'representation':mode,'matches':len(sample),'attack':centered[0],'defense':centered[1],
                 'attack_low':low[0],'attack_high':high[0],'defense_low':low[1],'defense_high':high[1],
                 'raw_quick_progression':point[0],'raw_defensive_height':point[1],
                 'modal_quadrant':max(probs,key=probs.get),'modal_frequency':max(probs.values()),
                 'clear_expected_support':clear,'scope':'Full-season descriptive fixture bootstrap; not predictive validation'}
            if signs:
                row.update(point_attack_agrees=bool(centered[0]*signs[0]>0),point_defense_agrees=bool(centered[1]*signs[1]>0),
                           expected_quadrant_frequency=probs[('transition' if signs[0]>0 else 'organized')+('_high' if signs[1]>0 else '_deep')])
            row.update({'p_'+k:v for k,v in probs.items()})
            rows.append(row)
        # A fixed denser-window sensitivity, never chosen by the expected coach positions.
        sensitivity=axis_values(sample,adjustment,15)
        rows[-1]['quick_progression_15s_raw']=sensitivity[0]
    result=pd.DataFrame(rows)
    result.to_csv(output/f'{provider}_full_season_axes.csv',index=False)
    write_json(artifacts/f'{provider}_axis_reference.json',{'adjustment':adjustment,'centers':centers.tolist(),
        'scales':scales.tolist(),'center_population':'Twenty pooled training club profiles',
        'order':['raw_quick_progression','raw_defensive_height','adjusted_progression','adjusted_action_height'],
        'interpretation':'Fixed training cutoffs; full-season descriptive estimates; possession may itself be tactical.'})
    return result


def forward_folds(train, fractions):
    fixtures=train[['match_id','date']].drop_duplicates().sort_values(['date','match_id']).match_id.to_numpy()
    cuts=[int(len(fixtures)*f) for f in fractions]
    for left,right in zip(cuts[:-1],cuts[1:]):
        fit=train[train.match_id.isin(fixtures[:left])]
        valid=train[train.match_id.isin(fixtures[left:right])]
        assert set(fit.match_id).isdisjoint(valid.match_id)
        assert len(fit)==2*fit.match_id.nunique() and len(valid)==2*valid.match_id.nunique()
        yield fit,valid


def fit_classifier(train, mode, algorithm, params, config):
    fields=representation_fields(mode)
    adjustment=fit_adjustment(train,fields,NUISANCE[mode])
    x=adjusted(train,adjustment)
    if algorithm=='multinomial_logistic':
        estimator=make_pipeline(StandardScaler(),LogisticRegression(C=params['C'],max_iter=3000,random_state=config['seed']))
    else:
        estimator=RandomForestClassifier(n_estimators=config['classification']['forest_trees'],
            max_depth=params['max_depth'],min_samples_leaf=params['min_samples_leaf'],random_state=config['seed'],n_jobs=1)
    estimator.fit(x,train.team)
    return {'adjustment':adjustment,'estimator':estimator,'parameters':params,'representation':mode,'algorithm':algorithm}


def classifier_probabilities(frame, bundle):
    return bundle['estimator'].predict_proba(adjusted(frame,bundle['adjustment']))


def predicted(frame,bundle):
    return bundle['estimator'].classes_[classifier_probabilities(frame,bundle).argmax(axis=1)]


def fixture_bootstrap_weights(frame, count, rng):
    ids=sorted(frame.match_id.unique())
    counts=rng.multinomial(len(ids),np.full(len(ids),1/len(ids)),size=count)
    lookup={m:i for i,m in enumerate(ids)}
    return counts[:,[lookup[m] for m in frame.match_id]],ids


def classification(frame, provider, config, output, artifacts):
    import joblib
    train=frame[frame.split.eq('train')].reset_index(drop=True)
    # Home then away, fixed within fixture: permutations retain paired feature blocks.
    test=frame[frame.split.eq('holdout')].sort_values(['match_id','home'],ascending=[True,False]).reset_index(drop=True)
    assert len(test)==2*test.match_id.nunique()
    assert all(len(g)==2 for _,g in test.groupby('match_id'))
    rng=np.random.default_rng(config['seed']+23)
    weights,fixture_ids=fixture_bootstrap_weights(test,config['classification']['paired_bootstrap_fixtures'],rng)
    classifier_results=[];validation=[];predictions=[];importances=[];paired=[];bundles={};success={};fitted_meta={}
    folds=list(forward_folds(train,config['classification']['inner_forward_fractions']))
    for algorithm in ['multinomial_logistic','random_forest']:
        if algorithm=='multinomial_logistic':
            parameters=[{'C':c} for c in config['classification']['logistic_C']]
        else:
            parameters=[{'max_depth':depth,'min_samples_leaf':leaf} for depth,leaf in itertools.product(config['classification']['forest_max_depth'],config['classification']['forest_min_samples_leaf'])]
        for mode in ['two_feature_baseline']+MODES:
            scores=[]
            for pi,params in enumerate(parameters):
                fold_scores=[]
                for fi,(fit,valid) in enumerate(folds):
                    bundle=fit_classifier(fit,mode,algorithm,params,config)
                    score=accuracy_score(valid.team,predicted(valid,bundle))
                    fold_scores.append(score)
                    validation.append({'provider':provider,'algorithm':algorithm,'representation':mode,'parameter_index':pi,
                                       'parameters':json.dumps(params,sort_keys=True),'fold':fi,'fit_fixtures':fit.match_id.nunique(),
                                       'validation_fixtures':valid.match_id.nunique(),'accuracy':score})
                scores.append(float(np.mean(fold_scores)))
            best=int(np.argmax(scores))
            bundle=fit_classifier(train,mode,algorithm,parameters[best],config)
            key=algorithm+'__'+mode;bundles[key]=bundle
            probability=classifier_probabilities(test,bundle)
            classes=bundle['estimator'].classes_
            prediction=classes[probability.argmax(axis=1)]
            correct=(prediction==test.team.to_numpy()).astype(float)
            success[key]=correct
            boot=weights@correct/weights.sum(axis=1)
            classifier_results.append({'provider':provider,'algorithm':algorithm,'representation':mode,'classes':len(classes),
                                       'training_fixtures':train.match_id.nunique(),'training_team_matches':len(train),
                                       'test_fixtures':test.match_id.nunique(),'test_team_matches':len(test),
                                       'accuracy':correct.mean(),'accuracy_low':np.quantile(boot,.025),'accuracy_high':np.quantile(boot,.975),
                                       'balanced_accuracy':balanced_accuracy_score(test.team,prediction),
                                       'macro_f1':f1_score(test.team,prediction,average='macro',zero_division=0),
                                       'log_loss':log_loss(test.team,probability,labels=classes),
                                       'inner_accuracy':scores[best],'parameters':json.dumps(parameters[best],sort_keys=True)})
            for j,row in test.iterrows():
                predictions.append({'provider':provider,'algorithm':algorithm,'representation':mode,'match_id':row.match_id,
                                    'team':row.team,'prediction':prediction[j],'correct':int(correct[j]),
                                    'max_probability':probability[j].max(),'true_class_probability':probability[j,list(classes).index(row.team)]})
            # Inspect single features and whole concept families; do not use these scores for model selection.
            if mode in ['raw_16','possession_adjusted_15']:
                fields=bundle['adjustment']['features']
                base_x=adjusted(test,bundle['adjustment'])
                groups={f:[f] for f in fields}
                groups.update({'family:'+name:[f for f in members if f in fields] for name,members in FAMILIES.items()})
                for name,columns in groups.items():
                    jx=[fields.index(f) for f in columns]
                    if not jx:
                        continue
                    drops=[]
                    for _ in range(config['classification']['permutation_importance_repeats']):
                        order=rng.permutation(len(fixture_ids))
                        ix=np.column_stack([2*order,2*order+1]).ravel()
                        modified=base_x.copy();modified[:,jx]=base_x[ix][:,jx]
                        perm=bundle['estimator'].predict(modified)
                        drops.append(correct.mean()-accuracy_score(test.team,perm))
                    importances.append({'provider':provider,'algorithm':algorithm,'representation':mode,'feature_or_family':name,
                                        'accuracy_drop_mean':np.mean(drops),'permutation_sd':np.std(drops,ddof=1),
                                        'repeats':len(drops),'scope':'Fixed-model paired-fixture permutation, correlated features share importance; not causal attribution'})
            estimator=bundle['estimator']
            export={'adjustment':bundle['adjustment'],'parameters':bundle['parameters'],'classes':list(classes),'algorithm':algorithm}
            if algorithm=='multinomial_logistic':
                scale,lr=estimator.steps[0][1],estimator.steps[1][1]
                export.update(scale_mean=scale.mean_.tolist(),scale_std=scale.scale_.tolist(),coefficients=lr.coef_.tolist(),intercepts=lr.intercept_.tolist())
            else:
                export['local_model']='artifacts/revision_v2/'+provider+'_classifiers.joblib'
            fitted_meta[key]=export
            print('Classified',provider,key,'accuracy',round(correct.mean(),3),flush=True)
    # Every algorithm/representation has exactly the same test fixtures.
    for algorithm in ['multinomial_logistic','random_forest']:
        baseline=success[algorithm+'__two_feature_baseline']
        for mode in MODES:
            difference=success[algorithm+'__'+mode]-baseline
            boot=weights@difference/weights.sum(axis=1)
            fixture_delta=difference.reshape(-1,2).mean(axis=1)
            flips=rng.choice([-1,1],size=(config['classification']['paired_fixture_sign_flips'],len(fixture_delta)))
            perm=(flips@fixture_delta)/len(fixture_delta)
            paired.append({'provider':provider,'algorithm':algorithm,'comparison':mode+'_minus_two_feature_baseline',
                           'accuracy_difference':difference.mean(),'low':np.quantile(boot,.025),'high':np.quantile(boot,.975),
                           'fixture_sign_flip_p':(1+np.sum(np.abs(perm)>=abs(difference.mean())-1e-12))/(len(perm)+1),
                           'test_fixtures':len(fixture_delta),'scope':'Retrospective exploratory; paired fixture bootstrap and sign-flip diagnostic; no multiplicity correction'})
    pd.DataFrame(classifier_results).to_csv(output/f'{provider}_classification.csv',index=False)
    pd.DataFrame(validation).to_csv(output/f'{provider}_inner_validation.csv',index=False)
    pd.DataFrame(predictions).to_csv(output/f'{provider}_match_predictions.csv',index=False)
    pd.DataFrame(importances).to_csv(output/f'{provider}_permutation_importance.csv',index=False)
    pd.DataFrame(paired).to_csv(output/f'{provider}_paired_classification.csv',index=False)
    write_json(artifacts/f'{provider}_classifier_export.json',fitted_meta)
    joblib.dump(bundles,artifacts/f'{provider}_classifiers.joblib',compress=3)


def historical_comparison(table, specs, config, output):
    parity=pd.read_csv(output.parent/'provider_parity.csv')
    fields=parity.loc[parity.screen_pass,'feature'].tolist()
    assert len(fields)==5
    lookup={s['id']:s for s in specs}
    def sample(id):
        s=lookup[id]
        return table[table.provider.eq(s['provider']) & table.competition_season.eq(s['competition_season']) & table.team.eq(s['team']) & table.coach.eq(s['coach'])].reset_index(drop=True)
    city=sample('guardiola_city_2017')
    rng=np.random.default_rng(config['seed']+31)
    result=[]
    def screened_profile(rows):
        sums=rows[['controlled_seconds','both_controlled_seconds','forward_passes','valid_endpoint_passes','pass_attempts','possessions','wide_passes','shots']].sum()
        return {'possession_share':sums.controlled_seconds/sums.both_controlled_seconds,
                'forward_pass_share':sums.forward_passes/sums.valid_endpoint_passes,
                'passes_per_possession':sums.pass_attempts/sums.possessions,
                'wide_pass_share':sums.wide_passes/sums.valid_endpoint_passes,
                'shots_per_100_possessions':100*sums.shots/sums.possessions}
    city_boot=[]
    for ix in rng.integers(0,len(city),(config['historical']['bootstrap_matches'],len(city))):
        values=screened_profile(city.iloc[ix]);city_boot.append([values[f] for f in fields])
    city_boot=np.asarray(city_boot)
    city_point=screened_profile(city)
    for id in ['guardiola_barcelona_2008','guardiola_barcelona_2009','guardiola_barcelona_2010','guardiola_barcelona_2011']:
        barca=sample(id)
        samples=rng.integers(0,len(barca),(config['historical']['bootstrap_matches'],len(barca)))
        boot=[]
        for ix in samples:
            values=screened_profile(barca.iloc[ix]);boot.append([values[f] for f in fields])
        boot=np.asarray(boot);point=screened_profile(barca)
        for j,f in enumerate(fields):
            delta=city_boot[:,j]-boot[:,j]
            result.append({'barcelona_profile':id,'comparison_role':'primary' if id.endswith('2010') else 'prespecified_season_sensitivity',
                           'city_profile':'guardiola_city_2017','barcelona_matches':len(barca),'city_matches':len(city),
                           'feature':f,'barcelona_value':point[f],'city_value':city_point[f],
                           'city_minus_barcelona':city_point[f]-point[f],'low':np.quantile(delta,.025),'high':np.quantile(delta,.975),
                           'provider_screen_pass':True,'scope':'All available verified-coach appearances; independent within-spell bootstrap. World Cup parity is screening, not historical transportability proof; source, era and competition remain confounded.'})
    pd.DataFrame(result).to_csv(output/'guardiola_barcelona_city.csv',index=False)


def run_revision(root: Path):
    import os
    os.environ.setdefault('MPLCONFIGDIR',str(root/'artifacts/matplotlib-cache'))
    config_path=root/'configs/research_revision_v2.json'
    config=json.loads(config_path.read_text(encoding='utf-8'))
    output=root/'reports/revision_v2';output.mkdir(parents=True,exist_ok=True)
    artifacts=root/'artifacts/revision_v2';artifacts.mkdir(parents=True,exist_ok=True)
    protected=['data/processed/team_match_features.parquet','artifacts/model/models.json','configs/model_protocol.json',
               'configs/cohorts.json','configs/simulation_protocol.json','reports/evaluation_lock.json','reports/simulation_lock.json',
               'reports/final_report.pdf','reports/project_presentation.mp4','models/fitted_models.json',
               'SI671_Project_Proposal.docx','SI671_Project_Proposal.pdf','docs/proposal.md']
    before={p:sha256(root/p) for p in protected}
    lock={'protocol_sha256':sha256(config_path),'protected_v1_sha256':before,'inference_scope':config['inference_scope']}
    lock_path=output/'revision_lock.json'
    if lock_path.exists():
        assert json.loads(lock_path.read_text(encoding='utf-8'))==lock,'Revision inputs/protocol changed; use a new explicitly declared version.'
    else:
        write_json(lock_path,lock)
    table=pd.read_parquet(root/config['input'])
    table=table[table.context.eq('all')].copy()
    table.team_id=table.team_id.astype(str)
    strength=pd.read_csv(root/'reports/opponent_strength.csv',dtype={'team_id':str})
    table=table.merge(strength[['match_id','team_id','opponent_prematch_ppg']],on=['match_id','team_id'],how='left',validate='one_to_one')
    specs=json.loads((root/'configs/cohorts.json').read_text(encoding='utf-8'))['profiles']
    v1=json.loads((root/'artifacts/model/models.json').read_text(encoding='utf-8'))
    with threadpool_limits(limits=1):
        for provider,season in config['references'].items():
            frame=table[table.provider.eq(provider)&table.competition_season.eq(season)].copy().reset_index(drop=True)
            assert frame.team.nunique()==20 and frame.match_id.nunique()==380
            print('Auditing reliability',provider,flush=True)
            reliability(frame,provider,v1[provider]['axis_reference'],config,output)
            print('Conditional discovery',provider,flush=True)
            discovery(frame[frame.split.eq('train')].reset_index(drop=True),provider,config,output,artifacts)
            print('Full-season descriptive axes',provider,flush=True)
            full_season_axes(frame,provider,config,specs,output,artifacts)
            print('Match-level predictive diagnostic',provider,flush=True)
            classification(frame,provider,config,output,artifacts)
        print('Guardiola cross-provider screened comparison',flush=True)
        historical_comparison(table,specs,config,output)
    assert before=={p:sha256(root/p) for p in protected},'Frozen v1 evidence changed'
    write_json(output/'run_receipt.json',{'completed_at_utc':utc_now(),'protocol_sha256':sha256(config_path),
        'protected_v1_unchanged':True,'inference_scope':config['inference_scope'],'providers':list(config['references']),
        'outputs':{p.name:sha256(p) for p in sorted(output.glob('*.csv'))}})
    print('Research revision complete; v1 evidence unchanged.',flush=True)
