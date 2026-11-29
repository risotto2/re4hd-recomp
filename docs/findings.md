# Investigation log

## Disc and translation

The source image is 7,838,695,424 bytes. Its GDFX volume descriptor is at byte 0x0FDA0000. The root contains Default.xex and BIO4. ReXGlue counted 4,658 filesystem nodes. Extraction yielded 4,598 files totaling 3,821,337,466 bytes. The tree hash covers the sorted UTF-8 relative paths with forward slashes, each followed by a zero byte and the raw 32-byte SHA-256 of the file. The reference digests are in [revision.json](../revision.json).

The 3,997,696-byte XEX reports title ID 4343081C, media ID 50C2E4F8, version 0.0.0.7 and timestamp 2011-06-24 11:21:51 UTC. The SDK found zero guest DLL modules. Its initial output included 22,646 function declarations. The image starts at 0x82000000 and the code region starts at 0x82110000.

## Windows startup

Tested on 2026-11-29 with ReXGlue v0.12.0 and Clang 20.1.8 on Windows x64, using an NVIDIA GeForce RTX 5050 Laptop GPU.

The first Release executable faulted on a guest read at 0x000001A4. The matching host map placed the fault in guest function 0x825FDFE8. Inspection of its callers identified an image-decoding path that establishes an error recovery context. The function at 0x8288F820 saves registers and the callback at 0x825BF138 calls 0x8288F500 to restore the context. Setting the manifest's setjmp_address and longjmp_address to these CRT routines lets the runtime unwind translated frames correctly. After regenerating and relinking, the game reached GPU submission.

## Rendering

| Configuration | Result |
| --- | --- |
| Direct3D 12, default settings | Repeated PM4_DRAW_INDX failures. The driver reported vertex fetch constant 93 as 00000001 00000000. An early capture was black. A longer run reached the visible title screen. |
| Direct3D 12, invalid fetch constants allowed | The repeated draw rejection disappeared. The game window remained black. |
| Vulkan, invalid fetch constants allowed, keyboard enabled | The runtime logged 1280 by 720 presents and loaded title-related resources. The runtime console rendered over a black game window. |

A later sample at the Direct3D 12 draw-state calculation showed a valid vertex-buffer descriptor in slot 93. The earlier warning describes a transient state. With default graphics settings the foreground game window displayed the Capcom and CRIWARE logos and the title screen. Allow startup to progress through the splash screens before judging a black frame. The SDK also reported a missing diagnostic shader mount and an XMA register warning.

## Reproducibility

A second build started in an empty output tree with no SDK or extracted assets. The preparation script downloaded and verified the SDK, extracted and verified the local disc, generated the translations during the CMake build, and linked the Windows executable. On Windows, an initial SDK directory rename failed with access denied. A bounded retry allowed a clean installation. The source-only Windows CI also exposed a test comparison between short and long paths for the same file. The test now resolves both paths.
