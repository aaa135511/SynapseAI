#!/bin/bash
#
# 描述:
#   此脚本用于根据 .in 文件更新项目的 Python 依赖项。
#
# 使用方法:
#   在项目根目录下执行: bash scripts/update_deps.sh
#
# 要求:
#   - pip-tools 必须已安装 (pip install pip-tools)

# 设置脚本在遇到错误时立即退出
set -e

echo "正在从 requirements.in 更新 requirements.txt..."
pip-compile requirements.in -o requirements.txt

echo "正在从 requirements-dev.in 更新 requirements-dev.txt..."
pip-compile requirements-dev.in -o requirements-dev.txt

pip install -r requirements.txt
pip install -r requirements-dev.txt  # For development

echo "依赖更新完成。"