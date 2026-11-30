"""Project 2: which hospital characteristics predict worse-than-expected readmissions?
Target: hospital discharge-weighted ERR > 1. Excludes star rating and READM counts (they embed readmission results = leakage)."""
import pandas as pd, numpy as np, json, re
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score
from sklearn.inspection import permutation_importance

hs=pd.read_csv('out/hospital_summary.csv',dtype={'facility_id':str})
raw=pd.read_csv('data/hospital_info.csv',dtype=str)
raw.columns=[re.sub(r'[^a-z0-9]+','_',c.lower()).strip('_') for c in raw.columns]
rm=pd.read_csv('out/readmit_clean.csv',dtype={'facility_id':str})
mix=rm.pivot_table(index='facility_id',columns='measure_name',values='discharges',aggfunc='sum').fillna(0)
mix=mix.div(mix.sum(axis=1),axis=0).add_prefix('mix_').reset_index()
num=lambda s:pd.to_numeric(s,errors='coerce')
f=raw[['facility_id','emergency_services','meets_criteria_for_birthing_friendly_designation',
 'count_of_mort_measures_better','count_of_mort_measures_worse','count_of_safety_measures_better','count_of_safety_measures_worse']].copy()
for c in f.columns[3:]: f[c]=num(f[c])
f['emergency']=(f.emergency_services=='Yes').astype(int)
f['birthing_friendly']=(f.meets_criteria_for_birthing_friendly_designation=='Y').astype(int)
f=f.drop(columns=['emergency_services','meets_criteria_for_birthing_friendly_designation'])
d=hs.merge(f,on='facility_id',how='left').merge(mix,on='facility_id',how='left')
d=d[d.weighted_err.notna()&d.total_discharges.notna()].copy()
d['y']=(d.weighted_err>1).astype(int)
d['log_discharges']=np.log1p(d.total_discharges)
for c in ['count_of_mort_measures_better','count_of_mort_measures_worse','count_of_safety_measures_better','count_of_safety_measures_worse']:
    d[c]=d[c].fillna(0)
d['own']=d.hospital_ownership.str.replace('Voluntary non-profit','NP').str.replace('Government','Gov')
cat=pd.get_dummies(d[['own','hospital_type']],drop_first=True).astype(int)
st=pd.get_dummies(d.state,prefix='st').astype(int)
st=st.loc[:,st.sum()>=20]; st['st_MA']=(d.state=='MA').astype(int) if 'st_MA' not in st else st['st_MA']
numf=['log_discharges','measures_reported','emergency','birthing_friendly','count_of_mort_measures_better','count_of_mort_measures_worse','count_of_safety_measures_better','count_of_safety_measures_worse']+[c for c in d if c.startswith('mix_')]
X=pd.concat([d[numf].fillna(0),cat,st],axis=1); y=d.y
print('n',len(d),'positive rate',round(y.mean(),3),'features',X.shape[1])
Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.25,random_state=42,stratify=y)
cv=StratifiedKFold(5,shuffle=True,random_state=42)
lr=make_pipeline(StandardScaler(),LogisticRegression(max_iter=2000,C=.3))
rf=RandomForestClassifier(400,min_samples_leaf=8,random_state=42,n_jobs=-1)
res={}
for n,m in [('Logistic regression',lr),('Random forest',rf)]:
    cvs=cross_val_score(m,Xtr,ytr,cv=cv,scoring='roc_auc'); m.fit(Xtr,ytr)
    res[n]=dict(cv=round(cvs.mean(),3),test=round(roc_auc_score(yte,m.predict_proba(Xte)[:,1]),3))
res['Baseline (coin flip)']=dict(cv=.5,test=.5)
print(res)
pi=permutation_importance(rf,Xte,yte,scoring='roc_auc',n_repeats=15,random_state=42,n_jobs=-1)
imp=pd.Series(pi.importances_mean,index=X.columns).sort_values(ascending=False).head(12)
print(imp.round(4))
coef=pd.Series(lr[-1].coef_[0],index=X.columns).sort_values()
print(coef.head(8).round(3));print(coef.tail(8).round(3))
json.dump(dict(n=len(d),pos=round(100*y.mean(),1),res=res,imp=[(k,round(v,4)) for k,v in imp.items()],
 coef_hi=[(k,round(v,3)) for k,v in coef.tail(8)[::-1].items()],coef_lo=[(k,round(v,3)) for k,v in coef.head(8).items()]),open('out/model.json','w'))
