import http.client,json,os,sys
U=os.environ.get('MAKEFUN_ENV_URL') or sys.exit('no env')
C=http.client.HTTPConnection(U.split('://',1)[1].strip('/'))
def post(p,b):
 C.request('POST',p,json.dumps(b),{'content-type':'application/json'})
 r=C.getresponse();d=r.read()
 if r.status>=400:raise Exception(d.decode(errors='replace'))
 return json.loads(d)
M={'.':0,'b':1,'B':2,'w':3,'W':4}
J=[];S=[]
for s in range(32):
 r=s//4;f=(s%4)*2+(r&1);a=[];b=[]
 for dr,df in((1,1),(1,-1),(-1,1),(-1,-1)):
  x,y=r+dr,f+df
  if 0<=x<8 and 0<=y<8:
   m=x*4+((y-(x&1))//2);a.append((dr,m))
   x2,y2=r+2*dr,f+2*df
   if 0<=x2<8 and 0<=y2<8:b.append((dr,m,x2*4+((y2-(x2&1))//2)))
 S.append(a);J.append(b)
def jp(B,s,v,t):
 o=[];st=[(B,s,[s],[])]
 while st:
  D,s2,p,c=st.pop();f=0
  for dr,m,l in J[s2]:
   if v in(1,3) and dr*t<0:continue
   if D[m] and (D[m]<3)!=(t>0) and not D[l]:
    f=1;E=D[:];E[s2]=0;E[m]=0;w=v
    if v==1 and l>27:w=2
    elif v==3 and l<4:w=4
    E[l]=w
    if w!=v:o.append((p+[l],c+[m]))
    else:st.append((E,l,p+[l],c+[m]))
  if not f and c:o.append((p,c))
 return o
def gen(B,t):
 cp=[]
 for s,v in enumerate(B):
  if v and (v<3)==(t>0):cp+=jp(B,s,v,t)
 if cp:return cp
 qu=[]
 for s,v in enumerate(B):
  if v and (v<3)==(t>0):
   for dr,m in S[s]:
    if v in(1,3) and dr*t<0:continue
    if not B[m]:qu.append(([s,m],[]))
 return qu
def ap(B,mv):
 p,c=mv;D=B[:];v=D[p[0]];D[p[0]]=0
 for x in c:D[x]=0
 w=v
 if v==1 and p[-1]>27:w=2
 elif v==3 and p[-1]<4:w=4
 D[p[-1]]=w;return D
def ev(B,t):
 s=0;n=0
 for i,v in enumerate(B):
  if v:
   n+=1;r=i//4;f=(i%4)*2+(r&1);q=3 if 2<=f<=5 else 0
   if v==1:s+=100+6*r+q
   elif v==2:s+=230+q
   elif v==3:s-=100+6*(7-r)+q
   else:s-=230+q
 return s*(48-n)//24*t
LIM=[7000]
ND=[0];TT={}
def sr(B,t,d,a,b,p):
 ND[0]+=1
 if ND[0]>LIM[0]:raise StopIteration
 ms=gen(B,t)
 if not ms:return-9999+p
 if d<=0:
  s=ev(B,t)
  if s>=b:return b
  if s>a:a=s
  if p>18 or not ms[0][1]:return a
  for mv in ms:
   v=-sr(ap(B,mv),-t,0,-b,-a,p+1)
   if v>a:a=v
   if a>=b:return b
  return a
 k=(bytes(B),t);e=TT.get(k)
 if e and e[0]>=d:
  if e[2]==0:return e[1]
  if e[2]==1 and e[1]>=b:return e[1]
  if e[2]==2 and e[1]<=a:return e[1]
 if len(ms)>1:ms.sort(key=lambda m:(-len(m[1]),-((B[m[0][0]]==1 and m[0][-1]>27)or(B[m[0][0]]==3 and m[0][-1]<4))))
 g=-99999;fl=2
 for mv in ms:
  v=-sr(ap(B,mv),-t,d-1,-b,-a,p+1)
  if v>g:g=v
  if g>a:a=g;fl=0
  if a>=b:fl=1;break
 TT[k]=(d,g,fl)
 if len(TT)>400000:TT.clear()
 return g
def root(B,t):
 ms=gen(B,t)
 if len(ms)==1:return ms[0]
 ND[0]=0;n=sum(1 for v in B if v);LIM[0]=7000 if n>16 else 12000 if n>10 else 20000;best=ms[0];od=ms
 try:
  for d in(2,4,6,8,10,12):
   sc=[]
   for mv in od:
    sc.append((sr(ap(B,mv),-t,d-1,-99999,99999,1),mv))
   sc.sort(key=lambda x:x[0]);od=[m for _,m in sc];best=od[0]
 except StopIteration:pass
 return best
def nm(s):return 'abcdefgh'[(s%4)*2+(s//4)%2]+str(s//4+1)
def choose(g):
 q=g['position'].split();B=[M[c] for c in q[0]]
 t=1 if q[1]=='b' else -1
 ms=gen(B,t)
 mv=ms[0] if len(ms)==1 else root(B,t)
 s=''.join(nm(x) for x in mv[0])
 return s if s in g['legal_moves'] else g['legal_moves'][0]
while True:
 g=post('/game',{})
 if g.get('status')=='done':break
 while g.get('status')=='your_move':
  try:m=choose(g)
  except Exception:m=g['legal_moves'][0]
  try:g=post('/move',{'game':g['game'],'move':m})
  except Exception:
   g=post('/game',{})
   if g.get('status')=='your_move':g=post('/move',{'game':g['game'],'move':g['legal_moves'][0]})
 print(f"game {g['game']}: {g.get('outcome')} by {g.get('reason')}",file=sys.stderr)
print(f"done: {g.get('wins')}W {g.get('draws')}D {g.get('losses')}L",file=sys.stderr)
