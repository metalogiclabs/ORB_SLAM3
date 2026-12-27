from pathlib import Path
from rosbags.highlevel import AnyReader
import json
poses={}
with AnyReader([Path('/tmp/data.bag')]) as reader:
    for c,t,b in reader.messages(connections=[c for c in reader.connections if c.topic=='/tf_static']):
        for tf in reader.deserialize(b,c.msgtype).transforms:
            if tf.header.frame_id.strip('/')!='base_link':continue
            x=tf.transform.translation
            r=tf.transform.rotation
            poses[tf.child_frame_id.strip('/')]=[x.x,x.y,x.z,r.x,r.y,r.z,r.w]
    for topic in ('/scan','/odom'):
        c,t,b=next(reader.messages(connections=[c for c in reader.connections if c.topic==topic]))
        m=reader.deserialize(b,c.msgtype)
        print('FRAME',topic,m.header.frame_id,getattr(m,'child_frame_id',''))
print('CALIBRATION',poses['d400_color'],poses['laser'])
Path('extrinsics.json').write_text(json.dumps(poses))
