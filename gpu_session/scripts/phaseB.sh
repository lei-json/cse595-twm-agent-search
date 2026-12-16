#!/bin/bash
# Waits for Angle 1 to finish, then starts phase B: Angle 3 (real, sim, random arms) in their own tmux windows,
# Angle 1's analysis + Figure 1, and the Angle 4 replay.
source ~/study.env
cd ~/cse595
until grep -q "A1_EXIT=" ~/angle1.log; do sleep 10; done
if ! grep -q "A1_EXIT=0" ~/angle1.log; then echo "Angle 1 failed; phase B not started"; exit 1; fi
echo "$(date +%T) Angle 1 done; starting phase B"
for arm in real sim random; do
  w=16
  if [ "$arm" = random ]; then w=8; fi
  tmux new-window -d -t ssh_tmux -n "a3-$arm" "bash $HOME/run_arm.sh $arm $w"
done
uv run python scripts/analyze_angle1.py --run-id angle1_search 2>&1 | tee ~/analyze_angle1.log
uv run python scripts/plot_figure1.py --run-id angle1_search 2>&1 | tail -2
uv run python scripts/run_angle4.py replay --runs angle1_search --top-gap 3 --gap-run angle1_search --workers 8 \
  2>&1 | tee ~/angle4_replay.log | tail -5
echo "A4_REPLAY_EXIT=${PIPESTATUS[0]}"
echo "$(date +%T) phase B launched; Angle 1 analysis and Angle 4 replay done"
