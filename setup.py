# -*- coding: UTF-8 -*-
# Copyright (C) 2026 Quant1X <wangfengxy@sina.cn>
# SPDX-License-Identifier: MIT

"""打包入口（仅用于给出 wheel 的模块清单，配置仍全部在 pyproject.toml）。

本仓库是多语言同目录的 monorepo：根目录同时放着 C++（CMakeLists.txt、
conanfile.py）、Go（go.mod）、Rust（Cargo.toml）、Zig（build.zig）的清单与源码。
而 Python 包用 `package-dir = { mpb = "." }` 把仓库根映射成 `mpb` 包，于是根目录
的**每个** .py 都会被 setuptools 当成 `mpb` 的模块——包括 C++ 构建工具
`conanfile.py`、打包入口 `setup.py` 以及 pytest 用例。

setuptools 没有模块级的 include 清单，只能在 build_py 阶段按文件名过滤，故用
PORT_MODULES 明确列出要装进 wheel 的模块。
"""

import os

from setuptools import setup
from setuptools.command.build_py import build_py

# wheel 内的 mpb 模块清单（唯一的打包来源），与 MANIFEST.in 的 include 段同步维护。
# _version.py 由 setuptools_scm 在构建期生成（pyproject.toml 的 write_to）。
PORT_MODULES = frozenset(
    {
        "__init__.py",
        "_types.py",
        "_version.py",
        "draw_target.py",
        "format.py",
        "in_memory.py",
        "iter.py",
        "multi.py",
        "progress_bar.py",
        "state.py",
        "style.py",
        "term_like.py",
    }
)


class BuildPy(build_py):
    """构建 wheel 时只保留 PORT_MODULES 内的模块。"""

    def find_package_modules(self, package, package_dir):
        # 每项为 (package, module, module_file)
        modules = super().find_package_modules(package, package_dir)
        return [item for item in modules if os.path.basename(item[2]) in PORT_MODULES]


setup(cmdclass={"build_py": BuildPy})
