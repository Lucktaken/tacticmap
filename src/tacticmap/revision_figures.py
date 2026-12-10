"""Research-content figures; archived report and video are not regenerated."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .plots import LABELS, COLORS


def render(root: Path):
    out=root/'reports/revision_v2';folder=out/'figures';folder.mkdir(exist_ok=True)
    plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold'})
    def save(fig,name,brand=True):
        if brand:
            ax=fig.add_axes([.89,.005,.095,.035]);ax.imshow(plt.imread(root/'assets/statsbomb-logo.png'));ax.axis('off')
        fig.savefig(folder/(name+'.png'),dpi=180,bbox_inches='tight',facecolor='white');plt.close(fig)
    # Every original feature plus the original combined axis, not a selected subset.
    features=list(LABELS)+['original_attack_index']
    fig,axes=plt.subplots(1,2,figsize=(12,8),sharey=True)
    for ax,provider in zip(axes,['wyscout','statsbomb']):
        d=pd.read_csv(out/f'{provider}_feature_reliability.csv')
        for offset,split,label,color in [(-.12,'original_train_vs_holdout','Train vs later holdout',COLORS[0]),(.12,'chronological_early_half_vs_late_half','First vs second season half',COLORS[1])]:
            rows=d[d.split_comparison.eq(split)].set_index('feature').loc[features]
            y=np.arange(len(features))+offset
            ax.plot(rows.pearson,y,'o',label=label,color=color,ms=4)
            if offset<0:
                ax.hlines(y,rows.pearson_low,rows.pearson_high,color=color,alpha=.3,lw=1)
        ax.axvline(0,color='gray',lw=.7);ax.set(xlim=(-1,1),title=provider.title(),xlabel='Pearson temporal correlation across 20 club profiles')
        ax.grid(axis='x',alpha=.15);ax.legend(loc='lower left',fontsize=8)
    axes[0].set_yticks(range(len(features)),[LABELS.get(f,'Original two-component attack axis') for f in features]);axes[0].invert_yaxis()
    fig.suptitle('Temporal stability varies sharply across the observables',fontweight='bold')
    fig.text(.15,.025,'Blue whiskers: club-profile bootstrap intervals. Temporal drift and measurement noise are not separated.\nAll sixteen indicators are shown; these are not independent expert-validity scores.',fontsize=8)
    fig.tight_layout(rect=(0,.07,1,.95));save(fig,'feature_reliability')
    # Unit-aligned conditional discovery, with the original raw mean-profile comparison.
    fig,axes=plt.subplots(1,2,figsize=(11,5))
    labels=['Raw 16','Possession\nadjusted 15','Context\nadjusted 15']
    for ax,provider in zip(axes,['wyscout','statsbomb']):
        d=pd.read_csv(out/f'{provider}_clubunit_cluster_diagnostics.csv')
        d=d[d.algorithm.eq('ward_euclidean')].set_index('representation').loc[['raw_16','possession_adjusted_15','context_adjusted_15']]
        x=np.arange(3)
        ax.bar(x-.18,d.silhouette,width=.36,label='Training silhouette',color=COLORS[0])
        ax.bar(x+.18,d.bootstrap_median_ari,width=.36,label='Median refitted bootstrap ARI',color=COLORS[1])
        for j,r in enumerate(d.itertuples()):
            ax.text(j-.18,r.silhouette+.025,f'K={r.selected_k}',ha='center',fontsize=8)
        ax.set(xticks=x,xticklabels=labels,ylim=(-.08,1.15),title=provider.title(),ylabel='Diagnostic value')
        ax.grid(axis='y',alpha=.15);ax.legend(fontsize=7,loc='upper right')
    fig.suptitle('Coherent dominance separates more strongly than conditional club profiles',fontweight='bold')
    fig.text(.1,.01,'Twenty training club profiles per provider. Nuisance regression uses the same club-profile unit.\n100 joint-fixture pipeline resamples; low adjusted stability does not establish discrete tactical schools.',fontsize=8)
    fig.tight_layout(rect=(0,.1,1,.94));save(fig,'conditional_structure')
    # Four feature representations for each supervised learner, same 228 held-out cases.
    fig,axes=plt.subplots(1,2,figsize=(11,5),sharey=True)
    modes=['two_feature_baseline','raw_16','possession_adjusted_15','context_adjusted_15']
    for ax,provider in zip(axes,['wyscout','statsbomb']):
        d=pd.read_csv(out/f'{provider}_classification.csv')
        for i,(algorithm,label,color) in enumerate([('multinomial_logistic','Logistic',COLORS[0]),('random_forest','Random forest',COLORS[1])]):
            r=d[d.algorithm.eq(algorithm)].set_index('representation').loc[modes]
            x=np.arange(4)+(i-.5)*.34
            ax.bar(x,r.accuracy,width=.32,yerr=np.vstack([r.accuracy-r.accuracy_low,r.accuracy_high-r.accuracy]),color=color,label=label,capsize=2)
        ax.axhline(.05,color='gray',lw=.8,ls='--',label='Equal-class chance (0.05)')
        ax.set(xticks=np.arange(4),xticklabels=['2-feature\nbaseline','Raw 16','Possession\nadjusted','Context\nadjusted'],title=provider.title(),ylim=(0,.4))
        ax.grid(axis='y',alpha=.15);ax.legend(fontsize=7)
    axes[0].set_ylabel('Held-out club-identification accuracy')
    fig.suptitle('Twenty-class match-level diagnostic: 228 team-matches / 114 fixtures each',fontweight='bold')
    fig.text(.1,.01,'Separate conditional fixture-bootstrap intervals. Paired model-difference intervals are reported separately.\nRetrospective exploratory revision; club recognition is not coach or tactical-school validation.',fontsize=8)
    fig.tight_layout(rect=(0,.1,1,.94));save(fig,'match_identification')
    # Holdout vs full season using exactly the same v1 axes and cutoffs.
    full=pd.read_csv(out/'wyscout_legacy_full_season_axes.csv')
    full=full[full.cutoffs.eq('original_v1_cutoffs')]
    old=pd.read_csv(root/'reports/profile_summary.csv')
    old=old[old.provider.eq('wyscout') & old.split.eq('holdout') & old.role.eq('focal_quadrant')].merge(pd.read_csv(root/'reports/axis_intervals.csv'),on='id')
    fig,axes=plt.subplots(1,2,figsize=(12,5.8),sharex=True,sharey=True)
    coaches=['Pep Guardiola','Jurgen Klopp','Jose Mourinho','Arsene Wenger']
    bg=full[full.kind.eq('club_season')]
    axes[1].scatter(bg.attack,bg.defense,s=20,c='#aeb8c2',alpha=.7,label='All 20 club seasons')
    for ax,label,data in [(axes[0],'Original held-out subset',old),(axes[1],'All available verified-coach matches',full[full.kind.eq('verified_coach_spell')])]:
        for i,coach in enumerate(coaches):
            r=data[data.coach.eq(coach)].iloc[0]
            x=r['transition_index'] if 'transition_index' in r.index else r['attack']
            y=r['defensive_index'] if 'defensive_index' in r.index else r['defense']
            ax.errorbar(x,y,xerr=[[max(x-r.attack_low,0)],[max(r.attack_high-x,0)]],yerr=[[max(y-r.defense_low,0)],[max(r.defense_high-y,0)]],fmt='o',color=COLORS[i],capsize=2,label=f'{coach.split()[-1]} (n={int(r.matches)})')
        ax.axhline(0,color='gray',lw=.7);ax.axvline(0,color='gray',lw=.7)
        ax.set(title=label,xlabel='Original transition axis (fixed v1 cutoff)');ax.legend(fontsize=7,loc='upper left')
    axes[0].set_ylabel('Defensive activity height minus fixed v1 cutoff')
    fig.suptitle('A larger descriptive sample changes precision and point estimates',fontweight='bold')
    fig.text(.1,.01,'Identical two-component v1 definition and cutoffs in both panels; the right panel is descriptive, not validation.\nIntervals are separate marginal fixture-bootstrap intervals. Full league dots include unknown-coach appearances.',fontsize=8)
    fig.tight_layout(rect=(0,.1,1,.94));save(fig,'legacy_holdout_full_season',False)
    # New recovery-only axis raw and conditional, with all 20 league club seasons.
    d=pd.read_csv(out/'wyscout_full_season_axes.csv')
    fig,axes=plt.subplots(1,2,figsize=(12,5.5))
    for ax,mode,title in zip(axes,['raw_recovery_axis','possession_adjusted_axis'],['Recovery-only raw axes','Possession-conditioned axes']):
        rows=d[d.representation.eq(mode)]
        b=rows[rows.kind.eq('club_season')];ax.scatter(b.attack,b.defense,c='#aeb8c2',s=20,alpha=.65)
        for i,coach in enumerate(coaches):
            r=rows[rows.coach.eq(coach)].iloc[0]
            ax.errorbar(r.attack,r.defense,xerr=[[max(r.attack-r.attack_low,0)],[max(r.attack_high-r.attack,0)]],yerr=[[max(r.defense-r.defense_low,0)],[max(r.defense_high-r.defense,0)]],fmt='o',color=COLORS[i],capsize=2,label=coach.split()[-1])
        ax.axhline(0,color='gray',lw=.7);ax.axvline(0,color='gray',lw=.7)
        ax.set(title=title,xlabel='Recovery progression (training-club SD)',ylabel='Defensive action height (training-club SD)');ax.legend(fontsize=7)
    fig.suptitle('The axis redesign is a separate construct sensitivity',fontweight='bold')
    fig.text(.1,.01,'Full-season descriptive estimates, centered/scaled on 20 training club profiles. Gray dots: all 20 clubs.\nConditional profiles are not causal tactical preferences. These axes are not the original two-component axis.',fontsize=8)
    fig.tight_layout(rect=(0,.1,1,.94));save(fig,'revised_axes',False)
    # Cross-provider comparison in each indicator's own raw units; no composite index.
    d=pd.read_csv(out/'guardiola_barcelona_city.csv')
    fields=d.feature.unique();fig,axes=plt.subplots(3,2,figsize=(11,9));axes=axes.ravel()
    for ax,field in zip(axes,fields):
        r=d[d.feature.eq(field)]
        y=np.arange(len(r));x=r.city_minus_barcelona.to_numpy()
        ax.errorbar(x,y,xerr=np.vstack([np.maximum(x-r.low,0),np.maximum(r.high-x,0)]),fmt='o',capsize=3,color=COLORS[0])
        ax.set_yticks(y,[x.rsplit('_',1)[-1]+'/'+str(int(x.rsplit('_',1)[-1])+1)[-2:] for x in r.barcelona_profile]);ax.axvline(0,color='gray',lw=.7)
        ax.set(title=LABELS[field],xlabel='City 2017/18 minus Barcelona (raw feature units)');ax.grid(axis='x',alpha=.15)
    axes[-1].axis('off')
    fig.suptitle('Guardiola Barcelona-City: only five provider-screened observables',fontweight='bold')
    fig.text(.1,.01,'Intervals use all available verified-coach appearances. 2010/11 is the declared core comparison; other seasons are sensitivities.\nWorld Cup parity screening does not establish historical transportability; provider, era and league remain confounded.',fontsize=8)
    fig.tight_layout(rect=(0,.07,1,.95));save(fig,'guardiola_screened_comparison')
