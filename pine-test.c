/**
 * @file        pine-test.c
 * @brief       Command-line test driver for the pine-ini library (C89).
 *
 * Supports two actions:
 * - validate : Parses the INI text and prints the error code (0 = success).
 * - get      : Retrieves a key from a section, printing the value or default.
 *
 * Usage:
 *   pine-test "<ini text>" -a validate
 *   pine-test "<ini text>" -a get -s <section> -k <key> -d <default>
 *
 * Exit codes:
 *   0 - Normal operation (result printed to stdout).
 *   1 - Invalid arguments or internal error.
 *
 * @author      pine89
 */

#include <stdio.h>
#include <string.h>
#include "pine-ini.h"

/**
 * @brief  Prints usage instructions to stderr.
 * @param  prog  The program name (argv[0]).
 */
static void print_usage(const char* prog) {
    fprintf(stderr, "Usage:\n");
    fprintf(stderr, "  %s \"<ini text>\" -a validate\n", prog);
    fprintf(stderr, "  %s \"<ini text>\" -a get -s <section> -k <key> -d <default>\n", prog);
    fprintf(stderr, "\n");
    fprintf(stderr, "Actions:\n");
    fprintf(stderr, "  validate   Parse INI, print error code (0 = success).\n");
    fprintf(stderr, "  get        Get key value from section, print value or default.\n");
    fprintf(stderr, "\n");
    fprintf(stderr, "Options:\n");
    fprintf(stderr, "  -a <action>   Action to perform (required).\n");
    fprintf(stderr, "  -s <section>  Section name for get (default: _default).\n");
    fprintf(stderr, "  -k <key>      Key name for get (required for get action).\n");
    fprintf(stderr, "  -d <default>  Default value if key not found (default: empty).\n");
}

/**
 * @brief  Entry point. Parses CLI arguments and dispatches actions.
 * @param  argc  Argument count.
 * @param  argv  Argument vector.
 * @return 0 for normal execution, 1 for invocation errors.
 */
int main(int argc, char* argv[]) {
    const char* ini_text       = NULL;
    const char* action         = NULL;
    const char* section        = "_default";
    const char* key            = NULL;
    const char* default_value  = "";
    int i;

    if (argc < 4) {
        print_usage(argv[0]);
        return 1;
    }

    ini_text = argv[1];

    for (i = 2; i < argc; i++) {
        if (strcmp(argv[i], "-a") == 0 && i + 1 < argc) {
            action = argv[++i];
        } else if (strcmp(argv[i], "-s") == 0 && i + 1 < argc) {
            section = argv[++i];
        } else if (strcmp(argv[i], "-k") == 0 && i + 1 < argc) {
            key = argv[++i];
        } else if (strcmp(argv[i], "-d") == 0 && i + 1 < argc) {
            default_value = argv[++i];
        } else {
            fprintf(stderr, "Error: unknown option '%s'\n", argv[i]);
            print_usage(argv[0]);
            return 1;
        }
    }

    if (action == NULL) {
        fprintf(stderr, "Error: -a <action> is required\n");
        print_usage(argv[0]);
        return 1;
    }

    /* --------------------------------------------------------------------- */
    /*  validate action                                                      */
    /* --------------------------------------------------------------------- */
    if (strcmp(action, "validate") == 0) {
        PineIniError error;
        PineIniFile* ini;

        ini = PineIni_Parse(ini_text, &error);
        if (ini == NULL) {
            printf("%d\n", error.iErrorCode);
            return 0;
        }
        PineIni_Destroy(ini);
        printf("0\n");
        return 0;
    }

    /* --------------------------------------------------------------------- */
    /*  get action                                                           */
    /* --------------------------------------------------------------------- */
    else if (strcmp(action, "get") == 0) {
        PineIniError error;
        PineIniFile* ini;
        const char* value;

        if (key == NULL) {
            fprintf(stderr, "Error: -k <key> is required for 'get' action\n");
            print_usage(argv[0]);
            return 1;
        }

        ini = PineIni_Parse(ini_text, &error);
        if (ini == NULL) {
            printf("%s\n", default_value);
            return 0;
        }

        value = PineIni_GetString(ini, section, key, default_value);
        printf("%s\n", value);
        PineIni_Destroy(ini);
        return 0;
    }

    /* --------------------------------------------------------------------- */
    /*  unknown action                                                       */
    /* --------------------------------------------------------------------- */
    else {
        fprintf(stderr, "Error: unknown action '%s'\n", action);
        print_usage(argv[0]);
        return 1;
    }
}
