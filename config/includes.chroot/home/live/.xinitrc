#!/bin/sh

xset s off -dpms s noblank

openbox &
OPENBOX_PID=$!

sleep 1

sudo -E /usr/local/bin/launch-workspace.sh

wait "$OPENBOX_PID"
