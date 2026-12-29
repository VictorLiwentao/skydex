from analysis import *
x=pd.read_csv('space-state.csv').values[0]
C=pd.read_csv('space-cov.csv').values
T=60760.
np.savez('joint.npz',x=x,C=C,T=T)
fit(pd.read_csv('astrometry.csv'),x,T,'ground')
