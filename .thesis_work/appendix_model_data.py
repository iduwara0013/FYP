"""Read existing project models and export diagnostics; never retrain or replace artifacts."""
from pathlib import Path
import hashlib,json,sys
print('Loading numerical libraries',flush=True)
import joblib,numpy as np,pandas as pd,sklearn,xgboost
from sklearn.model_selection import train_test_split
from sklearn.metrics import r2_score,mean_absolute_error,mean_squared_error
root=Path(r'D:\Final year\FYP')
base=root/'apps/Backend/python_backend'; out=root/'.thesis_work/appendices'
out.mkdir(exist_ok=True)
df=pd.read_csv(base/'sri_lanka_vegetable_dataset.csv')
print('Dataset loaded',df.shape,flush=True)
med=df.groupby('crop')['production_kg'].transform('median')
features=df.copy();features['relative_supply']=features.production_kg/med
idx=np.arange(len(df));train,test=train_test_split(idx,test_size=.2,random_state=42)
data={'date':'29 October 2026','dataset':{'rows':len(df),'columns':list(df.columns),'missing':int(df.isna().sum().sum()),'crops':int(df.crop.nunique()),'districts':int(df.district.nunique()),'years':[int(df.year.min()),int(df.year.max())]},'test_rows':len(test),'versions':{'python':sys.version.split()[0],'scikit_learn':sklearn.__version__,'xgboost':xgboost.__version__},'hashes':{},'models':{}}
for path in [base/'sri_lanka_vegetable_dataset.csv',*(base/'src/models').glob('*')]:
 if path.suffix in ['.csv','.joblib']:data['hashes'][str(path.relative_to(base))]=hashlib.sha256(path.read_bytes()).hexdigest()
for key,target,modelname,featurename in [('production','production_kg','yield_prediction_model.joblib','yield_model_features.joblib'),('price','price_rs_per_kg','price_prediction_model.joblib','price_model_features.joblib')]:
 pipeline=joblib.load(base/'src/models'/modelname)
 print('Model loaded:',key,flush=True)
 pipeline.named_steps['model'].set_params(n_jobs=1)
 fs=joblib.load(base/'src/models'/featurename)
 y=features.iloc[test][target].to_numpy(); pred=pipeline.predict(features.iloc[test][fs])
 print('Predictions completed:',key,flush=True)
 importance=np.asarray(pipeline.named_steps['model'].feature_importances_)
 grouped={}; start=0
 for name,transformer,cols in pipeline.named_steps['prep'].transformers_:
  if name=='remainder':continue
  if hasattr(transformer,'categories_'):
   for col,categories in zip(cols,transformer.categories_):
    grouped[col]=float(importance[start:start+len(categories)].sum());start+=len(categories)
  else:
   for col in cols:grouped[col]=float(importance[start]);start+=1
 crop_metrics=[]
 for crop in sorted(df.crop.unique()):
  mask=features.iloc[test].crop.to_numpy()==crop
  crop_metrics.append({'crop':crop,'n':int(mask.sum()),'mae':float(mean_absolute_error(y[mask],pred[mask]))})
 data['models'][key]={'features':fs,'actual':y.tolist(),'predicted':pred.tolist(),'r2':float(r2_score(y,pred)),'mae':float(mean_absolute_error(y,pred)),'rmse':float(np.sqrt(mean_squared_error(y,pred))),'mean_residual':float(np.mean(y-pred)),'importance':grouped,'per_crop':crop_metrics}
numeric=list(df.select_dtypes(include='number').columns)
data['numeric_columns']=numeric
data['correlation']=df[numeric].corr().to_numpy().tolist()
data['histograms']={}
for col in ['land_area_ha','rainfall_mm','production_kg','price_rs_per_kg']:
 counts,edges=np.histogram(df[col],bins=24)
 data['histograms'][col]={'counts':counts.tolist(),'edges':edges.tolist()}
data['coverage']={col:dict(sorted(df[col].value_counts().to_dict().items())) for col in ['crop','district']}
(out/'diagnostics.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in data.items() if k in ['date','dataset','versions','test_rows']},indent=2))
for key,m in data['models'].items():print(key,{k:m[k] for k in ['r2','mae','rmse','mean_residual','importance']})
