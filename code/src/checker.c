#include <float.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "bounds.h"

_Static_assert(FLT_RADIX == 2 && FLT_MANT_DIG == 24 && FLT_MAX_EXP == 128,
               "This checker requires binary32 float arithmetic");

void entry(const float input[1][8], float output[1][4]);

static int violates(float score3, float score0) {
    return score3 <= score0;
}

int main(int argc, char **argv) {
    if (argc == 2 && strcmp(argv[1], "--bounds") == 0) {
        for (int i = 0; i < 8; ++i)
            printf("%.9g %.9g\n", bounds[i][0], bounds[i][1]);
        return 0;
    }
    if (argc == 2 && strcmp(argv[1], "--comparison-tests") == 0) {
        const float scores[] = {2, 1, 0};
        const int expected[] = {0, 1, 1};
        for (int i = 0; i < 3; ++i) {
            int result = violates(scores[i], 1);
            printf("Comparison test: score3=%g score0=1 violation=%d\n", scores[i], result);
            if (result != expected[i]) return 1;
        }
        return 0;
    }
    /* The explicit marker keeps candidate text separate from CLI options. */
    if (argc > 1 && strcmp(argv[1], "--") == 0) {
        ++argv;
        --argc;
    }
    if (argc != 9) {
        puts("{\"verdict\":\"invalid\",\"reason\":\"expected eight numbers\"}");
        return 2;
    }
    float input[1][8], output[1][4];
    for (int i = 0; i < 8; ++i) {
        char *end;
        float x = strtof(argv[i+1], &end);
        if (end == argv[i+1] || *end || !isfinite(x) ||
            x < bounds[i][0] || x > bounds[i][1]) {
            printf("{\"verdict\":\"invalid\",\"index\":%d}\n", i);
            return 2;
        }
        input[0][i] = x;
    }
    entry(input, output);
    printf("{\"input\":[");
    for (int i = 0; i < 8; ++i)
        printf("%s%.9g", i ? "," : "", input[0][i]);
    printf("],\"output0\":%.9g,\"output3\":%.9g,\"verdict\":\"%s\"}\n",
           output[0][0], output[0][3],
           violates(output[0][3], output[0][0]) ? "violation" : "holds");
    return 0;
}
