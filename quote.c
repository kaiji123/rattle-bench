#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>

// The HTTP handler bounds both arguments before launching this worker.
static uint64_t quote(uint64_t seats) {
    return seats * (seats >= 10 ? 800 : 1000);
}

int main(int argc, char **argv) {
    if (argc != 3) return 1;
    uint64_t seats = strtoull(argv[1], NULL, 10);
    uint64_t count = strtoull(argv[2], NULL, 10);
    uint64_t total = 0;
    for (uint64_t i = 0; i < count; i++)
        total += quote((seats - 1 + i) % 100 + 1);
    printf("%llu\n", (unsigned long long)total);
}
