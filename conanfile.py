# -*- coding: UTF-8 -*-
# Copyright (C) 2026 Quant1X <wangfengxy@sina.cn>
# SPDX-License-Identifier: MIT

# conan 的 ConanFile 把 options / requires / recipe_folder 等一律声明成 None 占位，
# 真实取值在运行时由实例属性给出；settings/compiler 同样是运行时动态属性。
# 以下指令只关闭这类"静态看不到、运行时才有"的噪音，不影响本文件自身的类型检查。
# pyright: reportMissingImports=false, reportAttributeAccessIssue=false, reportAssignmentType=false, reportOptionalMemberAccess=false
import os
import subprocess

from conan import ConanFile
from conan.tools.cmake import CMake, CMakeToolchain, cmake_layout
from conan.tools.files import copy


def _latest_git_tag(recipe_folder: str) -> str:
    """取 git 仓库最新 tag（与 git_tag_info.cmake 同款语义：
    rev-list 最新 tag 提交 → describe 出 tag 文本）。非 git 场景返回空串。"""
    try:
        commit = subprocess.run(
            ["git", "rev-list", "--tags", "--max-count=1"],
            cwd=recipe_folder,
            capture_output=True,
            text=True,
            check=False,
        ).stdout.strip()
        if not commit:
            return ""
        return subprocess.run(
            ["git", "describe", "--tags", commit],
            cwd=recipe_folder,
            capture_output=True,
            text=True,
            check=False,
        ).stdout.strip()
    except OSError:
        # git 不存在（非 git 环境）：按无 tag 处理
        return ""


