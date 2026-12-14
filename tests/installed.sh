#!/bin/sh
# Exercise the installed files without linking against a Cargo build directory.
set -eu
prefix=${1:?Supply the absolute installation prefix.}
case "$prefix" in /*) ;; *) echo "Use an absolute installation prefix." >&2; exit 1 ;; esac
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
python3 tests/fixture.py "$work"
program="$prefix/bin/acwrd2tx"
python3 tests/portable.py "$program"
python3 tests/historical.py "$program"
"$program" --version | grep -Fx 'acwrd2tx 0.0.2'
"$program" "$work/example.doc" > "$work/actual.txt"
cmp "$work/expected.txt" "$work/actual.txt"
"$program" - < "$work/example.doc" > "$work/pipe.txt"
cmp "$work/expected.txt" "$work/pipe.txt"
case $(uname -s) in
    OpenBSD) set -- -lpthread -lc++abi -lm ;;
    FreeBSD) set -- -lpthread -lm -lutil -lkvm -lexecinfo -lrt -lprocstat ;;
    Darwin) set -- -framework Security -framework CoreFoundation -liconv -lresolv ;;
    *) set -- -lpthread -lm -ldl -lrt -lutil ;;
esac
cc -std=c11 -I"$prefix/include" tests/consumer.c -L"$prefix/lib" -Wl,-rpath,"$prefix/lib" -lacwrd2tx -o "$work/shared"
cc -std=c11 -I"$prefix/include" tests/consumer.c "$prefix/lib/libacwrd2tx.a" "$@" -o "$work/static"
c++ -std=c++17 -I"$prefix/include" examples/search.cpp -L"$prefix/lib" -Wl,-rpath,"$prefix/lib" -lacwrd2tx -o "$work/search"
"$work/shared" "$work/example.doc" "$work/expected.txt"
"$work/static" "$work/example.doc" "$work/expected.txt"
for linkage in shared static; do
    "$work/$linkage" "$work/table.doc" "$work/table.txt"
    "$work/$linkage" "$work/large.doc" "$work/large.txt"
    "$work/$linkage" "$work/os2.doc" "$work/os2.txt" 'Word for OS/2'
    "$work/$linkage" "$work/xenix.doc" "$work/xenix.txt" 'Word for SCO Xenix'
    "$work/$linkage" "$work/edited.doc" "$work/edited.txt" 'Early Word for Windows'
done
"$work/search" "$work/table.doc" "$(printf 'Three\t\nNext')" | grep -Fx 'Found at byte 10.'
"$work/search" "$work/edited.doc" 'Hello again.' | grep -Fx 'Found at byte 0.'
"$work/search" "$work/xenix.doc" 'Last.' | grep -Fx 'Found at byte 7.'
status=0
"$work/search" "$work/os2.doc" 'Not part' || status=$?
test "$status" -eq 1
status=0
"$work/search" "$work/edited.doc" 'Removed.' || status=$?
test "$status" -eq 1
for query in 'Café' 'Català' 'España' 'سلام' 'שלום' '東京' '🌎'; do
    "$work/search" "$work/example.doc" "$query"
done
for query in OBSOLETE HYPERLINK; do
    status=0
    "$work/search" "$work/example.doc" "$query" || status=$?
    test "$status" -eq 1
done
