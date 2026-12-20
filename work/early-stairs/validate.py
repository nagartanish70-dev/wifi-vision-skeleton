import ast,sys
for name in sys.argv[1:]:
 print(name)
 for line in open(name):
  if not line.startswith(('stair','turn','guided','spot','pc-')):continue
  k,ev=line.split(' ',1)
  hits,wr=ev.split('] [',1)
  a,b=ast.literal_eval(hits+']')
  assert a==b,line
  old,new=ast.literal_eval('['+wr)
  if len(old)!=len(new):print('changed episodes',k,len(old),len(new))
