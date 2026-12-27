"""Read only calibrated RGB-D images. The /gt channel is outside the allowlist."""
from pathlib import Path
from rosbags.highlevel import AnyReader
import cv2,numpy as np,re
cv2.setNumThreads(1)
def stamp(m):
    s=m.header.stamp
    return s.sec+s.nanosec*1e-9
def write(a,b):
    cand=sorted((abs(x-y),i,j) for i,(x,_) in enumerate(a) for j,(y,_) in enumerate(b) if abs(x-y)<.02)
    pairs={};used=set()
    for _,i,j in cand:
        if i not in pairs and j not in used:pairs[i]=j;used.add(j)
    with open('/tmp/list','w') as out, open('frames','w') as times:
        for i,j in sorted(pairs.items()):
            print(a[i][0],b[j][0],file=times)
            print(a[i][0],a[i][1],b[j][1],file=out)
    print('FRAMES',len(a),len(b),len(pairs))
    assert len(pairs)>100
with AnyReader([Path('/tmp/data.bag')]) as reader:
    streams=['/d400/color/image_raw','/d400/aligned_depth_to_color/image_raw','/d400/color/camera_info']
    pics=[[],[]]
    for c,_,buf in reader.messages(connections=[c for c in reader.connections if c.topic in streams]):
        m=reader.deserialize(buf,c.msgtype)
        k=streams.index(c.topic)
        if k==2:
            fx,fy,cx,cy=m.K[[0,4,2,5]]
            Path('intrinsics').write_text(f'{fx} {fy} {cx} {cy}\n')
            cfg=Path('Examples/RGB-D/TUM3.yaml').read_text()
            for field,v in {'Camera1.fx':fx,'Camera1.fy':fy,'Camera1.cx':cx,'Camera1.cy':cy,'Camera.width':m.width,'Camera.height':m.height,'Camera.RGB':0,'RGBD.DepthMapFactor':1000.0,'Stereo.b':0.05}.items():
                cfg,n=re.subn('^'+re.escape(field)+':.*$',field+': '+str(v),cfg,flags=re.M)
                assert n==1,field
            Path('/tmp/real.yaml').write_text(cfg)
            print('CAL',fx,fy,cx,cy,m.D)
            continue
        p=f'/tmp/{k}-{len(pics[k])}.png'
        if not pics[k]:print('CHANNEL',c.topic,m.encoding,m.width,m.height)
        if k==0:
            assert m.encoding in ('rgb8','bgr8')
            img=m.data.reshape(m.height,m.width,3)
            if m.encoding=='rgb8':img=cv2.cvtColor(img,cv2.COLOR_RGB2BGR)
        else:
            assert m.encoding in ('16UC1','mono16')
            img=m.data.view('<u2').reshape(m.height,m.width)
        assert cv2.imwrite(p,img,[cv2.IMWRITE_PNG_COMPRESSION,1])
        pics[k].append((stamp(m),p))
    write(*pics)
