"""What a person draws on img_0130: one line around everything that model_2 calls lamella and model_3 calls background. Prints points in image pixels."""
import sys,json,numpy as np,tifffile; from scipy import ndimage as N
m=tifffile.imread(f'{sys.argv[1]}/masks/model_3/img_0130.tif')==2; X=np.arange(606,996,5); y=N.gaussian_filter1d(m[:,X].argmax(0).astype(float),1)-2
low=np.array([(597,200),(598,184),*zip(X,y),(997,27),(1000,60),(1002,96),(1010,78),(1020,84),(1029,94)],float)
back=np.array([(1034,70),(1032,30),(1026,5),(1000,3),(900,3),(820,3),(752,4),(744,24),(722,34),(708,52),(700,76),(688,98),(694,112),(672,134),(650,146),(626,152),(622,120),(617,74),(608,74),(605,110),(606,146),(598,160),(595,185),(597,200)],float)
p=np.vstack([low,back]); s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; t=np.linspace(0,s[-1],170); q=np.array([N.gaussian_filter1d(np.interp(t,s,p[:,i]),1.0,mode='nearest') for i in(0,1)]).T
q[:,1]=q[:,1].clip(2); print(json.dumps({'size':m.shape[::-1],'points':q.tolist()}))