class MpbRecipe(ConanFile):
    """mpb 的 Conan 2 配方（C++ 侧唯一的静态库目标）。

    版本号不写死：set_version 自动取 git 最新 tag（剥 v），与 CMakeLists.txt 的
    git_tag_info.cmake 同源；打包时再以 -DMPB_VERSION_OVERRIDE 传回 CMake，
    使库内 MPB_VERSION 与 conan 包版本一致。

    包内容：
        include/mpb/*.h                     公共头文件（源树根目录的 *.h）
        lib/libmpb.a（MSVC 为 mpb.lib）     静态库
    使用方写法（与 conan create 的 test_package 一致）：
        find_package(mpb CONFIG REQUIRED)
        target_link_libraries(app PRIVATE mpb::mpb)
        #include <mpb/mpb.h>
    """

    name = "mpb"
    license = "MIT"
    # CMakeLists.txt 的 add_library(mpb STATIC)，只随包分发静态库 + 头文件。
    package_type = "static-library"

    settings = "os", "arch", "compiler", "build_type"

    # ============================================================
    # conan create 导出到缓存的源文件白名单（与 CMakeLists.txt 的
    # add_library(mpb STATIC ...) 及 target_include_directories 一一对应）：
    #   - CMakeLists.txt、git_tag_info.cmake：构建脚本；
    #   - 根目录 *.h：公共头（mpb.h 及其直接/间接引用的头）；
    #   - 9 个 *.cpp：库的编译单元；
    #   - LICENSE：随包的许可证副本；
    #   - 不含 mpb_test.cpp、examples/、其它语言实现（*.go/*.py/*.rs/*.zig）：
    #     包构建按 MPB_BUILD_TESTS/EXAMPLES=OFF 配置（见 build()）。
    # 注意：新增库源文件 / 公共头后需在本清单同步补条目，否则缓存内构建会缺文件。
    # ============================================================
    exports_sources = (
        "CMakeLists.txt",
        "git_tag_info.cmake",
        "LICENSE",
        "mpb.h",
        "draw_target.h",
        "format.h",
        "in_memory.h",
        "iter.h",
        "multi.h",
        "platform.h",
        "progress_bar.h",
        "state.h",
        "style.h",
        "term_like.h",
        "types.h",
        "unicode_width_tables.h",
        "utf8.h",
        "draw_target.cpp",
        "format.cpp",
        "in_memory.cpp",
        "multi.cpp",
        "platform.cpp",
        "progress_bar.cpp",
        "state.cpp",
        "style.cpp",
        "term_like.cpp",
    )

    def set_version(self):
        # 语义与 git_tag_info.cmake 一致；本仓库尚无 tag 时回退 dev 版本
        tag = _latest_git_tag(str(self.recipe_folder))
        self.version = tag[1:] if tag.startswith("v") else (tag or "0.0.0-dev")

    def configure(self):
        # 与 CMakeLists.txt 的 CMAKE_CXX_STANDARD 20 保持一致，避免使用方
        # profile 的 cppstd 与之冲突。MSVC 的 cppstd 没有 gnu 变体。
        if self.settings.compiler == "msvc":
            self.settings.compiler.cppstd = "20"
        else:
            self.settings.compiler.cppstd = "gnu20"

    def layout(self):
        cmake_layout(self)

    def generate(self):
        CMakeToolchain(self).generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure(
            variables={
                # 单配置收敛：VS 多配置生成器只保留当前 build_type，
                # 避免安装/链接阶段对未构建配置报错。
                "CMAKE_CONFIGURATION_TYPES": str(self.settings.build_type),
                # 缓存内的源树不是 git 仓库，版本由 set_version 显式传入
                "MPB_VERSION_OVERRIDE": str(self.version),
                # 包只含库：测试与示例（应用型产物）不参与包构建
                "MPB_BUILD_TESTS": "OFF",
                "MPB_BUILD_EXAMPLES": "OFF",
            }
        )
        cmake.build(target="mpb")

    def package(self):
        # 头文件放进 include/mpb/：源树内是平铺的，但 format.h / state.h /
        # style.h 这类名字直接落进全局 include 目录会与别的库撞名。
        # mpb.h 内部用引号相对包含（#include "draw_target.h"），同目录放置即可解析。
        # package_folder 声明为 Optional[str]，package() 阶段由 conan 注入实际路径。
        package_folder = self.package_folder
        assert package_folder is not None
        copy(self, "*.h", self.source_folder, os.path.join(package_folder, "include", "mpb"))
        copy(self, "LICENSE", self.source_folder, os.path.join(package_folder, "share", "licenses", "mpb"))
        # 静态库产物名与平台相关（MSVC: mpb.lib，类 Unix: libmpb.a）；
        # 构建目录内的层级由生成器决定，故整树搜、平铺落 lib/。
        copy(self, "*.lib", self.build_folder, os.path.join(package_folder, "lib"), keep_path=False)
        copy(self, "*.a", self.build_folder, os.path.join(package_folder, "lib"), keep_path=False)

    def package_info(self):
        # 与仓库内 CMake 的 add_library(mpb) / add_library(mpb::mpb ALIAS mpb)
        # 保持同一套命名，使用方在两种消费形态（conan 包 / add_subdirectory）
        # 下写法一致。
        self.cpp_info.set_property("cmake_file_name", "mpb")
        self.cpp_info.set_property("cmake_target_name", "mpb::mpb")
        self.cpp_info.includedirs = ["include"]
        self.cpp_info.libdirs = ["lib"]
        self.cpp_info.libs = ["mpb"]
        # 静态库包无运行期动态库，去掉默认的 bin 目录
        self.cpp_info.bindirs = []
        # mpb::version() 是头文件内联函数，取值靠编译期宏；库内编译时用的
        # 是构建期传入的版本，使用方侧同步同一取值，避免两处不一致。
        self.cpp_info.defines = [f'MPB_VERSION="{self.version}"']
        # 公共头文件里有中文注释，MSVC 消费方必须按 UTF-8 读：
        # 否则按本地代码页（如 GBK/936）解读，注释末字节可能恰为 0x5C，
        # 把换行一并吞掉，紧接着的声明被当成注释内容，报出莫名的语法错误。
        if self.settings.compiler == "msvc":
            self.cpp_info.cxxflags = ["/utf-8"]
        # CMakeLists.txt 的 target_link_libraries(mpb PUBLIC Threads::Threads)：
        # 静态库的线程符号要由最终链接方解析。glibc >= 2.34 已并入 libc，
        # 但更早的发行版仍需显式 -lpthread。
        if self.settings.os in ["Linux", "Android", "FreeBSD"]:
            self.cpp_info.system_libs = ["pthread"]
