set -eu
case "$SEQ" in
 office*) group=office1-1_7 ;;
 cafe*) group=cafe1-1_2 ;;
esac
url=https://huggingface.co/datasets/shixuesong/openloris-scene/resolve/cbc03108723d08322b23d0338680bffa9404cce9/rosbag/$group-rosbag.tar
start=0
if [[ $SEQ == office1-2 ]]; then start=$((512+((1245178774+511)/512)*512)); fi
curl --retry 3 -fsSL --range "$start-$((start+511))" "$url" -o header
size=$(python -c 'import tarfile,sys; t=tarfile.TarInfo.frombuf(open("header","rb").read(),"utf8","strict"); assert t.name==sys.argv[1]+".bag",t.name;print(t.size)' "$SEQ")
echo "BAG $SEQ $start $size"
curl --retry 3 -fsSL --range "$((start+512))-$((start+511+size))" "$url" -o /tmp/data.bag
test "$(stat -c %s /tmp/data.bag)" = "$size"
sha256sum /tmp/data.bag | tee source.sha