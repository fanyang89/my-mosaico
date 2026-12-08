# Workspace toolchain (local, uv-managed)

The root `pyproject.toml` and this directory hold a uv-managed toolchain for
developing in this workspace on a host without a system Python or C compiler.
They belong to this checkout, not to the upstream ESP-Mosaico repositories.

## What is managed

- `pyproject.toml`, `uv.lock`, `.python-version`: a uv-managed CPython 3.12 and
  the Python packages `mosaico.py` needs on the host, Pillow and numpy.
- `host-cc/`: a small package that puts `cc`, `gcc` and `clang` on PATH. Each one
  runs `zig cc` from the `ziglang` wheel for the `x86_64-windows-gnu` target, so
  the Raylib Lite Host simulator and the project tests build without MSVC or a
  MinGW installation.
- `.venv/` is created by `uv sync` and kept out of Git through
  `.git/info/exclude`.

## Use

```sh
uv sync                                   # once, and after dependency changes
uv run python mosaico.py doctor
uv run python mosaico.py game sim --project projects/snake --port 18460
uv run python -m unittest discover -s projects/snake/tests
```

`uv run` puts `.venv\Scripts` first on PATH, which is where `cc` resolves. The
preview's default port 8460 is inside a Windows excluded port range on this
machine, so pass `--port`. unittest cannot descend into a project's `tests/`
directory from the workspace root, so name that directory in `-s`.

`projects/herta` (the desktop pet) follows the same commands. Its Host preview
takes `GAME_SIM_TIME=HH:MM` in the environment to show any hour of the day:

```powershell
$env:GAME_SIM_TIME = '20:30'
uv run python mosaico.py game sim --project projects/herta --headless --frames 120
```

## ESP-IDF

Firmware builds need the workspace's pinned ESP-IDF, selected by `IDF_PATH`:

```powershell
$env:IDF_PATH = 'C:\esp\esp-idf-7b9cc1ac'
uv run python mosaico.py game build --project projects/snake --target iris
# Install from the game directory, with the bundle path printed by the build:
cd projects\snake
uv run python ../../mosaico.py iris system-update --bundle <absolute-path.irisfw>
```

The checkout at `C:\esp\esp-idf-7b9cc1ac` is commit `7b9cc1ac` of
`git.espressif.com.cn/espressif/esp-idf` with all submodules, and its tools and
Python environment live in the default `%USERPROFILE%\.espressif`. It was
installed with `.\install.ps1 esp32s31` and `IDF_GITHUB_ASSETS` set to
`dl.espressif.cn/github_assets`.

Windows long paths must stay enabled on this machine. Without them, the
Raylib Lite Engine's example paths in `managed_components` and the toolchain's
ESP32-S31 C++ headers exceed the 260-character limit, and builds fail with
misleading "No such file" errors.

- Games with atlases run the Engine's asset packer inside the ESP-IDF Python
  environment during a firmware build, so that environment needs Pillow too
  (`%USERPROFILE%\.espressif\python_env\idf6.2_py3.12_env\Scripts\pip install
  pillow`, with the PyPI mirror). Without it the build fails in CMake at
  `raylib_lite_native_assets.cmake`.
- The game projects' pre-commit hooks are not part of this toolchain. Run them
  ad hoc without touching `pyproject.toml`, for example from `projects/herta`:
  `git add .`, then `uvx --from pre-commit==3.5.0 pre-commit run --all-files`.
  On Windows mark scripts with a shebang explicitly:
  `git add --chmod=+x assets_src/generate_pet.py assets_src/prepare_font.py`.

## Notes

- The `cc` shims append `-Wno-misleading-indentation`. The pinned Raylib Lite
  0.1.1 Host sources trip clang's stricter check under `-Werror`, and the tool
  cache is checksum-pinned; application sources stay clean under the full set.
- ESP-IDF itself needs no host compiler: CMake and Ninja come with its tools.
