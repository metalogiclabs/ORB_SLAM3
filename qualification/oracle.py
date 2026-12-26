# Exercise the exact resize block independently of pose estimation.
from pathlib import Path
import subprocess
source = Path('src/System.cc').read_text().split('System::TrackRGBD(')[1]
block = source[source.index('// Missing depth'):source.index('// Check mode')].split('\n    }')[0]
assert 'cv::divide' in block
Path('/tmp/oracle.cc').write_text(r"""
#include <opencv2/opencv.hpp>
#include <limits>
#include <iostream>
struct Settings { cv::Size newImSize() { return {1,1}; } };
int main() {
    Settings settings, *settings_=&settings;
    const float vals[]={0,-1,NAN,INFINITY,1,2,7};
    int tests=0;
    for (float a:vals) for (float b:vals) for(float c:vals) for(float d:vals) {
        cv::Mat depthmap=(cv::Mat_<float>(2,2)<<a,b,c,d), imDepthToFeed=depthmap.clone();
        double sum=0;
        int count=0;
        for(float x:{a,b,c,d}) if(std::isfinite(x)&&x>0) {sum+=x; ++count;}
""" + block + r"""
        double actual=imDepthToFeed.at<float>(0,0);
        if(!(std::abs(actual-(count ? sum/count : 0))<1.e-6)) return 1;
        ++tests;
    }
    std::cout<<"independent depth checks "<<tests<<std::endl;
}
""")
subprocess.run('g++ -std=c++17 /tmp/oracle.cc $(pkg-config --cflags --libs opencv4) -o /tmp/oracle && /tmp/oracle',shell=True,check=True)
