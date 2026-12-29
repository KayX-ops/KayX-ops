#!/usr/bin/env bash
# Isolated Linux PPPoE discovery. Does not exchange account credentials.
set -euo pipefail
cd "$(dirname "$0")"
source ../netlab.sh
nodes ac cpe
cable ac access0 cpe eth0
ns ac ip link set access0 up
ns cpe ip link set eth0 up
ip netns exec "mk-$$-ac" pppoe-server -F -I access0 -C Pretoria -S metro -L 10.88.0.1 -R 10.88.0.10 -N 10 >"$tmp/ac.log" 2>&1 &
sleep 1
ns cpe pppoe-discovery -I eth0 -S metro >"$tmp/offer" 2>&1 || { cat "$tmp/"{ac.log,offer}; exit 1; }
cat "$tmp/offer"
grep -q 'Pretoria' "$tmp/offer"
grep -q 'metro' "$tmp/offer"
echo 'PASS PPPoE access concentrator discovery'
