# Copyright (C) 2026 Quant1X <wangfengxy@sina.cn>
# SPDX-License-Identifier: MIT

"""打包入口（仅用于过滤模块清单，配置仍全部在 pyproject.toml）。

本仓库是多语言同目录的 monorepo：根目录同时放着 C++（CMakeLists.txt、
conanfile.py）、Go（go.mod）、Rust（Cargo.toml）、Zig（build.zig）的清单与源码。
而 Python 包用 `package-dir = { mpb = "." }` 把仓库根映射成 `mpb` 包，于是根目录
的**每个** .py 都会被 setuptools 当成 `mpb` 的模块——包括 C++ 的构建工具
`conanfile.py`（运行期依赖 conan，不属于 Python 版实现）。

setuptools 没有模块级的 include/exclude 配置项，只能在 build_py 阶段按文件名剔除。
"""

import os

from setuptools import setup
from setuptools.command.build_py import build_py

# 根目录里不属于 Python 版 mpb 实现的 .py：
#   conanfile.py —— C++ 侧的 Conan 2 配方
#   setup.py     —— 本文件自身（同样会被扫进 mpb 包）
NON_PORT_MODULES = frozenset({"conanfile.py", "setup.py"})


class BuildPy(build_py):
    """构建 wheel 时只保留 Python 版 mpb 的模块。"""

    def find_package_modules(self, package, package_dir):
        # 每项为 (package, module, module_file)
        modules = super().find_package_modules(package, package_dir)
        return [item for item in modules if os.path.basename(item[2]) not in NON_PORT_MODULES]


setup(cmdclass={"build_py": BuildPy})
