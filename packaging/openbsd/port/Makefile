COMMENT =		extract plain text from legacy Microsoft Word files
DISTNAME =		acwrd2tx-0.0.2
SHARED_LIBS =		acwrd2tx 0.0
CATEGORIES =		textproc
HOMEPAGE =		https://github.com/AlfredoLlaquet/AcWrd2Tx

# BSD 2-Clause
PERMIT_PACKAGE =	Yes

# The build script supplies an archive of the exact source under test.
FETCH_MANUALLY =	"Run packaging/openbsd/build.sh from the AcWrd2Tx source tree."
MODULES =		lang/rust
WANTLIB =		${MODRUST_WANTLIB}

# AcWrd2Tx has no external crates. Retain the overflow checks in Cargo.toml.
MAKE_ENV +=		CARGO_HOME=${WRKDIR}/cargo-home \
			CARGO_BUILD_JOBS=2 CARGO_NET_OFFLINE=true
CARGO =			cd ${WRKSRC} && ${SETENV} ${MAKE_ENV} ${LOCALBASE}/bin/cargo
RELEASE =		${WRKSRC}/target/release
DOCUMENTATION =		${PREFIX}/share/doc/acwrd2tx

do-build:
	${CARGO} build --frozen --release

do-test:
	${CARGO} test --frozen --release

do-install:
	${INSTALL_PROGRAM} ${RELEASE}/acwrd2tx ${PREFIX}/bin/
	${INSTALL_DATA} ${WRKSRC}/include/acwrd2tx.h ${PREFIX}/include/
	${INSTALL_DATA} ${RELEASE}/libacwrd2tx.a ${PREFIX}/lib/
	${INSTALL_PROGRAM} ${RELEASE}/libacwrd2tx.so \
		${PREFIX}/lib/libacwrd2tx.so.${LIBacwrd2tx_VERSION}
	${INSTALL_DATA_DIR} ${DOCUMENTATION}/examples ${DOCUMENTATION}/docs
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${WRKSRC}/README.md \
		${WRKSRC}/bsd-first.svg ${DOCUMENTATION}/
	${INSTALL_DATA} ${WRKSRC}/examples/search.cpp ${DOCUMENTATION}/examples/
	${INSTALL_DATA} ${WRKSRC}/docs/*.md ${DOCUMENTATION}/docs/

.include <bsd.port.mk>
