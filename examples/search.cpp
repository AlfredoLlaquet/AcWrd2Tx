// Look for a UTF-8 byte sequence, preserving case, accents and character order.
#include <acwrd2tx.h>
#include <fstream>
#include <iostream>
#include <memory>
#include <string_view>
#include <vector>

int main(int argc, char **argv) {
    if (argc != 3 || !*argv[2]) {
        std::cerr << "Usage: search DOCUMENT UTF8_WORD\n";
        return 2;
    }
    std::ifstream input(argv[1], std::ios::binary | std::ios::ate);
    const auto size = input.tellg();
    if (size < 0 || size > 64 * 1024 * 1024) {
        std::cerr << "Cannot open the document or it exceeds 64 MiB.\n";
        return 2;
    }
    std::vector<uint8_t> bytes(static_cast<size_t>(size));
    input.seekg(0);
    if (!input.read(reinterpret_cast<char *>(bytes.data()), size)) {
        std::cerr << "Could not read the entire document.\n";
        return 2;
    }
    acwrd2tx_result *raw = nullptr;
    const int status = acwrd2tx_extract(bytes.data(), bytes.size(), nullptr, &raw);
    std::unique_ptr<acwrd2tx_result, decltype(&acwrd2tx_free)> result(raw, acwrd2tx_free);
    if (!result) return 2;
    if (acwrd2tx_message_size(raw)) {
        std::cerr.write(reinterpret_cast<const char *>(acwrd2tx_message(raw)),
                        acwrd2tx_message_size(raw)) << '\n';
    }
    if (status > ACWRD2TX_WARNING) return 2;
    const std::string_view text(reinterpret_cast<const char *>(acwrd2tx_text(raw)),
                                acwrd2tx_text_size(raw));
    const auto offset = text.find(argv[2]);
    if (offset == std::string_view::npos) {
        std::cout << "No match.\n";
        return 1;
    }
    std::cout << "Found at byte " << offset << ".\n";
    return 0;
}
