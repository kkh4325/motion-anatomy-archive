#!/bin/sh
# After finish_stairsup.sh: regenerate the events JSON (complete cleaning log; data identical), rebuild the ascent card data/viewer meta/cards, then the site.
set -e
cd /home/user/gait-card
S=/tmp/claude-0/s/229636618750/scratchpad
echo "== export (log only) $(date +%T)"; python3 -I stairs_up/export_camargo_up.py /home/user/gait-card/data_camargo/AB25_x/01_20_2019/stair Stair_4_R_01_05 > $S/export_final.out 2>&1; grep -i "thigh labels" $S/export_final.out | cut -c1-200
echo "== card data $(date +%T)"; python3 build_card_data.py stairsup > $S/card_data_stairsup.out 2>&1; tail -1 $S/card_data_stairsup.out
echo "== merge motion $(date +%T)"; python3 trunk/merge_motion.py stairsup | tail -1
echo "== cards $(date +%T)"; python3 build_cards.py > $S/build_cards.out 2>&1; tail -5 $S/build_cards.out
echo "== offline bundles + site $(date +%T)"; rm -f dist/run_viewer_offline.html dist/stairs_viewer_offline.html dist/stairs2_viewer_offline.html dist/stairsup_viewer_offline.html
NO_ZIP=1 python3 mesh/build_site.py > $S/build_site.out 2>&1; tail -4 $S/build_site.out
echo "POST DONE $(date +%T)"
