# SynapseAI/scripts/generate_project_snapshot.py

import os
from pathlib import Path

# --- 配置 ---
# 这个脚本应该位于 'scripts' 文件夹下，所以项目根目录是它的父目录的父目录。
PROJECT_ROOT = Path(__file__).parent.parent
OUTPUT_FILE = PROJECT_ROOT / "project_snapshot.md"

# 定义在生成快照时需要忽略的目录和文件模式
IGNORE_PATTERNS = {
    # 常用目录
    ".git",
    ".idea",
    ".venv",
    "venv",
    "__pycache__",
    "dist",
    "build",
    # 项目特定目录 (我们不需要快照脚本和文档本身)
    "docs",
    "scripts",
    # 常用文件
    ".DS_Store",
    ".env",
    "*.pyc",
    "*.log",
    # 忽略输出文件本身，防止重复添加
    OUTPUT_FILE.name
}


def should_ignore(path: Path) -> bool:
    """根据IGNORE_PATTERNS检查一个路径是否应该被忽略。"""
    # 检查路径的任何部分是否在忽略列表中，或者文件名本身是否在列表中
    return any(part in IGNORE_PATTERNS for part in path.parts) or path.name in IGNORE_PATTERNS


def generate_tree(directory: Path, prefix: str = "") -> str:
    """递归生成一个美观的目录结构树字符串。"""
    tree_str = ""
    # 获取目录下所有未被忽略的项目
    items = sorted([item for item in directory.iterdir() if not should_ignore(item)])

    for i, item in enumerate(items):
        connector = "└── " if i == len(items) - 1 else "├── "
        tree_str += f"{prefix}{connector}{item.name}\n"
        if item.is_dir():
            # 为下一层递归决定连接前缀
            extension = "    " if i == len(items) - 1 else "│   "
            tree_str += generate_tree(item, prefix + extension)
    return tree_str


def get_all_code_files(directory: Path) -> list[Path]:
    """递归地获取项目中所有需要包含的文件的路径列表。"""
    files_list = []
    # 使用 rglob 遍历所有子目录和文件
    for item in directory.rglob("*"):
        if not should_ignore(item) and item.is_file():
            files_list.append(item)
    return sorted(files_list)


def get_language_from_extension(file_path: Path) -> str:
    """根据文件扩展名确定Markdown代码块的语言标识符。"""
    ext_map = {
        ".py": "python",
        ".txt": "text",
        ".md": "markdown",
        ".gitignore": "text",
        # 如果有其他类型的文件，可以在这里添加
    }
    return ext_map.get(file_path.suffix, "")


def main():
    """主函数，执行生成项目快照的整个流程。"""
    print(f"🚀 开始为项目 '{PROJECT_ROOT.name}' 生成快照...")

    # 1. 生成目录结构树
    print("🌳 正在生成目录树...")
    tree_output = generate_tree(PROJECT_ROOT)

    # 2. 获取所有相关源文件的列表
    print("🔍 正在查找所有源文件...")
    files_to_include = get_all_code_files(PROJECT_ROOT)

    # 3. 将所有信息写入Markdown文件
    print(f"📝 正在将快照写入到 '{OUTPUT_FILE}'...")
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(f"# Project Snapshot: {PROJECT_ROOT.name}\n\n")

        f.write("## 项目结构\n\n")
        f.write("```\n")
        f.write(f"{PROJECT_ROOT.name}/\n")
        f.write(tree_output)
        f.write("```\n\n")

        f.write("## 文件内容\n\n")

        for file_path in files_to_include:
            relative_path = file_path.relative_to(PROJECT_ROOT)
            print(f"  -> 正在处理: {relative_path}")

            f.write(f"---\n\n")
            f.write(f"### `{relative_path}`\n\n")

            language = get_language_from_extension(file_path)
            f.write(f"```{language}\n")

            try:
                content = file_path.read_text(encoding="utf-8")
                f.write(content)
            except Exception as e:
                f.write(f"!!! 读取文件时出错: {e} !!!")

            f.write("\n```\n\n")

    print(f"\n✅ 快照成功生成! 文件位置: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()