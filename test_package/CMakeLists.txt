cmake_minimum_required(VERSION 3.25)
project(mpb_test_package LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# 使用方姿态：只 find_package(mpb)，不注入任何手工 include / lib 路径。
find_package(mpb CONFIG REQUIRED)
message(STATUS "mpb_test_package: mpb_VERSION=${mpb_VERSION} mpb_DIR=${mpb_DIR}")

add_executable(mpb_test_package main.cpp)
target_link_libraries(mpb_test_package PRIVATE mpb::mpb)
