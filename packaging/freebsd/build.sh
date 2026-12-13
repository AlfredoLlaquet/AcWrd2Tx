#!/bin/sh
# Run from the repository root in a fresh FreeBSD 15.1 amd64 guest as root.
set -eu
test "$(uname -m)" = amd64
if command -v antiword >/dev/null || command -v soffice >/dev/null; then
    echo "Use a fresh FreeBSD guest without Antiword or LibreOffice." >&2
    exit 1
fi
freebsd-version -u | grep '^15\.1-'
rustc -Vv
cargo test --locked --offline
cargo build --locked --offline --release
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
sh packaging/stage.sh "$stage/usr/local"
mkdir -p dist
(cd "$stage/usr/local" && find . -type f | sed 's@^\./@@' | LC_ALL=C sort) > "$stage/plist"
cat > "$stage/manifest" <<'END'
name: acwrd2tx
version: "0.0.1"
origin: textproc/acwrd2tx
comment: "Extract plain text from legacy Microsoft Word files"
desc: "Ancient Word 2 Text provides a command-line utility, C header, and static and shared libraries."
maintainer: "ports@localhost"
www: "https://github.com/AlfredoLlaquet/AcWrd2Tx"
prefix: /usr/local
licenselogic: single
licenses: [BSD2CLAUSE]
categories: [textproc]
END
pkg create -M "$stage/manifest" -p "$stage/plist" -r "$stage" -o "$stage"
package=dist/acwrd2tx-0.0.1-FreeBSD-15.1-amd64.pkg
mv "$stage/acwrd2tx-0.0.1.pkg" "$package"
pkg add "$package"
pkg info -l acwrd2tx
pkg check -s acwrd2tx
sh tests/installed.sh /usr/local
