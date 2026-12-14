/* Compile against the installed header. The caller owns all input bytes. */
#include <acwrd2tx.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define CHECK(condition) do { if (!(condition)) { \
    fprintf(stderr, "Consumer check failed on line %d.\n", __LINE__); return 1; \
} } while (0)

static int cancel(void *calls) {
    ++*(int *)calls;
    return 1;
}

int main(int argc, char **argv) {
    unsigned char data[16384], expected[1024];
    acwrd2tx_result *result = NULL;
    acwrd2tx_options options = {0};
    int calls = 0;
    CHECK(argc == 3 || argc == 4);
    const int warning = argc == 4;
    const char *format = warning ? argv[3] : "Word 97-2003";
    FILE *input = fopen(argv[1], "rb");
    FILE *text = fopen(argv[2], "rb");
    CHECK(input && text);
    size_t size = fread(data, 1, sizeof data, input);
    size_t length = fread(expected, 1, sizeof expected, text);
    CHECK(size && length && feof(input) && feof(text));
    CHECK(!fclose(input) && !fclose(text));
    CHECK(acwrd2tx_extract(data, size, NULL, &result) ==
          (warning ? ACWRD2TX_WARNING : ACWRD2TX_OK));
    CHECK(result && acwrd2tx_text_size(result) == length);
    CHECK(memcmp(acwrd2tx_text(result), expected, length) == 0);
    CHECK((acwrd2tx_message_size(result) != 0) == warning);
    CHECK(strcmp(acwrd2tx_format(result), format) == 0);
    acwrd2tx_free(result);
    options.max_output_bytes = length - 1;
    CHECK(acwrd2tx_extract(data, size, &options, &result) == ACWRD2TX_LIMIT);
    CHECK(result && acwrd2tx_text_size(result) == 0 && acwrd2tx_message_size(result));
    CHECK(acwrd2tx_message(result) && !acwrd2tx_format(result));
    acwrd2tx_free(result);
    options.max_output_bytes = 0;
    options.cancelled = cancel;
    options.context = &calls;
    CHECK(acwrd2tx_extract(data, size, &options, &result) == ACWRD2TX_CANCELLED);
    CHECK(calls == 1 && acwrd2tx_text_size(result) == 0);
    acwrd2tx_free(result);
    CHECK(acwrd2tx_extract(NULL, 1, NULL, &result) == ACWRD2TX_INVALID_ARGUMENT);
    acwrd2tx_free(result);
    CHECK(acwrd2tx_extract(NULL, 0, NULL, &result) == ACWRD2TX_UNSUPPORTED);
    acwrd2tx_free(result);
    CHECK(acwrd2tx_extract(data, size, NULL, NULL) == ACWRD2TX_INVALID_ARGUMENT);
    acwrd2tx_free(NULL);
    CHECK(!acwrd2tx_text(NULL) && !acwrd2tx_text_size(NULL));
    CHECK(!acwrd2tx_message(NULL) && !acwrd2tx_message_size(NULL));
    CHECK(!acwrd2tx_format(NULL));
    puts("The installed C interface returned the expected text and status codes.");
    return 0;
}
