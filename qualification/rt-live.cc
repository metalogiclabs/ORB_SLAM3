#include <rtabmap/core/Odometry.h>
#include <rtabmap/core/Rtabmap.h>
#include <rtabmap/core/SensorData.h>
#include <opencv2/opencv.hpp>
#include <fstream>
#include <memory>
#include <iomanip>
using namespace rtabmap;
int main(){
    cv::setNumThreads(1);
    ParametersMap params{{"RGBD/LinearUpdate","0"},{"RGBD/AngularUpdate","0"},{"Mem/BinDataKept","false"},{"Rtabmap/DetectionRate","0"}};
    std::unique_ptr<Odometry> odom(Odometry::create(params));
    Rtabmap map;
    map.init(params);
    double fx,fy,cx,cy,t;
    std::ifstream input("/tmp/list"),cal("intrinsics");
    if(!(cal>>fx>>fy>>cx>>cy)) return 2;
    std::ofstream out("rtab-live.txt");
    std::string rgb,dep;
    while(input>>t>>rgb>>dep){
        auto a=cv::imread(rgb), b=cv::imread(dep,cv::IMREAD_UNCHANGED);
        if(a.empty()||b.type()!=CV_16U||b.size()!=a.size())return 3;
        CameraModel model(fx,fy,cx,cy,CameraModel::opticalRotation(),0,a.size());
        SensorData data(a,b,model,0,t);
        Transform o=odom->process(data);
        bool ok=!o.isNull() && map.process(data,o);
        out<<std::setprecision(16)<<t<<" "<<ok;
        if(ok){
            for(const auto &pose:{map.getMapCorrection()*o,o})
                for(int i=0;i<12;i++)out<<" "<<pose.data()[i];
        }
        out<<std::endl;
    }
    map.close();
}
