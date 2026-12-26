#include "System.h"
#include <opencv2/opencv.hpp>
#include <iostream>
#include <iomanip>
#include <thread>
#include <chrono>
int main(int argc,char** argv) {
    if(argc!=7) return 2;
    cv::setNumThreads(1);
    int mask=atoi(argv[1]), seed=atoi(argv[2]), z=atoi(argv[3]), dx=atoi(argv[4]);
    int scale=atoi(argv[5]), floating=atoi(argv[6]);
    cv::Mat scene(480,840,CV_8U);
    cv::RNG(seed).fill(scene,cv::RNG::UNIFORM,0,256);
    cv::GaussianBlur(scene,scene,{3,3},0.65);
    cv::Mat depth(480*scale,640*scale,floating?CV_32F:CV_16U,cv::Scalar(0));
    for(int y=0;y<depth.rows;y++) for(int x=0;x<depth.cols;x++)
        if(mask & (1<<((x%2)+2*(y%2)))) {
            if(floating) depth.at<float>(y,x)=z;
            else depth.at<unsigned short>(y,x)=z*1000;
        }
    ORB_SLAM3::System system("Vocabulary/ORBvoc.txt","/tmp/test.yaml",ORB_SLAM3::System::RGBD,false);
    for(int i=0;i<=8;i++){
        cv::Mat frame;
        cv::resize(scene(cv::Rect(100+i*dx,0,640,480)),frame,depth.size(),0,0,cv::INTER_NEAREST);
        auto pose=system.TrackRGBD(frame,depth,1.0+i/30.);
        auto center=pose.inverse().translation().eval();
        std::ostringstream row;
        row<<"POSE "<<i<<" "<<system.GetTrackingState()<<" "<<std::setprecision(9)
           <<center[0]<<" "<<center[1]<<" "<<center[2]<<" "<<pose.so3().log().norm()<<"\n";
        std::cout<<row.str()<<std::flush;
        std::this_thread::sleep_for(std::chrono::milliseconds(80));
    }
    system.Shutdown();
}
