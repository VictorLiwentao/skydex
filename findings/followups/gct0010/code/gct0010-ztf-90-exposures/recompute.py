from stat19 import *
for tag,file in [('', 'planA.csv'),('B','stageB.csv')]:
 for pref in 'SD':run(pref,file,'ztf',tag)
