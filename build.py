#!/usr/bin/env python3
"""绿茶狗表情镜像 · Dream表情库导入源构建脚本。

这是一个独立仓库，只负责给 bbs1.org 的 Dream表情库 提供镜像清单与图片：

- <out>/catalog.json      Dream表情库「导入镜像」读取的清单
- <out>/<包ID>/<文件>     表情图片（插件按此路径下载）
- <out>/index.html        简单的镜像说明页

完整的表情墙、开源项目与授权说明在独立仓库 lvchagou-emoji 中。

用法：
    python build.py --out _site --base-url https://name.github.io/lvchagou-emoji-mirror/

只依赖 Python 标准库（3.8+）。
"""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent
CATALOG_TSV = ROOT / "catalog.tsv"
TEMPLATE = ROOT / "index.template.html"

PROJECT_NAME = "绿茶狗表情镜像"
AUTHOR_GITHUB = "fdhrthrth"
AUTHOR_NAME = "dream"
# 拿到「绿茶狗表情」开源仓库地址后填到这里；留空时页面显示“待补充”。
EMOJI_REPO_URL = "https://github.com/fdhrthrth/lvchagou-emoji"

CATALOG_FORMAT = "dream-emoji-pack"
CATALOG_VERSION = 1
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
ITEM_ID_RE = re.compile(r"^[\w][\w.\-]{0,63}$", re.UNICODE)
FILE_RE = re.compile(r"^[\w\-][\w.\-]*\.(?:webp|png|jpe?g|gif)$", re.IGNORECASE)


def read_catalog(path: Path) -> list:
    """解析 catalog.tsv，返回 [{id,label,items:[{id,label,file}]}]。"""
    packs = []
    current = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip("\r")
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith("@"):
            pack_id, _, label = line[1:].partition("\t")
            pack_id = pack_id.strip()
            if not ID_RE.fullmatch(pack_id):
                raise ValueError("非法包 ID：%r" % pack_id)
            current = {"id": pack_id, "label": label.strip() or pack_id, "items": []}
            packs.append(current)
            continue
        if current is None:
            continue
        parts = line.split("\t")
        item_id = parts[0].strip()
        if not ITEM_ID_RE.fullmatch(item_id):
            raise ValueError("非法表情 ID：%r" % item_id)
        label = parts[1].strip() if len(parts) > 1 else ""
        file_name = parts[2].strip() if len(parts) > 2 and parts[2].strip() else item_id + ".webp"
        if not FILE_RE.fullmatch(file_name):
            raise ValueError("非法文件名：%r" % file_name)
        current["items"].append({"id": item_id, "label": label or item_id, "file": file_name})
    if not packs:
        raise ValueError("catalog.tsv 里没有读到任何表情包")
    return packs


def safe_remove(path: Path) -> None:
    resolved = path.resolve()
    root = ROOT.resolve()
    if resolved == root or resolved in root.parents:
        raise SystemExit("拒绝删除目录：%s" % resolved)
    if path.exists():
        shutil.rmtree(path)


def catalog_payload(packs: list, homepage: str) -> dict:
    return {
        "format": CATALOG_FORMAT,
        "version": CATALOG_VERSION,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "name": PROJECT_NAME,
        "author": {"github": AUTHOR_GITHUB, "name": AUTHOR_NAME},
        "license": "Lvchagou Emoji License 1.0 (non-commercial, attribution required); see LICENSE-EMOJI.md",
        "homepage": homepage,
        "packs": [
            {
                "id": pack["id"],
                "label": pack["label"],
                "icon": pack["items"][0]["file"],
                "author": "%s (%s)" % (AUTHOR_GITHUB, AUTHOR_NAME),
                "license": "non-commercial",
                "items": pack["items"],
            }
            for pack in packs
        ],
    }


def collect_files(packs: list) -> list:
    pairs = []
    for pack in packs:
        src_dir = ROOT / "packs" / pack["id"]
        for item in pack["items"]:
            src = src_dir / item["file"]
            if not src.is_file():
                raise FileNotFoundError("找不到图片：%s" % src.relative_to(ROOT))
            pairs.append((src, pack["id"], item["file"]))
    return pairs


def copy_images(pairs: list, out: Path) -> int:
    total = 0
    for src, pack_id, file_name in pairs:
        dst_dir = out / pack_id
        dst_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst_dir / file_name)
        total += src.stat().st_size
    return total


def copy_docs(out: Path) -> None:
    for name in ("README.md", "LICENSE", "LICENSE-EMOJI.md", "ATTRIBUTION.md", "NOTICE"):
        src = ROOT / name
        if src.is_file():
            shutil.copy2(src, out / name)


def asset_url(base_url: str, pack_id: str, file_name: str) -> str:
    rel = quote(pack_id + "/" + file_name)
    return base_url + rel if base_url else rel


