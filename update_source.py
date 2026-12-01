#!/usr/bin/env python3
"""
监控多个 GitHub 仓库的最新 Release，自动刷新 source.json 中对应条目。
仅更新版本号、发布时间、IPA 直链、体积与更新说明；
图标 URL、Bundle ID、开发者、最低系统等固定字段保留不动。

新增被监控应用时，在下面 MONITORS 里加一条即可：
  bundle         对应 source.json 里的 bundleIdentifier
  repo           GitHub owner/name
  asset_pattern  从 Release 资产中挑选 IPA 的正则（文件名小写匹配）
"""
import json
import os
import re
import sys
import urllib.request

SOURCE_FILE = "source.json"

# 被监控应用配置
MONITORS = [
    {
        "bundle": "dev.reloc.ios",
        "repo": "Reukix/Reloc",
        "asset_pattern": r"reloc\.ipa$",
    },
    {
        "bundle": "app.local.iPadn",
        "repo": "mengangs/ipadn",
        # 标准版 unsigned，排除精简版 lite
        "asset_pattern": r"(?<!lite-)unsigned\.ipa$",
    },
    {
        "bundle": "cz.kolbi.wqfiles",
        "repo": "kolbicz/WQFiles",
        "asset_pattern": r"wqfiles\.ipa$",
    },
    {
        "bundle": "com.zhangx16.WeBox",
        "repo": "zhangx16/WeBox-for-IOS",
        # 资产名形如 WeBox-0.2.0-unsigned.ipa
        "asset_pattern": r"webox.*unsigned\.ipa$",
    },
]

HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "sideload-source-updater",
}

BODY_LIMIT = 1200


def fetch_latest(repo: str):
    """拉取某仓库最新 Release；失败返回 None（不中断其他仓库）。"""
    api = f"https://api.github.com/repos/{repo}/releases/latest"
    req = urllib.request.Request(api, headers=HEADERS)
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(f"[{repo}] 拉取 Release 失败，跳过：{e}")
        return None


def clean_body(body: str) -> str:
    body = (body or "").strip()
    body = re.sub(r"^#+\s*", "", body, flags=re.M)  # 去掉 Markdown 标题符号
    if len(body) > BODY_LIMIT:
        body = body[:BODY_LIMIT].rstrip() + "…"
    return body


def pick_asset(release: dict, pattern: str):
    rx = re.compile(pattern)
    for asset in release.get("assets", []):
        name = asset["name"].lower()
        if name.endswith(".ipa") and rx.search(name):
            return asset
    # 兜底：取第一个 .ipa
    return next(
        (a for a in release.get("assets", []) if a["name"].lower().endswith(".ipa")),
        None,
    )


def main():
    with open(SOURCE_FILE, "r", encoding="utf-8") as f:
        source = json.load(f)

    apps_by_bundle = {a["bundleIdentifier"]: a for a in source.get("apps", [])}
    changed = False

    for mon in MONITORS:
        bundle, repo, pattern = mon["bundle"], mon["repo"], mon["asset_pattern"]
        app = apps_by_bundle.get(bundle)
        if not app:
            print(f"[{repo}] source.json 中未找到条目 {bundle}，跳过。")
            continue

        release = fetch_latest(repo)
        if not release:
            continue

        tag = release.get("tag_name", "").strip()
        version = re.sub(r"^v", "", tag)

        asset = pick_asset(release, pattern)
        if not asset:
            print(f"[{repo}] Release 中未匹配到 IPA 资产，跳过。")
            continue

        body = clean_body(release.get("body"))
        old_version = app.get("version")

        app["version"] = version
        app["versionDate"] = release.get("published_at", app.get("versionDate"))
        app["downloadURL"] = asset["browser_download_url"]
        app["size"] = asset.get("size", app.get("size"))
        if body:
            app["versionDescription"] = body

        if version == old_version:
            print(f"[{repo}] 已是最新 {version}，无需更新。")
        else:
            print(f"[{repo}] 已更新：{old_version} -> {version}")
            changed = True

    if changed:
        with open(SOURCE_FILE, "w", encoding="utf-8") as f:
            json.dump(source, f, ensure_ascii=False, indent=2)
            f.write("\n")
        print("source.json 已写回。")
    else:
        print("所有应用均为最新，未改动 source.json。")


if __name__ == "__main__":
    main()
