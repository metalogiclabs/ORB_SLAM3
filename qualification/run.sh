set -eu

export CCACHE_BASEDIR=$PWD CCACHE_SLOPPINESS=pch_defines,time_macros
tar xf Vocabulary/ORBvoc.txt.tar.gz -C Vocabulary
for f in CMakeLists.txt Thirdparty/{DBoW2,g2o}/CMakeLists.txt; do
    sed -i 's/-std=c++11/-std=c++17/g;s/-O3/-O1/g;s/-march=native//g' "$f"
done
build() {
    cmake -S "$1" -B "$1/build" -GNinja -DCMAKE_CXX_COMPILER_LAUNCHER=ccache -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS_RELEASE="-O1 -DNDEBUG -w -Xclang -fno-pch-timestamp -include cstdint -include unistd.h -include array"
    cmake --build "$1/build" --target "$2" -j2
}
git grep -lz 'stdint-gcc.h' -- '*.cpp' '*.cc' '*.h' | xargs -0 -r sed -i 's/stdint-gcc.h/stdint.h/g'
# In both builds preserve the pre-C++17 effect of incrementing a bool.
sed -i 's/mnFullBAIdx++;/mnFullBAIdx = true;/g' src/LoopClosing.cc
build Thirdparty/DBoW2 DBoW2
sed -i '/# If RealSense SDK/,$d' CMakeLists.txt
cat >> CMakeLists.txt <<'CMAKE'

add_executable(metric qualification/real.cc)
target_link_libraries(metric ORB_SLAM3)
target_precompile_headers(ORB_SLAM3 PRIVATE <opencv2/opencv.hpp> <Eigen/Dense> <pangolin/pangolin.h>)
add_dependencies(ORB_SLAM3 g2o)
CMAKE

cp src/System.cc /tmp/fixed.cc
git show 4452a3c4ab75b1cde34e5505a36ec3f9edcdc4c4:src/System.cc > src/System.cc
build . metric
/usr/bin/python3 qualification/real.py baseline
git show 0d1609b180eefcb1f5946a835fc45a05b38c70ed:src/System.cc > src/System.cc
cmake --build build --target metric -j2
/usr/bin/python3 qualification/real.py normalized
cp /tmp/fixed.cc src/System.cc
cmake --build build --target metric -j2
/usr/bin/python3 qualification/real.py repaired
