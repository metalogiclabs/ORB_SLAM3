#include "System.h"
#include <opencv2/opencv.hpp>
#include <thread>
#include <iomanip>
#include <fstream>
int main(int argc,char **argv){
 cv::setNumThreads(1);
 ORB_SLAM3::System sys("Vocabulary/ORBvoc.txt","/tmp/real.yaml",ORB_SLAM3::System::RGBD,false);
 std::ifstream list(argv[1]);
 std::ofstream out(argv[2]);
 std::string rgb,dep;
 double t;
 while(list>>t>>rgb>>dep){
   auto start=std::chrono::steady_clock::now();
   auto a=cv::imread(rgb,cv::IMREAD_UNCHANGED), b=cv::imread(dep,cv::IMREAD_UNCHANGED);
   if(a.empty()||b.type()!=CV_16U||b.size()!=a.size()) return 2;
   auto T=sys.TrackRGBD(a,b,t).inverse();
   out<<std::setprecision(16)<<t<<" "<<sys.GetTrackingState()<<" "<<T.translation().transpose()<<" "<<T.unit_quaternion().coeffs().transpose()<<std::endl;
   std::this_thread::sleep_until(start+std::chrono::milliseconds(33));
 }
 sys.Shutdown();
}
