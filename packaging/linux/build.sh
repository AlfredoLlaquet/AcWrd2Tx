#!/bin/sh
# Build inside an Ubuntu 24.04 x86-64 environment, then test a clean extraction.
set -eu
test "$(uname -m)" = x86_64
. /etc/os-release
test "$ID-$VERSION_ID" = ubuntu-24.04
rustc -Vv
cargo test --locked --offline
cargo build --release --locked --offline
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
name=acwrd2tx-0.0.2-Ubuntu-24.04-x86_64
mkdir -p dist "$work/extracted"
sh packaging/stage.sh "$work/$name"
tar --sort=name --mtime="@$(git log -1 --format=%ct)" --owner=0 --group=0 --numeric-owner \
    -C "$work" -czf "dist/$name.tar.gz" "$name"
tar -C "$work/extracted" -xzf "dist/$name.tar.gz"
sh tests/installed.sh "$work/extracted/$name"
