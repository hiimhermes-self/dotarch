#!/usr/bin/env python3
"""Smart Arch Linux dotfiles manager."""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

__version__ = "0.1.0"

DOTARCH_DIR = Path.home() / ".config" / "dotarch"
PROFILES_DIR = DOTARCH_DIR / "profiles"


def ensure_dirs():
    DOTARCH_DIR.mkdir(parents=True, exist_ok=True)
    PROFILES_DIR.mkdir(parents=True, exist_ok=True)


def load_profile(name):
    path = PROFILES_DIR / f"{name}.json"
    if not path.exists():
        return {"links": {}, "secrets": [], "hooks": {"pre": [], "post": []}}
    return json.loads(path.read_text(encoding="utf-8"))


def save_profile(name, data):
    path = PROFILES_DIR / f"{name}.json"
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def run_hooks(hooks, cwd=None):
    for cmd in hooks:
        print(f"[hook] {cmd}")
        subprocess.run(cmd, shell=True, cwd=cwd, check=False)


def link_dotfiles(profile, source_root, dry_run=False):
    source_root = Path(source_root).expanduser().resolve()
    for src_rel, dst_rel in profile.get("links", {}).items():
        src = source_root / src_rel
        dst = Path(dst_rel).expanduser().resolve()
        if not src.exists():
            print(f"Warning: source missing: {src}")
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        if dst.exists() or dst.is_symlink():
            if not dry_run:
                if dst.is_symlink():
                    dst.unlink()
                else:
                    shutil.move(str(dst), str(dst) + ".dotarch-backup")
        if dry_run:
            print(f"[dry-run] {src} -> {dst}")
        else:
            dst.symlink_to(src)
            print(f"Linked {src} -> {dst}")


def decrypt_secrets(profile, source_root, dry_run=False):
    source_root = Path(source_root).expanduser().resolve()
    for sec_rel in profile.get("secrets", []):
        sec = source_root / sec_rel
        if not sec.exists():
            print(f"Warning: secret missing: {sec}")
            continue
        out = sec.with_suffix("")
        if dry_run:
            print(f"[dry-run] gpg -d {sec} -> {out}")
        else:
            subprocess.run(["gpg", "--batch", "--yes", "-d", "-o", str(out), str(sec)], check=False)
            print(f"Decrypted {sec} -> {out}")


def main(args=None):
    parser = argparse.ArgumentParser(prog="dotarch", description="Smart Arch Linux dotfiles manager.")
    parser.add_argument("-v", "--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="cmd")

    init = sub.add_parser("init", help="Initialize dotarch config")
    init.add_argument("source", help="Path to dotfiles repository")
    init.add_argument("-p", "--profile", default="default", help="Profile name")

    apply = sub.add_parser("apply", help="Apply a profile")
    apply.add_argument("-p", "--profile", default="default", help="Profile name")
    apply.add_argument("-s", "--source", default=".", help="Dotfiles source root")
    apply.add_argument("-n", "--dry-run", action="store_true", help="Show what would happen")

    add = sub.add_parser("add", help="Add a file to profile")
    add.add_argument("source", help="Relative path in dotfiles repo")
    add.add_argument("target", help="Absolute path on system")
    add.add_argument("-p", "--profile", default="default", help="Profile name")

    sub.add_parser("list", help="List profiles")

    opts = parser.parse_args(args)
    ensure_dirs()

    if opts.cmd == "init":
        data = load_profile(opts.profile)
        data["source"] = str(Path(opts.source).expanduser().resolve())
        save_profile(opts.profile, data)
        print(f"Initialized profile '{opts.profile}' -> {data['source']}")
    elif opts.cmd == "apply":
        profile = load_profile(opts.profile)
        source = opts.source or profile.get("source", ".")
        run_hooks(profile.get("hooks", {}).get("pre", []), cwd=source)
        link_dotfiles(profile, source, opts.dry_run)
        decrypt_secrets(profile, source, opts.dry_run)
        run_hooks(profile.get("hooks", {}).get("post", []), cwd=source)
        print(f"Applied profile '{opts.profile}'")
    elif opts.cmd == "add":
        data = load_profile(opts.profile)
        data["links"][opts.source] = opts.target
        save_profile(opts.profile, data)
        print(f"Added {opts.source} -> {opts.target} to '{opts.profile}'")
    elif opts.cmd == "list":
        for p in PROFILES_DIR.glob("*.json"):
            print(p.stem)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
