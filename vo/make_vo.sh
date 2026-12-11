set -e
V="en-IN-NeerjaNeural"
gen(){ edge-tts --voice "$V" --rate=-12% --pitch=-2Hz --text "$2" --write-media "vo/$1.mp3" >/dev/null; }
gen vo1 "Every evening, Meera flew her little red kite. And every evening, the kite looked past her, at the moon."
gen vo2 "It wanted to fly so high. It could touch it."
gen vo3 "She fixed it with pieces of everything she loved."
gen vo4 "The moon was never far away. It was everywhere it looked. Especially, right below."
for f in vo/vo*.mp3; do d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f"); echo "$f $d"; done
