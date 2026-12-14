#!/usr/bin/env python3
"""
Trình cài đặt tự động cho Kho Pháp lý Obsidian (Portable Edition).
Hỗ trợ cả AI Agent gọi lệnh trực tiếp (--dest / --in-place) và người dùng chạy tương tác.
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def resolve_cache_dir() -> Path:
    if os.name == "nt":
        base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    else:
        base = os.environ.get("XDG_CACHE_HOME") or os.path.join(os.path.expanduser("~"), ".cache")
    return Path(base) / "obsidian_legal_cache"


def update_docs_vault_path(vault_root: Path):
    """Cập nhật đường dẫn thực tế của người dùng vào SKILL.md và rules để AI gọi chuẩn 100%."""
    vault_str = str(vault_root.resolve())
    targets = [
        vault_root / "AGENTS.md",
        vault_root / "CLAUDE.md",
        vault_root / ".agents" / "skills" / "tra-cuu-phap-ly" / "SKILL.md",
        vault_root / ".agents" / "skills" / "ban-do-thu-tuc-du-an" / "SKILL.md",
        vault_root / ".agents" / "rules" / "01-phong-cach-tra-cuu.md",
    ]
    # Thay mọi đường dẫn cũ có dạng X:\...\2. Obsidian Vault hoặc đường dẫn trước đó của script
    old_patterns = [
        re.compile(r"[A-Za-z]:\\[^\"`\n\r]*?2\. Obsidian Vault"),
        re.compile(r"[A-Za-z]:/[^\"`\n\r]*?2\. Obsidian Vault"),
    ]
    for p in targets:
        if not p.is_file():
            continue
        text = p.read_text(encoding="utf-8")
        new_text = text
        for pat in old_patterns:
            new_text = pat.sub(lambda _: vault_str, new_text)
        if new_text != text:
            p.write_text(new_text, encoding="utf-8")
            print(f"  [OK] Đã cập nhật đường dẫn trong {p.relative_to(vault_root)}")


def _link_or_copy_dir(src: Path, dst: Path) -> str:
    """Tạo liên kết thư mục (junction/symlink) để luôn tự cập nhật sau git pull; fallback sang copy nếu cần."""
    if dst.is_symlink() or (os.name == "nt" and dst.exists() and dst.is_dir() and hasattr(os.path, "isjunction") and os.path.isjunction(dst)):
        try:
            if dst.resolve() == src.resolve():
                return "linked (existing)"
        except Exception:
            pass
    if not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        try:
            if os.name == "nt":
                res = subprocess.run(["cmd", "/c", "mklink", "/J", str(dst), str(src)], capture_output=True, text=True)
                if res.returncode == 0:
                    return "linked (junction)"
            else:
                os.symlink(src, dst, target_is_directory=True)
                return "linked (symlink)"
        except Exception:
            pass
    shutil.copytree(src, dst, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    return "copied"


def sync_skills_for_codex_and_claude(vault_root: Path):
    """Đồng bộ skill sang ~/.codex/skills/ và ~/.claude/skills/ nếu máy có cài Codex hoặc Claude Code."""
    skill_names = ["tra-cuu-phap-ly", "ban-do-thu-tuc-du-an", "lamsach"]
    home = Path.home()
    clients = [("Codex", home / ".codex"), ("Claude Code", home / ".claude")]
    any_client = False
    for label, client_dir in clients:
        if not client_dir.is_dir():
            continue
        any_client = True
        skills_dir = client_dir / "skills"
        for name in skill_names:
            src = vault_root / ".agents" / "skills" / name
            if src.is_dir():
                mode = _link_or_copy_dir(src, skills_dir / name)
                print(f"  [OK] {label}: {skills_dir / name} ({mode})")
        if label == "Claude Code":
            reviewer_src = vault_root / ".agents" / "agents" / "lamsach-reviewer.md"
            if reviewer_src.is_file():
                agents_dir = client_dir / "agents"
                agents_dir.mkdir(parents=True, exist_ok=True)
                shutil.copy2(reviewer_src, agents_dir / "lamsach-reviewer.md")
                print(f"  [OK] Claude Code: {agents_dir / 'lamsach-reviewer.md'} (copied)")
    if not any_client:
        print("  [INFO] Máy chưa có ~/.codex hoặc ~/.claude — bỏ qua bước đồng bộ skill toàn cục.")


def copy_vault_to_dest(src: Path, dest: Path):
    if dest.exists() and (dest / "00_Home.md").is_file():
        print(f"  [!] Thư mục đích đã tồn tại Kho Pháp lý: {dest}")
    else:
        print(f"  [..] Đang sao chép Kho Pháp lý sang: {dest} ...")
        shutil.copytree(
            src,
            dest,
            dirs_exist_ok=True,
            ignore=shutil.ignore_patterns("*.zip", ".trash", ".git", "__pycache__"),
        )
        print(f"  [OK] Đã sao chép xong sang: {dest}")


def main():
    parser = argparse.ArgumentParser(description="Cài đặt Kho Pháp lý Obsidian Portable")
    parser.add_argument("--dest", default="", help="Đường dẫn thư mục đích muốn đặt Kho Pháp lý")
    parser.add_argument("--in-place", action="store_true", help="Cài trực tiếp tại thư mục hiện tại (không hỏi)")
    parser.add_argument("--skip-test", action="store_true", help="Bỏ qua bước chạy câu test mẫu")
    args = parser.parse_args()

    script_dir = Path(__file__).resolve().parent
    if (script_dir / "00_Home.md").is_file():
        here = script_dir
    elif len(script_dir.parents) >= 2 and (script_dir.parents[1] / "00_Home.md").is_file():
        here = script_dir.parents[1]
    else:
        print(f"[LỖI] Không tìm thấy 00_Home.md từ {script_dir}. Hãy chạy setup_vault.py trong Kho Pháp lý.")
        sys.exit(1)

    print("============================================================")
    print("  CÀI ĐẶT KHO PHÁP LÝ OBSIDIAN (PORTABLE EDITION)")
    print("============================================================")
    print(f"Thư mục hiện tại: {here}")

    target_vault = here
    if args.dest:
        dest_path = Path(args.dest).expanduser().resolve()
        if dest_path != here:
            copy_vault_to_dest(here, dest_path)
            target_vault = dest_path
    elif not args.in_place:
        print("\nBạn muốn đặt Kho Pháp lý ở đâu?")
        print(f"  - Nhấn [Enter] để cài ngay tại thư mục hiện tại: {here}")
        print("  - Hoặc nhập đường dẫn mới (ví dụ: D:\\Kho-Phap-Ly-Obsidian):")
        ans = input("> ").strip().strip('"').strip("'")
        if ans:
            dest_path = Path(ans).expanduser().resolve()
            if dest_path != here:
                copy_vault_to_dest(here, dest_path)
                target_vault = dest_path

    print(f"\n[Bước 1/5] Cập nhật cấu hình đường dẫn cho: {target_vault}")
    update_docs_vault_path(target_vault)

    print("\n[Bước 2/5] Đồng bộ skill cho Codex (~/.codex/skills) và Claude Code (~/.claude/skills)...")
    sync_skills_for_codex_and_claude(target_vault)

    print("\n[Bước 3/5] Cài đặt CSDL định mức TT 38/2026 (norms.sqlite) vào cache cục bộ...")
    cache_dir = resolve_cache_dir()
    cache_dir.mkdir(parents=True, exist_ok=True)
    bundled_norms = target_vault / ".agents" / "skills" / "tra-cuu-phap-ly" / "data" / "norms.sqlite"
    target_norms = cache_dir / "norms.sqlite"
    if bundled_norms.is_file():
        shutil.copy2(bundled_norms, target_norms)
        size_mb = target_norms.stat().st_size / (1024 * 1024)
        print(f"  [OK] Đã cài norms.sqlite ({size_mb:.2f} MB) tại: {target_norms}")
    elif target_norms.is_file():
        print(f"  [OK] Đã có sẵn norms.sqlite tại: {target_norms}")
    else:
        print("  [CẢNH BÁO] Không tìm thấy norms.sqlite đi kèm.")

    print("\n[Bước 4/5] Dựng chỉ mục tìm kiếm FTS5/BM25 (legal_fts_v2.sqlite) từ file .md...")
    search_script = target_vault / ".agents" / "skills" / "tra-cuu-phap-ly" / "scripts" / "obsidian_legal_search.py"
    doctor_script = target_vault / ".agents" / "skills" / "tra-cuu-phap-ly" / "scripts" / "vault_doctor.py"
    subprocess.run([sys.executable, str(search_script), "--vault", str(target_vault), "--rebuild"], check=True)

    print("\n[Bước 5/5] Kiểm định sức khỏe Kho Pháp lý (vault_doctor.py)...")
    subprocess.run([sys.executable, str(doctor_script)], check=True)

    if not args.skip_test:
        print("\n[Kiểm chứng nhanh] Thử tra mã định mức AD.12111 & Điều 2 TT 38/2026...")
        subprocess.run([sys.executable, str(search_script), "--get-norm", "AD.12111"], check=True)
        subprocess.run([sys.executable, str(search_script), "--get-article", "38/2026", "2"], check=True)

    print("\n============================================================")
    print("  CÀI ĐẶT HOÀN TẤT 100%!")
    print(f"  Thư mục Kho Pháp lý : {target_vault}")
    print(f"  Thư mục Cache cục bộ: {cache_dir}")
    print("  Bạn có thể mở thư mục trên bằng Obsidian hoặc hỏi AI ngay.")
    print("============================================================")


if __name__ == "__main__":
    main()
