# -*- coding: UTF-8 -*-
# Copyright (C) 2026 Quant1X <wangfengxy@sina.cn>
# SPDX-License-Identifier: MIT

# scoop 版 conan 为自包含可执行文件，模块不对外暴露，Pylance 无法解析 import；
# settings/compiler 等亦为 conan 运行时动态属性。以下指令仅关闭静态检查噪音。
# pyright: reportMissingImports=false, reportAttributeAccessIssue=false, reportAssignmentType=false
import os

from conan import ConanFile
from conan.tools.build import can_run
from conan.tools.cmake import CMake, CMakeToolchain, cmake_layout


class MpbTestPackage(ConanFile):
    """`conan create` 的包验收用例：按使用方姿态消费刚打出的 mpb 包——
    只 requires 包本身，不做任何手工 include / lib 路径注入，验证
    `find_package(mpb CONFIG)` + `mpb::mpb` 可用。"""

    settings = "os", "arch", "compiler", "build_type"
    generators = "CMakeDeps", "VirtualRunEnv"

    def requirements(self):
        # 被测包（由 conan create 注入，即刚打出的 mpb/<版本>）
        self.requires(self.tested_reference_str)

    def configure(self):
        # 与 mpb 的 conanfile.py 固化口径一致（CMakeLists 要求 C++20）
        if self.settings.compiler == "msvc":
            self.settings.compiler.cppstd = "20"
        else:
            self.settings.compiler.cppstd = "gnu20"

    def layout(self):
        # cmake_layout 会按生成器推导构建目录，并把 cpp.build.bindirs 指向
        # 实际可执行文件所在处（VS 多配置 → build/<build_type>）。
        cmake_layout(self)

    def generate(self):
        CMakeToolchain(self).generate()

    def build(self):
        cmake = CMake(self)
        cmake.configure()
        cmake.build()

    def test(self):
        if can_run(self):
            cmd = os.path.join(self.cpp.build.bindirs[0], "mpb_test_package")
            self.run(cmd, env="conanrun")
