import glob,json
f=sorted(glob.glob('outputs/Chair-accuracy-*.json'.lower().replace('outputs/','outputs/')))[-1]
d=json.load(open(f))
print(f)
for label in ['Sitting','Standing',None]:
 rows=[s for s in d['summary'] if label is None or s['target']==label]
 print(label,'finals',[x['final'] for x in rows],{k:round(sum(x[k] for x in rows),2) for k in ('correct','wrong','uncertain')},'longest',max(x['longest_wrong'] for x in rows))
print('largest poll gap',max(r[i+1][0]-r[i][0] for r in d['holds'] for i in range(len(r)-1)))
print('last timestamps',[x[-1][0] for x in d['holds']])
print('cut',d['cutoff'])
