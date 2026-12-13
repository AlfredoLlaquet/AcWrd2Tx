#!/bin/sh
# Copy the Unix distribution into a separate directory before packaging.
set -eu
prefix=${1:?Supply a destination directory.}
docs="$prefix/share/doc/acwrd2tx"
mkdir -p "$prefix/bin" "$prefix/lib" "$prefix/include" "$docs/examples"
install -m 755 target/release/acwrd2tx "$prefix/bin/"
install -m 644 target/release/libacwrd2tx.a "$prefix/lib/"
case $(uname -s) in
    Darwin)
        install -m 755 target/release/libacwrd2tx.dylib "$prefix/lib/"
        install_name_tool -id /usr/local/lib/libacwrd2tx.dylib "$prefix/lib/libacwrd2tx.dylib"
        codesign -f -s - "$prefix/lib/libacwrd2tx.dylib"
        ;;
    *) install -m 755 target/release/libacwrd2tx.so "$prefix/lib/" ;;
esac
install -m 644 include/acwrd2tx.h "$prefix/include/"
install -m 644 LICENSE "$docs/"
install -m 644 examples/search.cpp "$docs/examples/"
install -m 644 README.md bsd-first.svg "$docs/"
for page in docs/*.md; do
    test -f "$page" || continue
    mkdir -p "$docs/docs"
    install -m 644 "$page" "$docs/docs/"
done
