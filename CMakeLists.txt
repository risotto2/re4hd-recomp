# re4hd - ReXGlue Recompiled Project
#
# The SDK package provides rexglue_project and the rexglue_setup_* functions.

cmake_minimum_required(VERSION 3.25)
project(re4hd LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

set(game_xex "${CMAKE_CURRENT_SOURCE_DIR}/assets/Default.xex")
if (NOT EXISTS "${game_xex}")
  message(FATAL_ERROR "Missing assets/Default.xex. Run tools/prepare.py with your disc image.")
endif ()
set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${game_xex}")
set(revision "${CMAKE_CURRENT_SOURCE_DIR}/revision.json")
set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${revision}")
file(READ "${revision}" revision_json)
string(JSON supported_xex GET "${revision_json}" xex_sha256)
file(SHA256 "${game_xex}" game_xex_sha256)
if (NOT game_xex_sha256 STREQUAL supported_xex)
  message(FATAL_ERROR "Unsupported Default.xex SHA-256: ${game_xex_sha256}")
endif ()

if (REXSDK_DIR)
  add_subdirectory("${REXSDK_DIR}" rexglue-sdk)
else ()
  find_package(rexglue 0.12.0 EXACT REQUIRED CONFIG)
endif ()
rexglue_project(re4hd OUTPUT_DIR generated/default)

# Host sources. src/main.cpp stays on the executable.
set(RE4HD_HOST_SOURCES src/re4hd_hooks.cpp)

# OBJECT and never STATIC, an archive drops the REX_EXPORT symbols.
add_library(re4hd_common OBJECT ${RE4HD_HOST_SOURCES})
rexglue_setup_host_library(re4hd_common)

if (WIN32)
  add_executable(re4hd WIN32 src/main.cpp)
else ()
  add_executable(re4hd src/main.cpp)
endif ()

rexglue_setup_target(re4hd)
target_link_libraries(re4hd PRIVATE re4hd_common)


if (WIN32)
  # Resolve runtime crash-report RVAs against the exact linked executable.
  target_link_options(re4hd PRIVATE "LINKER:/MAP")
endif ()

