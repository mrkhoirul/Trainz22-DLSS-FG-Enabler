#!/bin/sh
set -eu
${CC:-x86_64-w64-mingw32-gcc} -std=c11 -Wall -Wextra -Werror -Os -shared -nostdlib -fno-builtin -Wl,--no-insert-timestamp,--entry,DllMain,--dynamicbase,--nxcompat,--high-entropy-va -s -o TRS22Owner.dll TRS22Owner.c -luser32 -lkernel32
