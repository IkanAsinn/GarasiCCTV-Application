#!/bin/sh
# Runs while the image is built, in the web root. Copies the files to folders named after their
# contents, so browsers and Cloudflare can keep them for a year and still get every new version.
set -eu
hash() { find "$@" -type f | LC_ALL=C sort | xargs cat | md5sum | cut -c1-8; }

A="assets-$(hash assets)"
cp -r assets "$A"
# Cloudflare caches .bin by default but not .glb
for f in "$A"/3d/*.glb; do mv "$f" "${f%.glb}.bin"; done

mkdir code
cp -r css js code/
sed -i "s|\.\./assets/|../../$A/|g" code/css/site.css
sed -i "s|\([\`']\)assets/|\1$A/|g; s|\.glb'|.bin'|g" code/js/site.js code/js/scene.js
C="code-$(hash code)"
mv code "$C"

sed -i -E "s#(src|href)=\"assets/#\1=\"$A/#g; s#(src|href)=\"(css|js)/#\1=\"$C/\2/#g" index.html
! grep -E '(src|href)="(assets|css|js)/' index.html
