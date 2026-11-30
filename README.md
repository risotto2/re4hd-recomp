# Resident Evil 4 HD for Windows x64

This project statically recompiles the Xbox 360 edition of Resident Evil 4 HD from a local disc dump. ReXGlue translates the PowerPC executable into C++. Clang builds a native Windows executable, and the ReXGlue runtime supplies the console services and graphics drivers.

**Current status.** New Game reached a controllable Leon on both Direct3D 12 and Vulkan in local keyboard tests. Both showed stretched terrain edges along the opening forest path. On Vulkan, Leon completed the first fight, then the game stopped responding near the stairs in the house. Typewriter saves and loading a gameplay slot remain unverified. See [the investigation log](docs/findings.md) for the test conditions.

## Build and run

Use 64-bit Windows, Python 3.11 or newer, Visual Studio 2022 Build Tools with Desktop development with C++ and its CMake/Ninja tools, and LLVM Clang on PATH. The reference build used Clang 20.1.8, CMake 3.31.6, MSVC 14.44 headers and Windows SDK 10.0.26100.0. Run these commands from the repository root.

~~~powershell
py tools/prepare.py "D:\Dumps\Your RE4 disc.iso"
.\tools\build.cmd
.\tools\run.cmd
~~~

Preparation compares your disc with [the supported revision](revision.json), downloads the SHA-256-pinned Windows ReXGlue SDK, and verifies all extracted files. Re-running the command checks an existing extraction. If you intentionally edit assets, preserve them in a separate directory before preparing a fresh copy.

The executable, required DLLs and linker map land in `out/build/win-amd64/`. The launcher supplies the asset path and forwards extra runtime options. The default driver on Windows is Direct3D 12. For keyboard input, use the command below. Enter maps to Start, Space to A, Backspace to B, and WASD to the left stick.

~~~powershell
.\tools\run.cmd --hid.mnk_mode=true --hid.mnk_mouse=false
~~~

At PRESS START, hold Enter briefly, then release it. The input test used about a third of a second. To try New Game without saving, acknowledge the storage warning with Space, choose No with S, and confirm with Space. Select New Game and accept the offline leaderboard notice.

The repository contains build inputs, tools and investigation notes. Each contributor supplies their own disc image. Start with [AGENTS.md](AGENTS.md) for testing and review. The project uses [ReXGlue v0.12.0](https://github.com/rexglue/rexglue-sdk/releases/tag/v0.12.0). Original project files use the [BSD 3-Clause license](LICENSE). The SDK templates retain the [upstream notice](docs/LICENSE-ReXGlue.txt).
