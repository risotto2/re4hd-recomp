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

## Startup thread suspension and title input

On 2026-11-30, a fresh Release build of commit 103e167 used Clang 20.1.8, ReXGlue 0.12.0 and the verified disc and extraction for media ID 50C2E4F8, version 0.0.0.7. To reproduce, launch on Windows x64 with the default Direct3D 12 backend and the keyboard command in the README. Keep the game in the foreground through the splash screens.

On the RTX 5050 Laptop GPU, the baseline initially presented a black window. It advanced through the CRIWARE logo and title artwork during a session that included debugger attaches. During a pause, two distinct thread stacks showed the same game executable return address above the SDK thread-suspension path, both inside Windows NtSuspendThread. Debugger attachment affects timing.

The host hook at guest 0x8258D680 serializes calls that suspend another thread. Self-suspension takes the original path directly so a sleeping caller cannot retain the mutex. With the hook, the same keyboard and graphics settings reached the Capcom logo and the animated PRESS START prompt without a debugger. An automated Enter tap at the prompt yielded no visible menu in that trial. The startup draw warnings occurred on both builds. One comparison establishes the observed result, while the frequency of the stall across launches remains open.

## Start input and New Game

The keyboard test on 2026-11-30 used Windows x64 Release, Clang 20.1.8, ReXGlue 0.12.0 and default Direct3D 12 on the RTX 5050 Laptop GPU. The local diagnostic build used the title code from 71288b9 with the pinned disc and assets. A test helper sent timed key transitions through the SDL window event queue. A probe observed the original controller poll at guest address 0x8258F080 after it returned.

At PRESS START, sending Return down and up together left the screen at the prompt. Player slot 0 never reported the Start bit in that trial. Holding Return for 350 ms produced button mask 0x0010, followed by neutral on release, and opened the storage warning. This reproduces how a brief automated tap can fall between controller polls. The ordinary release executable also reached the storage warning. The held-input comparison used the diagnostic build.

For the offline route, acknowledge the storage warning with Space (A), choose No with S, then confirm with Space. The main menu appears with New Game highlighted. Select it and confirm Yes at the offline leaderboard warning to start the opening sequence.

The opening sequence led to Leon standing on a wooded path, with his handgun and the HUD visible. Holding W for 2.3 seconds moved him toward the house and brought a nearby tree into the foreground. Releasing W returned the stick to neutral. Enter opened the inventory, which showed 10 rounds loaded and 20 spare. A second Enter returned to the forest at the new position. This run covered the first controllable scene on Direct3D 12. Some terrain edges showed stretched textures.

## Vulkan, storage and the first house

On 2026-11-30 the same Windows x64 Release diagnostic build, pinned disc and RTX 5050 Laptop GPU ran with the options below. The runtime selected Vulkan and reported device API version 1.4.357. Both backend tests used default vertex fetch validation.

~~~powershell
.\tools\run.cmd --gpu.driver=vulkan --user_data_root=.local/vk-profile --hid.mnk_mode=true --hid.mnk_mouse=false
~~~

From New Game, holding W for 2.3 seconds moved Leon along the opening path toward the same tree and house seen on Direct3D 12. The stretched edges appeared along the same embankment on both backends. Continuing on Vulkan reached the fireplace cutscene and, on a second launch, the first fight. Leon fired the handgun and could move around the house after the fight.

Selecting a storage device at startup with an empty disposable profile produced the game's save-success message. The profile contained a 1,047,188-byte `savedata.bin` and a 328-byte `game00_en.header`. Restarting with the same profile brought up the storage selection and overwrite warning again. This tested creation of the title's system data. A gameplay slot still needs a typewriter save and a successful load after restarting.

After the fight, walking near the foot of the stairs left Leon stationary with three rounds loaded. The host input helper continued receiving movement and map commands. Returning focus to the game and holding the map key for 750 ms left the same scene on screen. A debugger sample showed guest routine `0x82520CD0` polling for worker completion and a thread waiting for a critical section from callback routine `0x825944C0`. The samples showed different worker threads over time. The cause and reproducibility of the stall remain open.

## First-house thread callbacks and typewriter verification

On 2026-12-01 the ordinary Windows x64 Release build of 0f75b56 reproduced the Vulkan stall with timed keyboard input to the game window. From New Game, finish the encounter by the fireplace, return to the hall and approach the foot of the stairs. Turning and opening the map stopped working. The same build had opened the map earlier in that house.

The matching map and thread stacks placed one worker inside a thread-exit callback under the guest critical section at `0x828EC244`. Another worker was waiting to enter that section from `0x825944C0`. Windows also reported a suspended worker. The translated entry routine at `0x82521B80` sets the word polled by `0x82520CD0` **before** calling the worker body. This corrects the earlier interpretation of that word. The caller was waiting for worker startup.

The host now uses the existing cross-thread suspension mutex around the original callback dispatcher at `0x825944C0`. This lets the guest finish its callbacks and release the critical section before another thread can suspend it through `0x8258D680`. The test used media ID 50C2E4F8, version 0.0.0.7, verified disc and extraction, ReXGlue 0.12.0, Clang 20.1.8 and default graphics validation on the RTX 5050 Laptop GPU. With the change, the Vulkan run reached the upstairs window, landed outside, opened the map and reached the roadside typewriter without a debugger.

Slot 01 in the disposable profile displayed Chapter 1-1 Typewriter, save 001, time 00:03:23, Round 01, Normal. After the game reported a successful save, the inventory showed two rounds loaded, 20 spare and a first aid spray. The process exited. On a fresh Direct3D 12 launch using the same profile, the title displayed its storage overwrite warning. After acknowledging it, Load still listed slot 01 with matching details. Loading restored Leon beside the same typewriter with the same inventory.

A separate Direct3D 12 New Game reached the house fight and the stairs. Leon was killed during the replay. Choosing Continue restored him to the opening forest checkpoint with ten rounds loaded. The upstairs window exit was verified on Vulkan.

## Roadmap

1. Continue from the Chapter 1-1 typewriter to the village encounter and verify that control returns when the encounter ends.
2. Track scheduling stalls over repeated launches and capture the callback owner and the requesting thread if one recurs.
3. Repeat the route with a physical controller and record startup reliability over multiple cold launches.
