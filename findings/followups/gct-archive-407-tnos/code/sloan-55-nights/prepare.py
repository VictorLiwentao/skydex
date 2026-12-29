from pathlib import Path
import pandas as pd,os
a=pd.read_csv('all.csv')
t=['NSC0238','NSC0193','NSC0297','NSC0186','NSC0283','NSC0228','NSC0293','NSC0226','HSC0788','HSC0716','HSC0320','HSC1278']
b=a[(a.name.isin(t)&(a.sep<8)&(a.elapsed>1))|((a.name=='NSC0237')&(a.sep<12)&(a.site=='705'))|((a.name=='NSC0244')&(a.sep<6)&(a.site=='V00'))|((a.name=='NSC0528')&(a.sep<3)&(a.site=='R87'))]
b.to_csv('subset.csv',index=False)
p=pd.read_csv(Path(os.environ.get('DATA','.'))/'Table_S5_linked_detections.csv',dtype={'detection_id':str})
p[p.catalogue_name.isin(b.name)].to_csv('training.csv',index=False)
f=pd.read_csv('states.csv')
f[f.catalogue_name.isin(b.name)].to_csv('selected.csv',index=False)
