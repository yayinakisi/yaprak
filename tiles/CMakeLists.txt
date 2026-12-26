# SPDX-FileCopyrightText: 2026 Muse
# SPDX-License-Identifier: GPL-2.0-or-later
cmake_minimum_required(VERSION 3.16)
project(yaprak_tiles LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
find_package(Qt6 REQUIRED COMPONENTS Gui)
add_executable(yaprak-tiles tiles.cpp)
target_link_libraries(yaprak-tiles PRIVATE Qt6::Gui)
# keep build paths out of the binary
target_compile_options(yaprak-tiles PRIVATE "-ffile-prefix-map=${CMAKE_SOURCE_DIR}=tiles" "-ffile-prefix-map=${CMAKE_BINARY_DIR}=build")
