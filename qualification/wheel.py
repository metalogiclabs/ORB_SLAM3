from rosbags.highlevel import AnyReader
from pathlib import Path
with AnyReader([Path('/tmp/data.bag')]) as reader:
    print([(c.topic,c.msgtype,c.msgcount) for c in reader.connections])
    cs=[c for c in reader.connections if c.msgtype.endswith('/Odometry')]
    assert len(cs)==1
    with open('wheel.txt','w') as out:
        for c,t,b in reader.messages(connections=cs):
            m=reader.deserialize(b,c.msgtype)
            s=m.header.stamp
            p=m.pose.pose.position
            q=m.pose.pose.orientation
            print(s.sec+s.nanosec*1e-9,p.x,p.y,p.z,q.x,q.y,q.z,q.w,t*1e-9,file=out)
