# SPDX-FileCopyrightText: 2026 Muse
# SPDX-License-Identifier: GPL-2.0-or-later
# System Settings > Appearance & Style > Yaprak
cmake_minimum_required(VERSION 3.22)
project(kcm_yaprak VERSION 1.5)
set(CMAKE_CXX_STANDARD 20)
find_package(ECM 6.0 REQUIRED NO_MODULE)
set(CMAKE_MODULE_PATH ${ECM_MODULE_PATH})
include(KDEInstallDirs)
include(KDECMakeSettings)
include(KDECompilerSettings NO_POLICY_SCOPE)
find_package(Qt6 REQUIRED COMPONENTS Core Quick)
find_package(KF6 REQUIRED COMPONENTS KCMUtils CoreAddons Config I18n)
kcmutils_add_qml_kcm(kcm_yaprak SOURCES kcm.cpp kcm.h INSTALL_NAMESPACE plasma/kcms/systemsettings)
target_link_libraries(kcm_yaprak PRIVATE Qt6::Core Qt6::Quick KF6::KCMUtils KF6::KCMUtilsQuick KF6::CoreAddons KF6::ConfigCore KF6::I18n)
target_compile_definitions(kcm_yaprak PRIVATE TRANSLATION_DOMAIN="kcm_yaprak")
# keep build paths out of the binary
target_compile_options(kcm_yaprak PRIVATE "-ffile-prefix-map=${CMAKE_SOURCE_DIR}=kcm" "-ffile-prefix-map=${CMAKE_BINARY_DIR}=build")
