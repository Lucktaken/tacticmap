"""Generate the content-review manuscript and software-ready summary tables.

This does not regenerate the archived v1 PDF or video and does not build a UI.
"""
import json
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

from tacticmap.features import FEATURES, pool
from tacticmap.storage import sha256, write_json, utc_now
from tacticmap.revision_figures import render

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports/revision_v2'


def table(columns,rows):
    return '\n'.join(['| '+' | '.join(columns)+' |','|'+'|'.join(['---']*len(columns))+'|']+['| '+' | '.join(str(x) for x in r)+' |' for r in rows])


def number(x,digits=3):
    return f'{float(x):.{digits}f}' if pd.notna(x) else 'unavailable'


def main():
    frames={provider:{name:pd.read_csv(OUT/f'{provider}_{name}.csv') for name in [
        'feature_reliability','dominance_audit','opportunity_counts','clubunit_cluster_diagnostics','classification',
        'paired_classification','permutation_importance','legacy_full_season_axes','full_season_axes']}
        for provider in ['wyscout','statsbomb']}
    # Supplementary familywise reporting does not alter a model or select an outcome.
    paired=pd.concat([v['paired_classification'] for v in frames.values()],ignore_index=True)
    order=np.argsort(paired.fixture_sign_flip_p.to_numpy(),kind='stable')
    adjusted=np.minimum(1,np.maximum.accumulate(paired.fixture_sign_flip_p.to_numpy()[order]*(len(paired)-np.arange(len(paired)))))
    paired['holm_p_across_12']=np.nan
    paired.loc[order,'holm_p_across_12']=adjusted
    paired['holm_scope']='Supplementary conservative reporting added after fit; twelve declared learner/representation/provider contrasts. Exploratory, no causal or fresh confirmatory claim.'
    paired.to_csv(OUT/'paired_classification_with_holm.csv',index=False)
    # A missing quadrant probability is not silently absorbed: exact-axis mass is a fifth state.
    axis_audit=[]
    for provider,data in frames.items():
        for source in ['legacy_full_season_axes','full_season_axes']:
            rows=data[source]
            for _,row in rows.iterrows():
                probs={k:row['p_'+k] for k in ['transition_high','transition_deep','organized_high','organized_deep']}
                boundary=max(0.,1-sum(probs.values()))
                assert abs(sum(probs.values())+boundary-1)<1e-10
                probs['boundary']=boundary
                axis_audit.append({'provider':provider,'source_table':source,'id':row.get('id',row.get('population_id')),
                                   'kind':row['kind'],'representation':row.get('cutoffs',row.get('representation')),
                                   'p_boundary':boundary,'modal_five_state':max(probs,key=probs.get),
                                   'modal_five_state_frequency':max(probs.values())})
    pd.DataFrame(axis_audit).to_csv(OUT/'axis_boundary_audit.csv',index=False)
    # Exact v1 point-pattern audit requested by review, kept separate from interval support.
    v1=pd.read_csv(ROOT/'reports/profile_summary.csv')
    v1=v1[v1.provider.eq('wyscout')&v1.split.eq('holdout')&v1.role.eq('focal_quadrant')].merge(pd.read_csv(ROOT/'reports/axis_intervals.csv'),on='id')
    signs={'Pep Guardiola':(-1,1),'Jurgen Klopp':(1,1),'Jose Mourinho':(1,-1),'Arsene Wenger':(-1,-1)}
    point_rows=[]
    for r in v1.itertuples():
        a,d=signs[r.coach]
        freq={k:getattr(r,'p_'+k) for k in ['transition_high','transition_deep','organized_high','organized_deep']}
        pattern=('agreement' if r.transition_index*a>0 else 'boundary' if r.transition_index==0 else 'opposed',
                 'agreement' if r.defensive_index*d>0 else 'boundary' if r.defensive_index==0 else 'opposed')
        point_rows.append({'coach':r.coach,'matches':r.matches,'attack':r.transition_index,'defense':r.defensive_index,
                           'attack_point_pattern':pattern[0],'defense_point_pattern':pattern[1],
                           'modal_quadrant':max(freq,key=freq.get),'modal_frequency':max(freq.values()),'interval_result':r.status})
    points=pd.DataFrame(point_rows);points.to_csv(OUT/'original_holdout_point_patterns.csv',index=False)
    # Small derived profile tables for the later offline software bundle. No raw events copied.
    source=pd.read_parquet(ROOT/'data/processed/team_match_features.parquet')
    dictionary=pd.read_csv(ROOT/'data/feature_dictionary.csv').set_index('feature')
    profiles=[]
    config=json.loads((ROOT/'configs/research_revision_v2.json').read_text(encoding='utf-8'))
    for provider,season in config['references'].items():
        sample=source[source.provider.eq(provider)&source.competition_season.eq(season)&source.context.eq('all')]
        for team,club in sample.groupby('team',sort=True):
            for split,rows in [('train',club[club.split.eq('train')]),('holdout',club[club.split.eq('holdout')]),('full_descriptive',club)]:
                stats=pool(rows)
                for f in FEATURES:
                    profiles.append({'provider':provider,'competition_season':season,'team':team,'period_selection':split,
                                     'population_kind':'club_season','coach_filter':'not_applied','context':'all','aggregation':'pooled_sufficient_statistics',
                                     'feature':f,'value':stats[f],'unit':dictionary.loc[f,'unit'],'matches':len(rows),
                                     'shots':stats['shots'],'recoveries':stats['recoveries'],'eligible_recoveries':stats['eligible_recoveries'],
                                     'defensive_actions':sum(len(v) for v in rows.def_x),'first_date':rows.date.min(),'last_date':rows.date.max(),
                                     'research_version':'2.0.0-research-review'})
    pd.DataFrame(profiles).to_csv(OUT/'software_profile_summaries.csv',index=False)
    fitted=OUT/'fitted';fitted.mkdir(exist_ok=True)
    for pattern in ['*_classifier_export.json','*_cluster_models.json','*_axis_reference.json']:
        for path in (ROOT/'artifacts/revision_v2').glob(pattern):
            shutil.copy2(path,fitted/path.name)
    rq_rows=[
        ['RQ1','All-feature temporal and dominance audit','*_feature_reliability.csv;*_opportunity_counts.csv;*_dominance_audit.csv','Wyscout defensive-height/possession r=0.900; sparse attack components less stable','Temporal drift and noise are not separated; no expert construct validation'],
        ['RQ2','Unit-aligned conditional Ward/k-means; 100 refitted fixture resamples; Gaussian diagnostic','*_clubunit_cluster_diagnostics.csv;*_cluster_bootstrap.csv;fitted/','Adjusted Ward median ARI about .20/.22; stable conditional groups not detectable among twenty clubs per league','Residual orthogonality is algebraic; possession can be a real part of tactics'],
        ['RQ3','Existing core pairs plus screened Guardiola Barcelona-City contrast','guardiola_barcelona_city.csv;../core_case_comparison.csv','Five screened observables compared over four covered Barcelona seasons','Provider/era/league/squad confounded; World Cup screen is not transportability proof'],
        ['RQ4','20-class match-level logistic/forest diagnostics, identical cases, inner forward selection','*_classification.csv;paired_classification_with_holm.csv;*_permutation_importance.csv','StatsBomb raw forest .224 vs .110 baseline; paired delta .114 [.057,.175], Holm p .0096','Retrospective exploratory revision; club recognition is not coach/policy validity; Wyscout evidence weaker'],
        ['RQ5','Archived anonymous movement mechanism, appendix only','../simulation_comparison.csv;../../docs/software_stage2.md','No new controller fit; original grid-boundary optimum and uncertain ADE vs constant velocity retained','Named-coach transfer and revised-grid/new-trajectory validation deferred'],
    ]
    pd.DataFrame(rq_rows,columns=['rq','method','outputs','result','limitations']).to_csv(OUT/'rq_evidence.csv',index=False)
    render(ROOT)
    text=['# Research content revision: from dominance to conditional tactical description','',
          'Status: research content accepted by the author for merge through [PR18](https://github.com/Lucktaken/tacticmap/pull/18). The original proposal and archived v1 report/video remain unchanged. This manuscript supersedes their interpretation; it is not a regenerated final report.','',
          '## Main conclusion','',
          'Tactical style can be quantified as continuous profiles, but these data do not support describing it as a small set of discrete schools. Passing-structure observables (long-pass share, passes per possession, pass completion, wide-pass share) are temporally stable and carry repeatable club-level signal beyond a possession/forward-pass baseline. The most visible raw structure, however, is match dominance: stronger teams have more of the ball, defend higher and recover faster. Tendencies must therefore be separated from team strength before they are read as tactical preferences.','',
          'The two concepts behind the attributed four-quadrant framework, transition attack and forward ball recovery, are weakly measured by event data. The focal coaches\' quadrant placements change with reasonable choices of sample and axis definition, so the framework is neither confirmed nor refuted; the finding is about measurement validity. The one placement that holds in every version and remains clear after possession adjustment is Klopp\'s higher defensive activity. After dominance adjustment, stable groups are not detectable among twenty clubs per league. That is a limit of sample size as well as of structure, not proof that tactical schools cannot exist.','',
          'For game-style tactical parameters, this supports continuous settings on the stable dimensions, such as passing directness, build-up length and width, expressed relative to a league and adjusted for strength. Defensive-line height and compactness are not observed in event data. Estimating parameters that reproduce behavior inside a simulator would require coach-linked tracking data and a separate inverse-estimation study.','',
          '## Problem, objective and research questions','',
          'The objective remains an interpretable model of football tactical behavior that can eventually inform executable football-game mechanisms. This stage asks which event-derived tendencies are repeatable and distinguishable after accounting for observed match dominance. The research object is a contextual team/coaching-spell profile; a coach name, club prediction or cluster label is not a policy coefficient.','',
          table(['RQ','Revised empirical question','Analysis'],[
              ['RQ1','Which observables are stable enough to interpret, and how strongly do they track dominance?','All-feature temporal stability, opportunity counts and possession associations'],
              ['RQ2','Does coherent style structure remain after dominance adjustment at the correct unit?','Raw and conditional club-profile Ward/k-means, resampling, medoids and a unimodal-null diagnostic'],
              ['RQ3','What persists or changes across spells under available mapping parity?','Existing same-provider cases plus Guardiola Barcelona-City on five screened observables'],
              ['RQ4','Do richer observables add match-level club-identification signal beyond the two-feature baseline?','Twenty-class logistic/random-forest models, forward inner selection, paired fixture uncertainty and permutation checks'],
              ['RQ5, conditional appendix','Can a supported mechanism execute a short defensive transition?','Retain the anonymous v1 prototype as bounded appendix evidence; reserve further controller calibration for stage two']]),'',
          'The data-mining contribution is the evaluated connection between measurement, nuisance adjustment, unsupervised structure and supervised repeatability. It is an empirical modeling study, not a new Ward, logistic or forest algorithm. Continuous profiles remain usable even if discrete clusters are weak.','',
          '## Evidence status and evaluation boundary','',
          'The author reviewed v1 holdout results before this revision. All revised performance estimates are therefore retrospective exploratory evidence. Each new transformation and classifier is fitted using training rows only, and hyperparameters use forward inner folds, but this does not erase the fact that the representation was reconsidered after review. A new season or separately reserved dataset is needed for confirmatory validation. The v1 locks, feature table, fitted model, PDF and MP4 were checksum-checked and preserved.','',
          'Two complete reference leagues contain 380 fixtures and twenty clubs each: Wyscout England 2017/18 and StatsBomb Premier League 2015/16. The unchanged 70/30 split gives 266 training and 114 test fixtures, or 532 and 228 team-match rows, per provider. Both sides of a fixture share every split and resampling draw. Historical selected-team seasons remain separate. Fourteen unknown-coach appearances stay outside named-spell estimates, while club-season background summaries include all club appearances.','',
          '## RQ1: measurement opportunity, stability and dominance','',
          'Temporal correlations compare twenty pooled club profiles across the original training/later period and across chronological season halves. They combine measurement variation with genuine tactical or contextual change; they are not pure test-retest reliability coefficients. Every original indicator is shown, including less stable ones. Intervals resample club profiles as a descriptive sensitivity and do not constitute a sample of independent coaches.','']
    reliability=[]
    for f in FEATURES+['original_attack_index']:
        cells=[]
        for provider in ['wyscout','statsbomb']:
            rows=frames[provider]['feature_reliability']
            for split in ['original_train_vs_holdout','chronological_early_half_vs_late_half']:
                cells.append(number(rows[rows.feature.eq(f)&rows.split_comparison.eq(split)].pearson.iloc[0]))
        reliability.append([f.replace('_',' ')]+cells)
    text += [table(['Indicator','Wy train/later','Wy halves','SB train/later','SB halves'],reliability),'',
             '![Temporal stability](figures/feature_reliability.png)','']
    wy=frames['wyscout']; audit=wy['dominance_audit'].set_index(['unit','feature'])
    counts=wy['opportunity_counts'];train_counts=counts[counts.split.eq('train')].set_index('denominator')
    text += [f"The review's Wyscout associations are reproduced: pooled training-club defensive height correlates r={audit.loc[('pooled_training_club','defensive_activity_height'),'possession_pearson']:.3f} with possession, and the original attack index correlates r={audit.loc[('pooled_training_club','original_attack_index'),'possession_pearson']:.3f}. The median training team-match has {train_counts.loc['shots','median']:.0f} shots but {train_counts.loc['eligible_recoveries','median']:.0f} eligible recoveries. The sparse transition-shot component has lower temporal stability than passing measures. This limits interpretation of the original combined attack axis.",'',
             'The revised attack sensitivity uses quick progression among eligible recoveries alone. It removes the sparse shot-share component rather than replacing it with a renamed copy of the same rate. Recovery windows of ten and fifteen seconds remain visible; the denser measure still does not directly observe a preference for transition attacks.','',
             '## RQ2: conditional discovery at the profile unit','',
             'For each training league, aggregate match observables into twenty club mean-feature vectors. Retain the sixteen-feature raw representation; adjusted representations exclude possession itself and regress the remaining fifteen features on possession, with a further context sensitivity adding pre-match opponent points per game and venue. Fit the nuisance regression on the same twenty training club means that are clustered. Standardize those profiles, then compare Ward/Euclidean and seeded k-means for K=2 through 6 with minimum group size two. Select by training silhouette, preferring fewer groups within 0.01. No expected coach quadrant or outer-test accuracy selects K.','',
             'The first-pass match-level adjustment is also preserved. It removes a linear match-level association by construction, but aggregation can retain a between-club association; its PC1-possession correlations demonstrate that unit mismatch. The subsequent unit-aligned analysis is explicitly recorded as a targeted retrospective sensitivity, not hidden replacement of an inconvenient result. Classifier adjustment remains at match level because that predictive task uses match rows.','',
             'One hundred joint-fixture bootstraps refit aggregation, nuisance effects, scaling, K selection and medoids. An additional selected-K comparison against a Ledoit-Wolf Gaussian club-profile null diagnoses whether the observed geometry is unusual under a regularized unimodal elliptical reference. These approximate null values depend on the Gaussian/covariance assumptions and are not proof of the existence or absence of tactical schools.','']
    clusterrows=[]
    for provider,data in frames.items():
        for r in data['clubunit_cluster_diagnostics'].itertuples():
            clusterrows.append([provider,r.representation,r.algorithm,int(r.selected_k),number(r.silhouette),number(r.bootstrap_median_ari),number(r.possession_eta_squared),number(r.gaussian_null_p)])
    text += [table(['Provider','Representation','Algorithm','K','Silhouette','Median ARI','Possession eta2','Gaussian diagnostic'],clusterrows),'',
             '![Conditional structure](figures/conditional_structure.png)','',
             'The raw Wyscout profile geometry is dominated by possession (absolute PC1 correlation about 0.97). After unit-aligned possession adjustment, both providers have much lower bootstrap stability; the adjusted Ward median ARIs are about 0.20 and 0.22. Their Gaussian-reference diagnostics do not show clear exceptional separation. K=2 can still be selected without representing a robust pair of tactical schools. With only twenty clubs per league, these diagnostics have limited power: they show that stable conditional groups are not detectable here, not that tactical schools cannot exist. We therefore treat groups as exploratory summaries and prioritize the continuous conditional profiles. Removing possession may also remove a genuine part of tactical identity; residuals are not a uniquely correct or causal coach style.','',
             '## RQ4: a larger, paired match-level diagnostic','',
             'The target is club identity among twenty classes within a provider-season. This tests whether the measured behavior repeats across matches; roster, strength and venue can also distinguish clubs. No coach-identification or tactical-school accuracy is claimed. A two-feature possession/forward-pass baseline is compared with raw sixteen-feature, possession-adjusted fifteen-feature and context-adjusted fifteen-feature inputs for both multinomial logistic regression and random forests.','',
             'Three expanding training-only folds use the first 40/60/80 percent of training fixtures to predict the next 20 percent. Logistic C is chosen from {0.1,1,10}; random forests use 300 trees with declared depth/leaf choices. Nuisance regression, imputation and scaling are refitted inside each fold. Final evaluation uses the same 228 later team-match rows for every learner and representation. Two thousand paired fixture bootstraps and 10,000 fixture-level sign flips preserve opposing-team dependence. Accuracy is primary; balanced accuracy, macro-F1 and log-loss are also exported.','']
    classifierrows=[]
    for provider,data in frames.items():
        for r in data['classification'].itertuples():
            classifierrows.append([provider,r.algorithm,r.representation,f'{r.accuracy:.3f} [{r.accuracy_low:.3f}, {r.accuracy_high:.3f}]',number(r.balanced_accuracy),number(r.macro_f1)])
    importance_rows=[]
    for provider,data in frames.items():
        values=data['permutation_importance']
        for algorithm in ['multinomial_logistic','random_forest']:
            raw=values[values.algorithm.eq(algorithm)&values.representation.eq('raw_16')]
            individual=raw[~raw.feature_or_family.str.startswith('family:')].nlargest(3,'accuracy_drop_mean')
            family=raw[raw.feature_or_family.str.startswith('family:')].nlargest(1,'accuracy_drop_mean')
            importance_rows.append([provider,algorithm,', '.join(f'{r.feature_or_family}: {r.accuracy_drop_mean:.3f}' for r in individual.itertuples()),
                                    ', '.join(f'{r.feature_or_family}: {r.accuracy_drop_mean:.3f}' for r in family.itertuples())])
    text += [table(['Provider','Learner','Representation','Accuracy [95%]','Balanced','Macro-F1'],classifierrows),'',
             '![Match identification](figures/match_identification.png)','',
             table(['Provider','Learner','Contrast vs 2 features','Accuracy delta [95%]','Sign-flip p','Holm p, 12 contrasts'],[
                 [r.provider,r.algorithm,r.comparison.replace('_minus_two_feature_baseline',''),f'{r.accuracy_difference:.3f} [{r.low:.3f}, {r.high:.3f}]',number(r.fixture_sign_flip_p,4),number(r.holm_p_across_12,4)] for r in paired.itertuples()]),'',
             'The larger diagnostic finds incremental signal in several StatsBomb comparisons, while Wyscout gains are weaker and learner-dependent. In Wyscout, raw random-forest accuracy increases from 0.123 to 0.202, but that contrast does not survive the supplementary twelve-contrast Holm correction. In StatsBomb, raw random-forest accuracy increases from 0.110 to 0.224; the paired interval and Holm-adjusted diagnostic remain favorable. Possession adjustment does not uniformly improve identification. This is evidence of repeated observable differences, not proof that the extra signal is tactical intent. The old four/eight-profile top-1 results remain archived as low-resolution diagnostics rather than the main generalization argument.','',
             'Permutation importance is calculated by moving individual features or complete concept families in paired fixture blocks. It is descriptive fixed-model performance loss, not causal importance. Correlated variables can share or conceal individual importance; family permutations provide a complementary view. Complete values, including negative drops, are retained in the permutation tables. The following ranks the three largest individual drops and largest family drop in each raw-feature learner; it does not select a new model or redefine features.','',
             table(['Provider','Learner','Largest individual accuracy drops','Largest joint-family drop'],importance_rows),'',
             '## Descriptive quadrants and sample size','',
             'First separate point patterns from interval support in the original held-out four cases:','',
             table(['Coach','n','Attack point','Defense point','Modal bootstrap quadrant','Modal frequency','Interval result'],[
                 [r.coach,int(r.matches),r.attack_point_pattern,r.defense_point_pattern,r.modal_quadrant,number(r.modal_frequency),r.interval_result] for r in points.itertuples()]),'',
             'Thus the v1 point pattern contains two full sign agreements and one attack-only agreement; Mourinho has an opposed attack sign and a defensive point exactly on the boundary. Calling the last point simply deep or treating all four interval-uncertain cases as equally informative would lose detail. Frequencies describe bootstrap draws, not posterior probabilities of a framework.','',
             'Then estimate complete-season descriptions using all available verified-coach matches and show all twenty club seasons. An original-definition map keeps the same two-component attack formula and v1 cutoffs, so sample-size changes can be inspected without changing the measure. A separate map centers that same formula at medians of pooled training club profiles. A third comparison changes to recovery-only raw and possession-conditioned axes; it must not be conflated with a pure power improvement.','',
             '![Same-definition holdout and full season](figures/legacy_holdout_full_season.png)','']
    full=wy['legacy_full_season_axes'];full=full[full.kind.eq('verified_coach_spell')&full.cutoffs.eq('original_v1_cutoffs')]
    # One table across sample and axis definitions; patterns use the same sign rule everywhere.
    def pattern(value,sign):
        return 'agree' if value*sign>0 else 'boundary' if value==0 else 'opposed'
    revised=wy['full_season_axes'];revised=revised[revised.kind.eq('verified_coach_spell')]
    robustness_rows=[];stable=[]
    for coach,(a,d) in signs.items():
        holdout=points.set_index('coach').loc[coach]
        versions=[tuple(p.replace('agreement','agree') for p in (holdout.attack_point_pattern,holdout.defense_point_pattern))]
        legacy=full.set_index('coach').loc[coach]
        versions.append((pattern(legacy.attack,a),pattern(legacy.defense,d)))
        for representation in ['raw_recovery_axis','possession_adjusted_axis']:
            r=revised[revised.coach.eq(coach)&revised.representation.eq(representation)].iloc[0]
            versions.append((pattern(r.attack,a),pattern(r.defense,d)))
        expected_label=('transition' if a>0 else 'organized')+' / '+('high' if d>0 else 'deep')
        robustness_rows.append([coach,expected_label]+[v[0]+' / '+v[1] for v in versions])
        for axis,name in [(0,'attack'),(1,'defense')]:
            if all(v[axis]=='agree' for v in versions):
                stable.append(f'{coach} ({name})')
    both=[r[0] for r in robustness_rows if all(cell=='agree / agree' for cell in r[2:])]
    robustness_sentence=('Expected signs that hold in all four versions: '+(', '.join(stable) if stable else 'none')+'. '
        +('Coaches matching both expected signs in every version: '+', '.join(both)+'. ' if both else 'No coach matches both expected signs in every version. ')
        +'Placements on the remaining axes change with the sample or the axis definition.')
    adjusted_defense=[]
    for item in stable:
        coach=item.split(' (')[0]
        if not item.endswith('(defense)'):
            continue
        r=revised[revised.coach.eq(coach)&revised.representation.eq('possession_adjusted_axis')].iloc[0]
        side='stays above zero' if r.defense_low>0 else 'crosses zero'
        adjusted_defense.append(f'{coach} {r.defense:.2f} [{r.defense_low:.2f}, {r.defense_high:.2f}], which {side}')
    if adjusted_defense:
        robustness_sentence+=(' Defensive height is the dimension most associated with possession, so the possession-adjusted column is the relevant check: '
            +'; '.join(adjusted_defense)+' (standardized units, full-season fixture bootstrap). Only an interval that stays above zero after adjustment indicates higher defensive activity beyond what possession alone predicts.')
    text += [table(['Coach','All verified matches','Original attack [95%]','Original defense [95%]','Modal quadrant','Frequency'],[
        [r.coach,int(r.matches),f'{r.attack:.3f} [{r.attack_low:.3f}, {r.attack_high:.3f}]',f'{r.defense:.1f} [{r.defense_low:.1f}, {r.defense_high:.1f}]',r.modal_quadrant,number(r.modal_frequency)] for r in full.itertuples()]),'',
        'The full-season original-axis attack intervals still cross zero for all four cases. City moves from a negative held-out attack point to a positive full-season point, illustrating temporal/sample sensitivity rather than establishing an organized/transition label. Interval narrowing is measured rather than assumed to equal a fixed 1.8 factor. Exact-axis draws form an explicit fifth boundary state in axis_boundary_audit.csv; quadrant frequencies need not sum to one unless that state is included. Full-season estimates are descriptive and cannot be reused as predictive holdout evidence.','',
        '![Recovery-only and conditional axes](figures/revised_axes.png)','',
        'The recovery-only raw map places the high-possession focal teams mostly on the quick-progression side. Possession conditioning changes several positions and leaves substantial uncertainty. This is a construct sensitivity that exposes how operational choices affect the map. Neither a changed location nor a significant raw interval alone validates or falsifies the attributed commentary framework.','',
        'The point patterns side by side, each cell giving the attack/defense sign relative to the coach\'s expected quadrant:','',
        table(['Coach','Expected','v1 holdout','v1 axes, full season','Recovery-only, full season','Possession-adjusted, full season'],robustness_rows),'',
        robustness_sentence,'',
        '## RQ3: restore Guardiola Barcelona versus Manchester City','',
        'The primary contrast is Barcelona 2010/11 versus City 2017/18; all other covered Barcelona seasons are displayed as prespecified sensitivities. Use all available appearances with recorded Guardiola identity. Only the five indicators that passed the original paired World Cup screen are compared in their own units. Passing that screen is not a guarantee of transportability to older leagues. No cross-provider sixteen-feature distance, cluster ID or common quadrant score is computed.','']
    historical=pd.read_csv(OUT/'guardiola_barcelona_city.csv')
    primary=historical[historical.comparison_role.eq('primary')]
    positive=primary[primary.low.gt(0)].feature.tolist()
    ambiguous=primary[primary.low.le(0)&primary.high.ge(0)].feature.tolist()
    text += [table(['2010/11 indicator','Barcelona','City','City - Barcelona [95%]'],[
        [r.feature,number(r.barcelona_value),number(r.city_value),f'{r.city_minus_barcelona:.3f} [{r.low:.3f}, {r.high:.3f}]'] for r in historical[historical.comparison_role.eq('primary')].itertuples()]),'',
        '![Screened Guardiola comparison](figures/guardiola_screened_comparison.png)','',
        'In the declared 2010/11 comparison, the marginal intervals stay positive for '+', '.join(positive)+'. They cross zero for '+', '.join(ambiguous)+'. This describes higher observed wide-pass usage and shot density in City under these definitions, while the other measurements remain inconclusive; an interval crossing zero is not evidence of equality. No multiplicity-adjusted historical claim or causal coach effect is inferred.','',
        'The observable differences honor the proposal\'s headline cross-club comparison while preserving provider, era, squad and competition confounding. They cannot isolate what Guardiola personally carried over. Earlier Wenger cross-spell and Guardiola-Alonso professional-tie tables remain available as qualified same-provider descriptions.','',
        '## Interpretation, follow-up and software handoff','',
        'Possession-related dominance explains much of the raw structure, while several event observables, mainly passing structure, contain temporally repeatable and match-discriminative information. Style is therefore best represented as continuous, strength-adjusted profiles. The available data do not establish four universal schools, stable discrete conditional clusters, causal coach inheritance, or an event-rate-to-game-policy mapping. Reliability, statistical discrimination and tactical construct validity are separate questions.','',
        'The 56-control dictionary is an evidence/requirements interface rather than the main data-mining contribution. The anonymous movement experiment belongs in an appendix: only two controls execute, the urgency optimum lies on the original grid boundary, and the paired ADE advantage over constant velocity is uncertain. Any expanded calibration grid needs training-only selection and new trajectory validation; it is not silently rerun under the old lock.','',
        'Stage two will package approved continuous profiles, raw/adjusted comparisons, uncertainty and model diagnostics into inspectable software with a small offline data bundle. The current pass supplies software_profile_summaries.csv and fitted research exports as handoff objects, but does not claim that a new explorer/profile CLI already exists. The [software-stage contract](../../docs/software_stage2.md) reserves interfaces, filtering, missing/support states, provider checks and future behavioral adapters without committing to an unvalidated game engine.','',
        'A new season, coach-linked tracking and independent expert coding are the next scientific validation needs. Sequence-based descriptions are a possible future extension where they answer a specific unresolved question; adding an algorithm merely to increase the count is not a contribution.','',
        '## Source and method attribution','',
        'The attributed Angry Paul framework remains provisional indexed text with unauthenticated original speech; the source catalog and material codes preserve those limits. The feature and source audit remains grounded in the existing reviewed literature, including SoccerMix, the same-Wyscout chain/LDA study, and [Davis et al. on sports-analytics methodology and evaluation](https://link.springer.com/article/10.1007/s10994-024-06585-0). Context adjustment here is our engineering operationalization, not their prescribed regression.','',
        'Technical guidance consulted: [scikit-learn cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html) and [permutation importance with correlated features](https://scikit-learn.org/stable/auto_examples/inspection/plot_permutation_importance_multicollinear.html). The installed versions are preserved in the original tested-environment file; the linked conceptual guidance does not change the pinned software version. OpenAI Codex assisted with this research revision, code, diagnostics and writing; no human expert review is invented.','']
    (OUT/'research_findings.md').write_text('\n'.join(text),encoding='utf-8')
    card={'research_version':config['version'],'inference_scope':config['inference_scope'],'primary_clustering_unit':'Twenty training club mean profiles, with unit-aligned adjustment',
          'predictive_unit':'Team-match, twenty club classes, 114 heldout fixtures/228 rows per provider',
          'primary_software_representation':'Continuous raw and conditional profiles; clusters are exploratory',
          'software_stage':'Handoff only; explorer and lightweight CLI pending',
          'datasets':config['references'],'archived_v1_unchanged':True,
          'tables':{p.name:sha256(p) for p in OUT.glob('*.csv')},
          'model_exports':[str(p.relative_to(ROOT)).replace('\\','/') for p in fitted.glob('*.json')],
          'forest_export_status':'Portable JSON stores metadata only; executable forests are local version-pinned research artifacts pending stage-two packaging.'}
    write_json(OUT/'research_model_card.json',card)
    write_json(OUT/'content_receipt.json',{'built_at_utc':utc_now(),'protocol_sha256':sha256(ROOT/'configs/research_revision_v2.json'),
        'unit_sensitivity_protocol_sha256':sha256(ROOT/'configs/research_unit_sensitivity.json'),
        'archived_v1_verified':json.loads((OUT/'run_receipt.json').read_text(encoding='utf-8'))['protected_v1_unchanged'],
        'outputs':{p.relative_to(OUT).as_posix():sha256(p) for p in OUT.rglob('*') if p.is_file() and p.name!='content_receipt.json'}})
    print('Generated revised research content, figures and software handoff tables.')


if __name__=='__main__':main()
