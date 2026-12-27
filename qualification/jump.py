import sys,numpy as np
k=sys.argv[1]
x=np.loadtxt('pose-'+k+'.txt')
records={}
for s in open('trace-'+k+'.log'):
    if s.startswith('TRACE '):
        v=np.array(list(map(float,s.split()[1:])))
        records[v[0]]=v
def magnitude(a,b):
    return (round(np.linalg.norm(a[:3]-b[:3]),4),round(np.degrees(2*np.arccos(np.clip(abs(a[3:]@b[3:])/np.linalg.norm(a[3:])/np.linalg.norm(b[3:]),0,1))),3))
print('TRACKED',k,int(sum(x[:,1]==2)),len(x))
for i in range(1,len(x)):
    if x[i,1]!=2 or x[i-1,1]!=2:continue
    a,b=x[i-1,2:],x[i,2:]
    m,r=magnitude(a,b)
    if m<.5 and r<30 and i!=572:continue
    v=records.get(x[i,0])
    if v is None:
        print('NO_TRACE',i,x[i,0]);continue
    print('JUMP',k,i,'raw',m,r,'rebase',magnitude(a,v[7:]),'local',magnitude(v[7:],b),'id map change big reloc inliers',v[1:7].astype(int))
