"""XXMI-Toolbox 릴리즈용 zip 패키징 스크립트.

블렌더 애드온 설치 및 내장 업데이터가 요구하는 구조(XXMI-Toolbox/__init__.py,
XXMI-Toolbox/source/...)로 압축하며, 파이썬 캐시(__pycache__, *.pyc 등),
마크다운(*.md), 개발/문서용 파일 등 애드온 실행에 불필요한 파일을 제외합니다.

사용 예:
    python scripts/package_release.py
    python scripts/package_release.py --output dist/XXMI-Toolbox.zip
"""

import argparse
import os
import zipfile
from pathlib import Path

ADDON_DIR_NAME = "XXMI-Toolbox"

# 패키징 대상 (루트 기준)
INCLUDE_FILES = ("__init__.py",)
INCLUDE_DIRS = ("source",)

# 제외 규칙
EXCLUDED_DIR_NAMES = {
    "__pycache__",
    ".git",
    ".github",
    ".vscode",
    ".idea",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
}
EXCLUDED_FILE_NAMES = {
    ".DS_Store",
    "Thumbs.db",
}
EXCLUDED_EXTENSIONS = {
    ".pyc",
    ".pyo",
    ".pyd",
    ".md",
    ".markdown",
    ".txt",
    ".log",
    ".tmp",
    ".bak",
}


def should_exclude_file(filename: str) -> bool:
    if filename in EXCLUDED_FILE_NAMES or filename.startswith("."):
        return True
    _, ext = os.path.splitext(filename)
    return ext.lower() in EXCLUDED_EXTENSIONS


def should_exclude_dir(dirname: str) -> bool:
    return dirname in EXCLUDED_DIR_NAMES or dirname.startswith(".")


def build_release_zip(repo_root: Path, output_path: Path) -> list[str]:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    packaged: list[str] = []

    with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for rel_file in INCLUDE_FILES:
            src_file = repo_root / rel_file
            if not src_file.is_file():
                raise FileNotFoundError(f"필수 파일을 찾을 수 없습니다: {src_file}")
            arcname = f"{ADDON_DIR_NAME}/{rel_file}"
            zf.write(src_file, arcname)
            packaged.append(arcname)

        for rel_dir in INCLUDE_DIRS:
            src_dir = repo_root / rel_dir
            if not src_dir.is_dir():
                raise FileNotFoundError(f"필수 폴더를 찾을 수 없습니다: {src_dir}")

            for root, dirs, files in os.walk(src_dir):
                dirs[:] = sorted(d for d in dirs if not should_exclude_dir(d))
                for filename in sorted(files):
                    if should_exclude_file(filename):
                        continue
                    full_path = Path(root) / filename
                    rel_path = full_path.relative_to(repo_root).as_posix()
                    arcname = f"{ADDON_DIR_NAME}/{rel_path}"
                    zf.write(full_path, arcname)
                    packaged.append(arcname)

    return packaged


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="XXMI-Toolbox 릴리즈 zip 패키징")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=repo_root / "dist" / f"{ADDON_DIR_NAME}.zip",
        help="출력 zip 파일 경로 (기본값: dist/XXMI-Toolbox.zip)",
    )
    args = parser.parse_args()

    packaged = build_release_zip(repo_root, args.output)
    print(f"[패키징 완료] {args.output} ({len(packaged)}개 파일)")
    for item in packaged:
        print(f"  - {item}")


if __name__ == "__main__":
    main()
