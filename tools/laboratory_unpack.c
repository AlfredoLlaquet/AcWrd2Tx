/* Decompress a single verified Microsoft KWAJ sample into a private directory.
 * The caller supplies both names. Never take a path from the archive itself.
 */
#include <mspack.h>

int main(int count, char **arguments) {
    int result;
    MSPACK_SYS_SELFTEST(result);
    if (result != MSPACK_ERR_OK || count != 3) {
        return 1;
    }

    struct mskwaj_decompressor *reader = mspack_create_kwaj_decompressor(NULL);
    if (!reader) {
        return 2;
    }
    result = reader->decompress(reader, arguments[1], arguments[2]);
    mspack_destroy_kwaj_decompressor(reader);
    return result;
}
