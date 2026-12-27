import numpy as np
def save(m,path):
 trees=[]
 for est in m.estimators_:
  t=est.tree_
  p=t.value[:,0,:]
  trees.append(np.column_stack((t.children_left,t.children_right,t.feature,t.threshold,p[:,1]/p.sum(1))))
 np.savez_compressed(path,*trees)
class Forest:
 def __init__(self,path):
  with np.load(path,allow_pickle=False) as archive:self.trees=list(archive.values())
 def predict_proba(self,X):
  score=np.zeros(len(X))
  for tree in self.trees:
   indices=np.zeros(len(X),int)
   while True:
    active=np.flatnonzero(tree[indices,0]>=0)
    if not len(active):break
    l,r,f,t,_=tree[indices[active]].T
    indices[active]=np.where(X[active,f.astype(int)].astype(float)<=t,l,r)
   score+=tree[indices,4]
  score/=len(self.trees)
  return np.column_stack((1-score,score))

import numpy as np, cv2 as cv, json, glob, sys, csv
from pathlib import Path
cv.setNumThreads(2)
base=Path(__file__).resolve().parent
def read(v,t):
 v.set(cv.CAP_PROP_POS_MSEC,(t-13)*1000)
 frames=[]
 for i in range(390):
  ok,img=v.read()
  if not ok:raise ValueError('Vídeo incompleto')
  frames.append(cv.cvtColor(cv.resize(img,(640,360)),cv.COLOR_BGR2GRAY))
 return np.array(frames)
def features(a):
 rows=[];xy=[]
 for i in range(3,387,3):
  b=a[i]
  d=np.minimum(cv.absdiff(b,a[i-3]),cv.absdiff(b,a[i+3]))
  m=cv.dilate(np.uint8(d>18),np.ones((3,3),np.uint8))
  imgs=[cv.copyMakeBorder(im,12,12,12,12,cv.BORDER_REPLICATE) for im in [b,d]]
  for blob in cv.findContours(m,cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)[0]:
   x,y,w,h=cv.boundingRect(blob)
   if not (4<=w<=23 and 4<=h<=23 and .36<w/h<2.8 and cv.contourArea(blob)>=11):continue
   x+=w//2;y+=h//2
   if x<125 and y<44:continue
   z=[w,h,cv.contourArea(blob),cv.arcLength(blob,True)]
   for im in imgs:
    patch=im[y:y+24,x:x+24]
    z.extend(cv.resize(patch,(6,6),interpolation=cv.INTER_AREA).flatten())
    for r in (3,6,10):
     p=patch[12-r:12+r,12-r:12+r]
     z.extend([p.mean(),p.std(),p.max(),p.min()])
   rows.append(z);xy.append([i//3,x,y])
 return np.float32(rows),np.array(xy)
def predict(model,X,xy,limit=.65):
 if not len(X):return {}
 scores=model.predict_proba(X)[:,1]
 out={}
 for n in scores.argsort():
  j,x,y=map(int,xy[n])
  if scores[n]>=limit:out[j]=(x,y,round(float(scores[n]),3))
 return out
if __name__=='__main__':
 v=cv.VideoCapture(sys.argv[1]);model=Forest(base/"balon.npz")
 with open('estimaciones.csv','x',newline='') as h:
  w=csv.writer(h);w.writerow(['fin_s','tiempo_ms','x640','y360','fraccion_votos'])
  for t in map(int,sys.argv[2:]):
   pred=predict(model,*features(read(v,t)))
   for j in sorted(pred):w.writerow([t,1000*(t-13)+100*j,*pred[j]])
