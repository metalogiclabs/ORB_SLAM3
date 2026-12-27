from physical import *
t=np.loadtxt("frames")[:,0]
wheels=samples(t,'wheel.txt');scans=samples(t,'laser.txt')
for name,rows in json.loads(Path('labels/alarms.json').read_text()).items():
    g={(int(r[0]),int(r[1])):r for r in np.loadtxt('checked/'+name+'.csv',delimiter=',')}
    for i,j,p,q,raw,d,w,l in rows:
        if p!='out' or q!='?' or (i,j) not in g:continue
        r=g[i,j]
        # Resolve sign using both archived absolute errors. No new reference fitting.
        truths=[x for x in (raw-r[2],raw+r[2]) if x>=0 and abs(abs(d-x)-r[6])<1e-4]
        assert len(truths)==1
        gt=truths[0]
        a,ew=source(wheels,i,j);b,el=source(scans,i,j,True)
        assert abs(a-w)<1e-4 and abs(b-l)<1e-4
        alarm,mid,cert,radius,status=repair(raw,d,w,l,ew,el)
        assert alarm and status==q
        print('HISTORY',name,i,j,*[round(z,4) if z is not None else '-' for z in (d,w,l,gt,r[6],mid,abs(mid-gt) if mid!=None else None,cert,radius)])
