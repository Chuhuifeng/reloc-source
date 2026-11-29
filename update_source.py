#!/usr/bin/env python3
"""
监控 GitHub 仓库最新 Release，自动刷新 source.json。
仅更新版本号、发布时间、IPA 直链、体积与更新说明；
图标 URL、Bundle ID、开发者、最低系统等固定字段保留不动。
"""
import json
import os
import re
import sys
import urllib.request

REPO = "Reukix/Reloc"          # 要监控的仓库 owner/name
SOURCE_FILE = "source.json"
API = f"https://api.github.com/repos/{REPO}/releases/latest"

HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "reloc-source-updater",
}


def fetch_latest():
    req = urllib.request.Request(API, headers=HEADERS)
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        # 限流 / 网络抖动时优雅退出，避免 workflow 标红，下次调度再试
        print(f"拉取 Release 失败（跳过本次）：{e}")
        sys.exit(0)


def main():
    with open(SOURCE_FILE, "r", encoding="utf-8") as f:
        source = json.load(f)

    app = source["apps"][0]
    old_version = app.get("version")

    rel = fetch_latest()
    tag = rel.get("tag_name", "").strip()
    version = re.sub(r"^v", "", tag)

    ipa_asset = next(
        (a for a in rel.get("assets", []) if a["name"].lower().endswith(".ipa")),
        None,
    )
    if not ipa_asset:
        print("未在 Release 中找到 .ipa 资产，跳过。")
        sys.exit(0)

    body = (rel.get("body") or "").strip()
    # 去掉 Markdown 标题符号，保留纯文本；过长则截断
    body = re.sub(r"^#+\s*", "", body, flags=re.M)
    if len(body) > 1200:
        body = body[:1200].rstrip() + "…"

    app["version"] = version
    app["versionDate"] = rel.get("published_at", app.get("versionDate"))
    app["downloadURL"] = ipa_asset["browser_download_url"]
    app["size"] = ipa_asset.get("size", app.get("size"))
    app["versionDescription"] = body

    # 版本未变化：不写文件，避免空提交
    if version == old_version:
        print(f"已是最新版本 {version}，无需更新。")
        return

    with open(SOURCE_FILE, "w", encoding="utf-8") as f:
        json.dump(source, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"已更新源：{old_version} -> {version}")


if __name__ == "__main__":
    main()
