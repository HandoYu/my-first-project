"""桌面文件自动整理工具 v1.2 —— 按后缀分类整理 + 移动日志撤销"""
import argparse
import json
import shutil
from pathlib import Path



CATEGORY_MAP = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp"},
    "Docs": {".pdf", ".docx", ".txt", ".md",".pptx",".xlsx",".doc"},
    "Zips": {".zip", ".rar", ".7z",".tar",".gz"},
    "Programs": {".exe", ".msi"},
    "Code":{".py",".java",".c",".cpp"}
}


SKIP_EXTS = {".lnk", ".url"}

LOG_NAME = ".move_log.json"


def load_log(target):
    """读取 target 里的移动日志，不存在就返回空列表"""
    log_file = target / LOG_NAME
    if not log_file.exists():
        return []
    return json.loads(log_file.read_text(encoding="utf-8"))


def save_log(target, records):
    """把记录列表写回 target 里的移动日志"""
    log_file = target / LOG_NAME
    log_file.write_text(json.dumps(records, ensure_ascii=False, indent=2),
                        encoding="utf-8")


def unique_dest(dest):
    """目标处已有同名文件时改名为 '名字 (1).后缀'，绝不覆盖"""
    if not dest.exists():
        return dest
    n = 1
    while True:
        candidate = dest.with_name(f"{dest.stem} ({n}){dest.suffix}")
        if not candidate.exists():
            return candidate
        n += 1


def organize(target):
    """按 CATEGORY_MAP 把 target 里的文件分拣到对应子文件夹，并记入移动日志，返回移动个数"""
    records = load_log(target)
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
                final_dest = unique_dest(dest_dir / item.name)
                shutil.move(str(item), str(final_dest))
                records.append({"from": str(item.resolve()),
                                "to": str(final_dest.resolve())})
                moved += 1
                print(f"已移动：{item.name} -> {folder_name}/")
                break

    if records:
        save_log(target, records)
    return moved


def undo(target):
    """按移动日志倒着还原；还原不了的跳过并报告，返回还原个数"""
    records = load_log(target)
    if not records:
        return 0
    restored = 0
    remaining = []
    for record in reversed(records):
        src = Path(record["to"])
        dst = Path(record["from"])
        if not src.exists():
            print(f"跳过：{src.name} 已不在日志记录的位置")
            remaining.append(record)
        elif dst.exists():
            print(f"跳过：原位置已被占用 -> {dst.name}")
            remaining.append(record)
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dst))
            restored += 1
            print(f"已还原：{src.name} -> 原位置")
    remaining.reverse()
    save_log(target, remaining)
    return restored


def parse_args():
    parser = argparse.ArgumentParser(
        description="按后缀把目录里的文件分类整理到子文件夹，可用 --undo 撤销")
    parser.add_argument("--dir", required=True,
                        help="要整理的目录路径，例如 --dir trial")
    parser.add_argument("--undo", action="store_true",
                        help="按移动日志倒着还原上一次的整理")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    target = Path(args.dir)
    if not target.is_dir():
        print(f"错误：目录不存在 -> {target}")
        raise SystemExit(1)
    if args.undo:
        count = undo(target)
        print(f"撤销完成，共还原 {count} 个文件。")
    else:
        count = organize(target)
        print(f"完成，共移动 {count} 个文件。")
