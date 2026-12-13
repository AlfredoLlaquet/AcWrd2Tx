# Build the OpenBSD 8.0 package

AcWrd2Tx uses OpenBSD’s own ports framework to compile, test, package and install the library. All OpenBSD packaging choices stay here. The same Rust sources and C header serve FreeBSD and the other platforms.

Use a fresh OpenBSD 8.0 amd64 virtual machine with the compiler and X11 file sets, a working package mirror and room for Rust and its dependencies. The ports framework requires X11 even though AcWrd2Tx has no graphical interface. The script installs build tools and the finished package in the guest. It leaves the system ports tree alone.

From the root of a clean checkout, run the following command as root.

```sh
sh packaging/openbsd/build.sh
```

The script performs these steps.

1. Install the OpenBSD Rust and Python 3 packages. Rust includes Cargo. Python prepares an example document for the consumer tests. Neither package is needed to run AcWrd2Tx.
2. Download the [OpenBSD 8.0 ports archive and signed checksum list](https://cdn.openbsd.org/pub/OpenBSD/8.0/). Verify the archive with `signify` and the release key supplied by OpenBSD. Extract the framework and the modules needed to resolve Rust into a private ports tree under `/home`.
3. Place the [local port](port/Makefile) under `mystuff/textproc/acwrd2tx`. Copy the [description](port/pkg/DESCR) and [packing list](port/pkg/PLIST), then append the documentation page names from this checkout. Assemble the project sources from the checkout so the build can precede publication of the release tag. The source archive excludes previous builds.
4. Run `make makesum` and `make checksum` to record and check the local archive. These checks cover the copy entering the port. The checkout determines which code the package contains. Run `make test` with Cargo’s lock file frozen and network access disabled for Cargo. Run `make package` and `make install` using [bsd.port.mk](https://man.openbsd.org/bsd.port.mk).
5. List the installed files and run [the consumer tests](../../tests/installed.sh) against `/usr/local`. They compare the command’s output to known text, link C programs to both libraries and search multilingual text from C++. On success, copy the exact package bytes into `dist/acwrd2tx-0.0.1-OpenBSD-8.0-amd64.tgz` and print their SHA-256 digest. The temporary ports tree is removed on exit.

## Install the distribution

OpenBSD did not sign this project’s local package. Before installing, compare the digest from the first command with the matching entry in the release checksum list. Stop if they differ.

```sh
sha256 -q acwrd2tx-0.0.1-OpenBSD-8.0-amd64.tgz
```

In a new directory containing only the verified download, restore the native filename and install that local package. The unsigned package option applies to this invocation of [pkg_add](https://man.openbsd.org/pkg_add).

```sh
mv acwrd2tx-0.0.1-OpenBSD-8.0-amd64.tgz acwrd2tx-0.0.1.tgz
doas pkg_add -D unsigned ./acwrd2tx-0.0.1.tgz
pkg_info -L acwrd2tx
/usr/local/bin/acwrd2tx --version
```

The header is `/usr/local/include/acwrd2tx.h`. The library files are `/usr/local/lib/libacwrd2tx.so.0.0` and `/usr/local/lib/libacwrd2tx.a`. The C++ example and documentation are in `/usr/local/share/doc/acwrd2tx/`. To uninstall the package, run `doas pkg_delete acwrd2tx`.
