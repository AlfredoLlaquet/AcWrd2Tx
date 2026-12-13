#!/bin/sh
# Run only on an isolated Apple silicon test machine. This installs the package.
set -eu
test "$(uname -m)" = arm64
sw_vers
rustc -Vv
export MACOSX_DEPLOYMENT_TARGET=15.0
cargo test --offline --locked
cargo build --offline --locked --release
work=$(mktemp -d)
mount="$work/volume"
attached=no
cleanup() {
    if [ "$attached" = yes ]; then hdiutil detach "$mount" || return 1; fi
    rm -rf "$work"
}
trap cleanup EXIT
mkdir -p dist "$work/image" "$mount"
name=acwrd2tx-0.0.1-macOS-15-arm64
sh packaging/stage.sh "$work/root/usr/local"
pkgbuild --root "$work/root" --identifier org.thecrumbs.acwrd2tx \
    --version 0.0.1 --install-location / --ownership recommended "$work/image/$name.pkg"
hdiutil create -quiet -volname 'AcWrd2Tx 0.0.1' -srcfolder "$work/image" \
    -format UDZO -fs HFS+ "dist/$name.dmg"
hdiutil verify "dist/$name.dmg"
hdiutil attach -nobrowse -readonly -mountpoint "$mount" "dist/$name.dmg"
attached=yes
sudo installer -pkg "$mount/$name.pkg" -target /
pkgutil --pkg-info org.thecrumbs.acwrd2tx
sh tests/installed.sh /usr/local
hdiutil detach "$mount"
attached=no
