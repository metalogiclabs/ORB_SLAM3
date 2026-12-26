"""Finite, deterministic task: classify depth <= 2 m. Audit feature sufficiency.
No tuning of subset search across producers. Neither noise nor tracking is modeled.
"""
import itertools as it
from pathlib import Path
import subprocess
import numpy as np
import gtsam

src=Path('rtab/corelib/src/util2d.cpp').read_text()
dec=src[src.index('cv::Mat decimate(const cv::Mat & image, int decimation)'):]
dec=dec[:dec.index('\n}')+2]
orb=Path('src/System.cc').read_text().split('cv::resize(depthmap,imDepthToFeed,settings_->newImSize());',1)[1].split('// Check mode change')[0].rstrip()
orb=orb[:orb.rindex('}')]
Path('audit.cpp').write_text(r"""
#include <opencv2/opencv.hpp>
#include <cam/CamRadtan.h>
#include <iostream>
#define UASSERT(x) CV_Assert(x)
#define UASSERT_MSG(x,...) CV_Assert(x)
""" + dec + r"""
float filtered(cv::Mat depthmap){
    cv::Mat imDepthToFeed;
    cv::resize(depthmap,imDepthToFeed,cv::Size(3,3));
""" + orb + r"""
    return imDepthToFeed.at<float>(1,1);
}
int main(){
    for(int i=0;i<2401;i++) {
        int n=i;
        cv::Mat d(6,6,CV_32F,cv::Scalar(1));
        d(cv::Rect(0,0,2,2)).setTo(0);
        std::cout<<"B "<<i;
        for(int j=0;j<4;j++){
            d.at<float>(2+j/2,2+j%2)=n%7;
            n/=7;
        }
        std::cout<<" "<<filtered(d)<<"\\n";
    }
    ov_core::CamRadtan camera(640,480);
    Eigen::VectorXd K(8); K << 240,240,320,240,0,0,0,0;
    camera.set_value(K);
    for(int z=1;z<=6;z++) for(int ray=-2;ray<=2;ray++){
        float x=ray/16.f;
        auto l=camera.distort_f(Eigen::Vector2f(x,0));
        auto r=camera.distort_f(Eigen::Vector2f(x-0.25f/z,0));
        std::cout<<"V "<<z<<" "<<l.x()<<" "<<r.x()<<"\n";
    }
    for(int z=1;z<=6;z++) for(int mask=1;mask<16;mask++) for(int hole=0;hole<=1;hole++){
        cv::Mat d(6,6,CV_32F,cv::Scalar(z));
        if(hole) d(cv::Rect(0,0,2,2)).setTo(0);
        for(int j=0;j<4;j++) d.at<float>(2+j/2,2+j%2)=mask&(1<<j)?z:0;
        cv::Mat old; cv::resize(d,old,cv::Size(3,3));
        std::cout<<"D "<<z<<" "<<mask<<" "<<hole<<" "<<old.at<float>(1,1)<<" "<<filtered(d);
        for(int j=0;j<4;j++){
            cv::Mat crop=d(cv::Rect(2+j%2,2+j/2,2,2)).clone();
            std::cout<<" "<<decimate(crop,2).at<float>(0,0);
        }
        std::cout<<"\n";
    }
}
""")
subprocess.run('g++ -std=c++17 -O1 audit.cpp -Ivins/ov_core/src -I/usr/include/eigen3 $(pkg-config --cflags --libs opencv4) -o audit',shell=True,check=True)
def collision(rows,cols):
    seen={}
    for row in rows:
        key=tuple(row[j+1] for j in cols)
        if key in seen and (row[0]<=2)!=(seen[key][0]<=2):
            return seen[key],row
        seen[key]=row

def audit(name,rows,fields):
    # Output 0 is compulsory. Seek fewest extra fields.
    witness=collision(rows,(0,))
    for n in range(len(fields)):
        choices=[(0,)+s for s in it.combinations(range(1,len(fields)),n) if not collision(rows,(0,)+s)]
        if choices:
            print(name,len(rows),'witness',witness,'minimum extra',n,'choices',[[fields[i] for i in c] for c in choices])
            return
    print(name,'impossible',collision(rows,range(len(fields))))
B=[]; D=[]; V=[]; R=[]; F=[]; G=[]
for line in subprocess.check_output('./audit',text=True).splitlines():
    t,*v=line.split()
    z,*data=map(float,v)
    if t=='B':
        xs=[int(z)//(7**j)%7 for j in range(4)]
        v=sorted(x for x in xs if x)
        expected={0:0,2:0,4:sum(v)/4}.get(len(v), v[len(v)//2] if v else 0)
        assert data[0]==expected
        B.append((xs,data[0]))
    elif t=='V':
        V.append((z,*data))
    else:
        mask,hole,old,new,*phases=data
        k=int(mask).bit_count()
        assert old==z*k/4 and new==(0 if hole and k==2 else z)
        assert all(p==(z if int(mask)&(1<<i) else 0) for i,p in enumerate(phases))
        D.append((z,old,k,hole))
        R.append((z,*phases))
        F.append((z,new,k,hole,old))
camera=gtsam.StereoCamera(gtsam.Pose3(),gtsam.Cal3_S2Stereo(240,240,0,320,240,0.25))
for z,ray in it.product(range(1,7),range(-2,3)):
    p=camera.project(np.array([z*ray/16.,0.,z]))
    G.append((z,p.uL(),p.uR()))
assert len(D)==180 and len(V)==len(G)==30 and np.allclose(V,G)
audit('ORB original',D,['average','count','hole'])
audit('ORB candidate',F,['depth','count','hole','average'])
audit('RTAB decimate',R,['00','10','01','11'])
audit('OpenVINS',V,['left','translated'])
audit('GTSAM',G,['left','right'])
for name,rows in [('OpenVINS',V),('GTSAM',G)]:
    assert all((z<=2)==(l-r>=29.99) for z,l,r in rows)
    print(name,'analytic baseline control')
    # Physical points at 1 and 4 metres with baselines 0.125 and 0.5
    # produce equal disparity. Here the baseline is a necessary assumption.
    assert 240*.125/1==240*.5/4

assert len(B)==2401
from collections import defaultdict
for threshold in range(1,6):
    by_output=defaultdict(set)
    lost=0
    for xs,d in B:
        ys=set(xs)-{0}
        truth=(any(z<=threshold for z in ys),any(z>threshold for z in ys))
        by_output[d].add(truth)
        predicted=(0<d<=threshold,d>threshold)
        lost+=predicted!=truth
        summary=(False,False)
        for z in xs:
            summary=(summary[0] or 0<z<=threshold, summary[1] or z>threshold)
        assert summary==truth
    print('threshold',threshold,'observed evidence mismatch if scalar alone used directly',lost,'of',len(B),'answers at zero',len(by_output[0]))
    assert len(by_output[0])==4
