# original recording -> app MP3: rec.sh key file [end-seconds fade-seconds]
k=$1; f=$2; af=anull; t=; [ -n "$3" ] && { t="-t $3"; af="afade=t=out:st=$(python3 -c "print($3-$4)"):d=$4"; }
ffmpeg -v error -y -i "$f" $t -map 0:a:0 -af "$af" -ac 2 -ar 44100 -b:a 128k -map_metadata -1 -id3v2_version 0 /root/w/rec/$k.mp3
echo $k $(ffprobe -v error -show_entries format=duration,size -of csv=p=0 /root/w/rec/$k.mp3) $(ffmpeg -hide_banner -i /root/w/rec/$k.mp3 -af volumedetect -f null - 2>&1 | sed -n 's/.*\(mean\|max\)_volume: //p' | tr '\n' ' ') sil: $(ffmpeg -hide_banner -i /root/w/rec/$k.mp3 -af silencedetect=n=-50dB:d=4 -f null - 2>&1 | grep -o 'silence_\(start\|end\): [0-9.-]*' | tr '\n' ' ')
