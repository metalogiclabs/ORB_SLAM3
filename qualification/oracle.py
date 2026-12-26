from pathlib import Path
import subprocess
def block(source):
    s=source.split("System::TrackRGBD(")[1].split("imToFeed = resizedIm;")[1].split("// Check mode")[0]
    return s.rsplit('}',1)[0]
original=block(subprocess.check_output(['git','show','4452a3c4ab75b1cde34e5505a36ec3f9edcdc4c4:src/System.cc'],text=True))
fixed=block(Path('src/System.cc').read_text())
Path('/tmp/edges.cc').write_text(r"""
#include <opencv2/opencv.hpp>
#include <cmath>
#include <algorithm>
#include <iostream>
struct Settings { cv::Size size; cv::Size newImSize(){return size;} };
cv::Mat resizeOld(const cv::Mat& depthmap,Settings* settings_){
 cv::Mat imDepthToFeed=depthmap.clone();
""" + original + r"""
 return imDepthToFeed;
}
cv::Mat resizeNew(const cv::Mat& depthmap,Settings* settings_){
 cv::Mat imDepthToFeed=depthmap.clone();
""" + fixed + r"""
 return imDepthToFeed;
}
int main(){
 Settings half{{1,1}};
 int count=0,edges=0,phantom=0,dense=0;
 for(int type:{CV_16U,CV_32F}){
  std::vector<float> vals{0,1000,1001,2000,5000,65000};
  if(type==CV_32F) vals.insert(vals.end(),{-1,NAN,INFINITY});
  for(float a:vals)for(float b:vals)for(float c:vals)for(float d:vals){
    cv::Mat f=(cv::Mat_<float>(2,2)<<a,b,c,d),m;
    f.convertTo(m,type);
    cv::Mat old=resizeOld(m,&half),now=resizeNew(m,&half);
    old.convertTo(old,CV_32F); now.convertTo(now,CV_32F);
    double v=now.at<float>(0,0),u=old.at<float>(0,0);
    std::vector<float> good;
    for(float x:{a,b,c,d}) if(x>0 && std::isfinite(x))good.push_back(x);
    ++count;
    if(good.size()==4){++dense;if(u!=v)return 1; continue;}
    if(good.empty()){if(v!=0)return 2; continue;}
    if(std::find(good.begin(),good.end(),v)==good.end())return 3;
    if(std::count_if(good.begin(),good.end(),[=](float x){return x<v;})*2>=good.size())return 4;
    if(std::count_if(good.begin(),good.end(),[=](float x){return x>v;})*2>good.size())return 5;
    if(*std::max_element(good.begin(),good.end())-*std::min_element(good.begin(),good.end())>=500){
     ++edges;
     phantom+=std::find(good.begin(),good.end(),u)==good.end();
    }
  }
  cv::Mat src(48,64,type);cv::randu(src,1,30000);
  for(cv::Size size:{cv::Size(23,17),cv::Size(32,48),cv::Size(128,96),cv::Size(32,24)}){
    Settings s{size};cv::Mat u=resizeOld(src,&s),v=resizeNew(src,&s);
    u.convertTo(u,CV_32F);v.convertTo(v,CV_32F);
    if(cv::norm(u,v,cv::NORM_INF)!=0)return 6;
  }
 }
 int neighborhoods=0;
 for(int bits=0;bits<256;++bits) for(int mask=1;mask<=15;++mask){
    cv::Mat m=cv::Mat::zeros(6,6,CV_16U);
    int k=0;
    for(int i=0;i<9;++i) if(i!=4){
        if(bits & (1<<k)) m(cv::Rect(2*(i%3),2*(i/3),2,2)).setTo(1000);
        ++k;
    }
    for(int i=0;i<4;++i) if(mask&(1<<i))m.at<unsigned short>(2+i/2,2+i%2)=4000;
    Settings size{{3,3}};
    auto v=resizeNew(m,&size).at<float>(1,1);
    if(v!=((__builtin_popcount(mask)==2 && bits!=255)?0:4000))return 7;
    ++neighborhoods;
 }
 std::cout<<"NEIGHBORHOODS "<<neighborhoods<<std::endl;
 std::cout<<"PATCHES "<<count<<" DENSE "<<dense<<" PARTIAL_EDGES "<<edges<<" OLD_UNOBSERVED "<<phantom<<" NEW_UNOBSERVED 0"<<std::endl;
}
""")
subprocess.run('g++ -std=c++17 /tmp/edges.cc $(pkg-config --cflags --libs opencv4) -o /tmp/edges && /tmp/edges',shell=True,check=True)
