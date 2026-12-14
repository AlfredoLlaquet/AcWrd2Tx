#!/bin/sh
# Use a clean OpenBSD 8.0 amd64 build guest. Leave /usr/ports untouched.
set -eu
umask 022
export PATH=/usr/local/bin:/usr/local/sbin:/bin:/sbin:/usr/bin:/usr/sbin
if [ "$(uname -srm)" != "OpenBSD 8.0 amd64" ] || [ "$(id -u)" != 0 ]; then
    echo "Run the package build as root on OpenBSD 8.0 amd64." >&2
    exit 1
fi
test -f Cargo.lock
test -f packaging/openbsd/port/Makefile
test -f tests/installed.sh
if [ ! -f /usr/X11R6/man/mandoc.db ]; then
    echo "The OpenBSD ports framework requires the X11 file sets. Use a full installation." >&2
    exit 1
fi
if pkg_info -e acwrd2tx >/dev/null 2>&1; then
    echo "AcWrd2Tx is already installed. Use a fresh guest to test installation." >&2
    exit 1
fi

echo "Installing the compiler and test prerequisites from OpenBSD packages."
pkg_add -I rust python%3
rustc -Vv
python3 --version

work=$(mktemp -d /home/acwrd2tx.XXXXXXXXXX)
chmod 755 "$work"
trap 'rm -rf "$work"' EXIT
echo "Verifying the OpenBSD 8.0 ports tree."
export PORTSDIR="$work/ports"
(
    cd "$work"
    mirror=https://cdn.openbsd.org/pub/OpenBSD/8.0
    ftp -o SHA256.sig "$mirror/SHA256.sig"
    ftp -o ports.tar.gz "$mirror/ports.tar.gz"
    signify -C -p /etc/signify/openbsd-80-base.pub -x SHA256.sig ports.tar.gz
    # Extract the framework and modules read when resolving lang/rust.
    # The binary compiler is already installed. No other ports need building.
    tar -xzf ports.tar.gz ports/infrastructure ports/lang/rust \
        ports/lang/python ports/lang/clang ports/devel/cargo
)
port="$PORTSDIR/mystuff/textproc/acwrd2tx"
mkdir -p "$port" "$PORTSDIR/distfiles"
cp -R packaging/openbsd/port/Makefile packaging/openbsd/port/pkg "$port/"
name=acwrd2tx-0.0.2
mkdir "$work/$name"
cp -R Cargo.toml Cargo.lock src tests include examples docs LICENSE README.md \
    bsd-first.svg "$work/$name/"
for page in docs/*.md; do
    test -f "$page"
    printf 'share/doc/acwrd2tx/%s\n' "$page" >> "$port/pkg/PLIST"
done
(cd "$work" && tar -czf "$PORTSDIR/distfiles/$name.tar.gz" "$name")

echo "Building, testing and packaging the local textproc/acwrd2tx port."
(
    cd "$port"
    make makesum
    make checksum
    make test
    make package
)
package="$PORTSDIR/packages/amd64/all/$name.tgz"
test -s "$package"
echo "Installing the package and testing its command-line and library interfaces."
(cd "$port" && make install)
pkg_info -L "$name"
# The consumer tests run executables. OpenBSD normally mounts /tmp with noexec.
TMPDIR="$work" sh tests/installed.sh /usr/local
mkdir -p dist
asset="dist/$name-OpenBSD-8.0-amd64.tgz"
cp "$package" "$asset"
cmp "$package" "$asset"
sha256 "$asset"
