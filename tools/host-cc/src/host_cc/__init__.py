"""Run `zig cc` behind the cc/gcc/clang names that host tooling looks up on PATH."""

import platform
import subprocess
import sys

_ARCH = {"amd64": "x86_64", "arm64": "aarch64"}
# Raylib Lite 0.1.1 Host sources use dense one-line statements that clang (unlike
# GCC) rejects under -Werror as misleading indentation; the tool cache is
# checksum-pinned, so the toolchain default is relaxed here instead.
_DIAGNOSTICS = "-Wno-misleading-indentation"


def main() -> None:
    # The windows-gnu target uses zig's bundled mingw-w64 libc, so builds do not
    # depend on an MSVC/Windows SDK checkout being present or initialised.
    machine = platform.machine().lower()
    target = f"{_ARCH.get(machine, machine)}-windows-gnu"
    # Diagnostics are order-sensitive: the flag must follow the caller's -Wall.
    # shortcut: Windows-only shim; on other hosts drop host-cc and use the system cc.
    raise SystemExit(
        subprocess.call(
            [sys.executable, "-m", "ziglang", "cc", "-target", target,
             *sys.argv[1:], _DIAGNOSTICS]
        )
    )


if __name__ == "__main__":
    main()
