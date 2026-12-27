from pathlib import Path
def edit(file,needle,extra):
    p=Path('src')/file
    s=p.read_text()
    assert s.count(needle)==1,needle
    p.write_text('#include <cstdio>\n'+s.replace(needle,needle+'\n'+extra))
edit('Tracking.cc','mVelocity = mCurrentFrame.GetPose() * LastTwc;',r"""
                auto xyz = LastTwc.translation();
                auto q = LastTwc.unit_quaternion();
                fprintf(stderr,"TRACE %.9f %lu %lu %d %d %lu %d %.9g %.9g %.9g %.9g %.9g %.9g %.9g\n",
                    mCurrentFrame.mTimeStamp,(unsigned long)mCurrentFrame.mnId,
                    (unsigned long)pCurrentMap->GetId(),nCurMapChangeIndex,
                    pCurrentMap->GetLastBigChangeIdx(),(unsigned long)mnLastRelocFrameId,
                    (int)mnMatchesInliers,xyz.x(),xyz.y(),xyz.z(),q.x(),q.y(),q.z(),q.w());
""")
for name in ['CorrectLoop','MergeLocal']:
    edit('LoopClosing.cc','void LoopClosing::'+name+'()\n{',
         '    fprintf(stderr,"EVENT '+name+' %.9f %lu\\n",mpCurrentKF->mTimeStamp,(unsigned long)mpCurrentKF->mnId);')