def build_cards(packs: list, base_url: str) -> str:
    cards = []
    for pack in packs:
        thumbs = []
        for item in pack["items"][:6]:
            url = asset_url(base_url, pack["id"], item["file"])
            thumbs.append(
                '<img src="%s" alt="%s" loading="eager" decoding="async">'
                % (html.escape(url, quote=True), html.escape(item["label"], quote=True))
            )
        cards.append(
            '<article class="pack-card">'
            '<div class="pack-thumbs">%s</div>'
            '<div class="pack-meta"><h3>%s</h3><span>%d 个表情</span></div>'
            '<code>%s/</code>'
            "</article>"
            % ("".join(thumbs), html.escape(pack["label"]), len(pack["items"]), html.escape(pack["id"]))
        )
    return "\n".join(cards)


def normalize_base_url(raw: str) -> str:
    raw = (raw or "").strip()
    return raw.rstrip("/") + "/" if raw else ""


def main() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8")
            except Exception:
                pass
    parser = argparse.ArgumentParser(description="构建绿茶狗表情镜像")
    parser.add_argument("--out", default="_site", help="输出目录（默认 _site）")
    parser.add_argument("--base-url", default="", help="站点访问地址")
    parser.add_argument("--no-clean", action="store_true", help="保留输出目录里的旧文件")
    args = parser.parse_args()

    packs = read_catalog(CATALOG_TSV)
    pairs = collect_files(packs)
    out = (ROOT / args.out).resolve() if not Path(args.out).is_absolute() else Path(args.out)
    if not args.no_clean:
        safe_remove(out)
    out.mkdir(parents=True, exist_ok=True)

    total_bytes = copy_images(pairs, out)
    size_mb = "%.1f" % (total_bytes / 1048576.0)
    total_items = sum(len(pack["items"]) for pack in packs)
    base_url = normalize_base_url(args.base_url)

    payload = catalog_payload(packs, EMOJI_REPO_URL or base_url)
    (out / "catalog.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    copy_docs(out)

    if EMOJI_REPO_URL:
        emoji_repo_link = '<a href="%s" target="_blank" rel="noopener">%s</a>' % (
            html.escape(EMOJI_REPO_URL, quote=True),
            html.escape(EMOJI_REPO_URL),
        )
        emoji_repo_text = EMOJI_REPO_URL
    else:
        emoji_repo_link = '<span class="pending">【待补充：表情开源仓库地址】</span>'
        emoji_repo_text = "【待补充：表情开源仓库地址】"

    base_display = html.escape(base_url) if base_url else "部署到 GitHub Pages 后自动填写"
    catalog_url = (base_url + "catalog.json") if base_url else "catalog.json"

    template = TEMPLATE.read_text(encoding="utf-8")
    replacements = {
        "{{PROJECT_NAME}}": PROJECT_NAME,
        "{{TOTAL_PACKS}}": str(len(packs)),
        "{{TOTAL_ITEMS}}": str(total_items),
        "{{SIZE_MB}}": size_mb,
        "{{AUTHOR_GITHUB}}": AUTHOR_GITHUB,
        "{{AUTHOR_NAME}}": AUTHOR_NAME,
        "{{GITHUB_URL}}": "https://github.com/%s" % AUTHOR_GITHUB,
        "{{EMOJI_REPO_LINK}}": emoji_repo_link,
        "{{EMOJI_REPO_TEXT}}": html.escape(emoji_repo_text),
        "{{BASE_URL}}": base_display,
        "{{BASE_URL_VALUE}}": html.escape(base_url, quote=True),
        "{{CATALOG_URL}}": html.escape(catalog_url, quote=True),
        "{{PACKS}}": build_cards(packs, base_url),
        "{{LICENSE_URL}}": "LICENSE-EMOJI.md",
        "{{YEAR}}": str(datetime.now().year),
    }
    for key, value in replacements.items():
        template = template.replace(key, value)
    missing = sorted(set(re.findall(r"\{\{[A-Z0-9_]+\}\}", template)))
    if missing:
        raise ValueError("模板存在未替换的占位符：%s" % ", ".join(missing))
    (out / "index.html").write_text(template, encoding="utf-8")

    print("项目：%s" % PROJECT_NAME)
    print("作者：%s（%s）" % (AUTHOR_GITHUB, AUTHOR_NAME))
    print("表情包：%d 套" % len(packs))
    print("表情数：%d 个" % total_items)
    print("体积：%s MB" % size_mb)
    print("输出：%s" % out)
    if not base_url:
        print("提示：未提供 --base-url，镜像地址会为空。", file=sys.stderr)
    if not EMOJI_REPO_URL:
        print("提示：EMOJI_REPO_URL 尚未填写，页面里的主仓库地址会显示“待补充”。", file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, FileNotFoundError) as exc:
        print("构建失败：%s" % exc, file=sys.stderr)
        raise SystemExit(1)
