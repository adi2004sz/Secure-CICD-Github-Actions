/* Scanner fixture: unsafe C for the Semgrep job. Do not use. */
#include <stdio.h>
#include <string.h>

int main(int argc, char **argv) {
    char name[8];
    gets(name);
    if (argc > 1)
        strcpy(name, argv[1]);
    puts(name);
    return 0;
}
