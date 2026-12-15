#!/usr/bin/env bash
# V3 Prehook + motion graphics and sound effects (CLAUDE-V3-PREHOOK-MOTION.md). Review only — not for publishing.
# Same picture and sound as build-v3-prehook.sh (pre-hook chase, hook, seller call, pop, narration, end card and its
# closing sting untouched); MOTION=1 adds the vector/alpha layer (render_v3_flow.py, flow_inserts.py) and the motion
# sfx bus ducked under the narration (build-v3-flow.sh). lamp-awareness-v3-prehook.mp4 is not touched.
set -euo pipefail
cd "$(dirname "$0")"
MOTION=1 OUT_PRE=lamp-awareness-v3-prehook-motion-review.mp4 ./build-v3-prehook.sh
