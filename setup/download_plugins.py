#!/usr/bin/env python3
"""Download compatible NOXcraft Paper plugins from Modrinth's official API.

Usage:
  python setup/download_plugins.py --core
  python setup/download_plugins.py --all
  python setup/download_plugins.py --version 1.21.1 --core

The script skips projects without a matching Paper/Bukkit/Spigot release.
It never downloads random third-party mirrors or overwrites an existing JAR.
"""
import argparse, json, pathlib, sys, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "setup" / "noxcraft-plugins.json"
OUT = ROOT / "server" / "plugins"

def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "NOXcraftPluginSetup/1.0 (server owner setup)"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", default=None, help="Minecraft version; defaults to manifest version")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--core", action="store_true", help="download only essential plugins")
    group.add_argument("--all", action="store_true", help="download essential and optional plugins")
    args = parser.parse_args()
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    mc = args.version or data["minecraft_version"]
    selected = list(data["essential"])
    if args.all:
        selected += data["optional"]
    OUT.mkdir(parents=True, exist_ok=True)
    ok, skipped = [], []
    for item in selected:
        slug = item["slug"]
        query = urllib.parse.urlencode({"game_versions": json.dumps([mc]), "loaders": json.dumps(["paper", "bukkit", "spigot"])})
        url = f"https://api.modrinth.com/v2/project/{urllib.parse.quote(slug)}/version?{query}"
        try:
            versions = get_json(url)
            versions = [v for v in versions if mc in v.get("game_versions", []) and set(v.get("loaders", [])) & {"paper", "bukkit", "spigot"}]
            if not versions:
                skipped.append((item["name"], "No Modrinth release tagged for " + mc))
                continue
            version = versions[0]
            files = version.get("files", [])
            primary = next((f for f in files if f.get("primary")), files[0] if files else None)
            if not primary or not primary.get("url", "").startswith("https://cdn.modrinth.com/"):
                skipped.append((item["name"], "No official Modrinth primary JAR"))
                continue
            filename = pathlib.Path(primary["filename"]).name
            if not filename.lower().endswith(".jar"):
                skipped.append((item["name"], "Primary file is not a JAR"))
                continue
            destination = OUT / filename
            if destination.exists():
                skipped.append((item["name"], "Already exists: " + filename))
                continue
            request = urllib.request.Request(primary["url"], headers={"User-Agent": "NOXcraftPluginSetup/1.0"})
            with urllib.request.urlopen(request, timeout=90) as response, destination.open("wb") as output:
                output.write(response.read())
            ok.append((item["name"], filename))
            print(f"[DOWNLOADED] {item['name']} -> {filename}")
        except Exception as exc:
            skipped.append((item["name"], str(exc)))
            print(f"[SKIP] {item['name']}: {exc}")
    print("\nDownloaded:", len(ok), "| Skipped:", len(skipped))
    for name, reason in skipped:
        print(f" - {name}: {reason}")
    print("\nIMPORTANT: review the plugin list for duplicate features and dependencies before starting the server.")
    print("Install only plugins compatible with your exact Paper build; back up first.")
    if not ok:
        sys.exit(2)

if __name__ == "__main__":
    main()
