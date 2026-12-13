#ifndef ACWRD2TX_H
#define ACWRD2TX_H
#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#define ACWRD2TX_VERSION "0.0.1"

enum acwrd2tx_status {
    ACWRD2TX_OK = 0,
    ACWRD2TX_WARNING = 1,
    ACWRD2TX_INVALID_ARGUMENT = 2,
    ACWRD2TX_UNSUPPORTED = 3,
    ACWRD2TX_MALFORMED = 4,
    ACWRD2TX_ENCRYPTED = 5,
    ACWRD2TX_LIMIT = 6,
    ACWRD2TX_CANCELLED = 7,
    ACWRD2TX_INTERNAL = 8
};

/* Return zero to continue or any other value to cancel. A callback runs on
   the calling thread. It may wait for a resume signal, but must return
   normally, leave input bytes alone and never throw across this boundary. */
typedef int (*acwrd2tx_cancel_fn)(void *context);

typedef struct acwrd2tx_options {
    size_t max_input_bytes;
    size_t max_output_bytes;
    size_t max_allocation_bytes;
    size_t max_work;
    acwrd2tx_cancel_fn cancelled;
    void *context;
} acwrd2tx_options;

typedef struct acwrd2tx_result acwrd2tx_result;

/* Pass NULL for default options. Otherwise start with a zeroed structure.
   A zero limit selects its default. Larger limits cannot raise the defaults.
   The caller keeps data and options readable and unchanged until return.
   data may be NULL only if size is zero. out must point to separate writable
   storage. The library stores a fresh result in *out, including on errors,
   unless it cannot produce one. Always free *out, even after an error.
   No pointer supplied by the caller is retained. Calls may run concurrently. */
int acwrd2tx_extract(const uint8_t *data, size_t size,
                     const acwrd2tx_options *options, acwrd2tx_result **out);

/* Text and diagnostics are separate UTF-8 byte spans, without terminating
   zeros. Each length is measured in bytes. Use the text only after OK or
   WARNING. Each diagnostic occupies one line. The format is a static,
   zero-terminated ASCII description when extraction succeeded.
   NULL results return NULL pointers and zero lengths. All borrowed data
   remains valid until acwrd2tx_free. Never modify or free borrowed data. */
const uint8_t *acwrd2tx_text(const acwrd2tx_result *result);
size_t acwrd2tx_text_size(const acwrd2tx_result *result);
const uint8_t *acwrd2tx_message(const acwrd2tx_result *result);
size_t acwrd2tx_message_size(const acwrd2tx_result *result);
const char *acwrd2tx_format(const acwrd2tx_result *result);

/* Free a result exactly once, with the same library that allocated it.
   Passing NULL is safe. Finish all reads before freeing the result. */
void acwrd2tx_free(acwrd2tx_result *result);

#ifdef __cplusplus
}
#endif
#endif
