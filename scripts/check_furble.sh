#!/bin/sh
set -eu
cd "${1:?pass path to MaxRink/furble checkout}"
tmpdir=$(mktemp -d)
trap 'rm -rf "$tmpdir"' EXIT
for pair in CameraListProtocol:camera_list_protocol FujifilmProtocol:fujifilm_protocol AdvertisementProtocol:sony_advertisement; do
  module=${pair%:*}
  fixture=${pair#*:}
  "${CXX:-c++}" -std=c++17 -Wall -Wextra -Ilib/furble "lib/furble/protocol/$module.cpp" "tests/host/${fixture}_test.cpp" -o "$tmpdir/$fixture"
  "$tmpdir/$fixture"
  echo "PASS: $module / $fixture"
done
