"""桌面文件自动整理工具 v1.0 —— 只整理图片"""

import shutil
from pathlib import Path

TARGET_DIR = Path(r"C:\Users\Lenovo\Desktop\my-first-project\test_data")

CATEGORY_MAP = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp"},
    "Docs": {".pdf", ".docx", ".txt", ".md",".pptx",".xlsx",".doc"},
    "Zips": {".zip", ".rar", ".7z",".tar",".gz"},
    "Programs": {".exe", ".msi"},
    "Code":{".py",".java",".c",".cpp"}
}


SKIP_EXTS = {".lnk", ".url"}


def organize(target):
    """按 CATEGORY_MAP 把 target 里的文件分拣到对应子文件夹，返回移动个数"""
    moved = 0
    for item in target.iterdir():
        if not item.is_file():
            continue

        ext = item.suffix.lower()
        if ext in SKIP_EXTS:
            continue

        for folder_name, extensions in CATEGORY_MAP.items():
            if ext in extensions:
                dest_dir = target / folder_name
                dest_dir.mkdir(exist_ok=True)
                shutil.move(str(item), str(dest_dir / item.name))
                moved += 1
                print(f"已移动：{item.name} -> {folder_name}/")
                break

    return moved


if __name__ == "__main__":
    count = organize(TARGET_DIR)
    print(f"完成，共移动 {count} 个文件。")