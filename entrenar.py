from detector import *

from sklearn.ensemble import RandomForestClassifier
ends=list(map(int,['115', '121', '145', '171', '185', '213', '231', '247', '271', '295', '319', '339', '359', '393', '417', '479', '503', '519', '557', '593', '615', '677', '697', '733', '759', '773', '807', '853', '945', '975', '1003', '1023', '1045', '1055', '1079', '1105', '1137', '1173', '1191', '1213', '1227']))
r=list(csv.reader(open('revision.csv'),delimiter=';'))[1:]
cuts={int(e):int(ms)//100 for ms,x,y,z,e in r if z=='fin_punto'}
print('sin fin',set(ends)-cuts.keys())
valid={n for t in ends for n in range(t*10-130,cuts.get(t,t*10-1)+1)}
labels={int(ms)//100:(int(x),int(y)) if z=='revisada' else None for ms,x,y,z,e in r if z in ('revisada','no_visible') and x!='-1' and int(ms)//100 in valid}
print('labels',len(labels),sum(bool(x) for x in labels.values()))
g=json.load(open('marcas.json'))
train=[];test=[];v=cv.VideoCapture(sys.argv[1])
for t in ends:
 start=t*10-130
 if not Path(str(t)+'.npz').exists():
  X,xy=features(read(v,t));np.savez_compressed(str(t),X=X,xy=xy)
 with np.load(str(t)+'.npz') as f:X,xy=f['X'],f['xy']
 if t in ends[-10:]:test.append((t,X,xy));continue
 ref={start+j:p for m in g if m['t']==t and t not in (1003,1137) for j,p in enumerate(m['marks']) if p and start+j in valid}
 ref.update(labels)
 for j in np.unique(xy[:,0]):
  n=start+j
  if n not in ref or not start<=n<=cuts.get(t,t*10-1):continue
  mask=xy[:,0]==j;d=np.linalg.norm(xy[mask,1:]-(ref[n] or (999,999)),axis=1)
  take=(d>14)|(d<=6)
  train.append((X[mask][take],(d[take]<=6).astype(int)))
X,Y=map(np.concatenate,zip(*train));print('train',len(Y),Y.sum())
m=RandomForestClassifier(n_estimators=160,random_state=42,max_depth=14).fit(X,Y);save(m,base/'candidato.npz')
for name in ['balon.npz','candidato.npz']:
 m=Forest(base/name);pred={}
 for t,X,xy in test:
  for j,p in predict(m,X,xy).items():pred[t*10-130+j]=p
 known=[n for n in labels if n>=ends[-10]*10-130 and labels[n]]
 hidden=[n for n in labels if n>=ends[-10]*10-130 and not labels[n]]
 print(name,len(known),sum(n in pred for n in known),sum(n in pred and np.linalg.norm(np.array(pred[n][:2])-labels[n])<=6 for n in known),len(hidden),sum(n in pred for n in hidden),len(pred))
 Path('test-'+Path(name).stem+'.json').write_text(json.dumps(pred))
