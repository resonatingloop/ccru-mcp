"""Build portable and OpenAI packages from explicit first-party inputs."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import json

root = Path(__file__).resolve().parents[1]
dist = root / "dist"
dist.mkdir(exist_ok=True)
manifest = json.loads((root / "plugin.json").read_text())
config = json.loads((root / "mcp.json").read_text())
assert config["mcpServers"] == {"ccru": {"type":"streamable-http","url":"https://www.ccru.cc/mcp"}}
skill = (root / "skills/ccru/SKILL.md").read_bytes()

for kind in ["portable", "openai"]:
    server = dict(config["mcpServers"]["ccru"])
    if kind == "openai":
        # OpenAI requires direct OAuth metadata in the fixed-endpoint package.
        # The generic 1.0.0 schema rejects vendor extensions on a server.
        server["extensions"] = json.loads((root / "packaging/openai.json").read_text())
    data = {**config, "mcpServers": {"ccru": server}}
    out = dist / f'ccru-{kind}-{manifest["version"]}.zip'
    files = {
        "plugin.json": (root / "plugin.json").read_bytes(),
        "mcp.json": (json.dumps(data, indent=2) + "\n").encode(),
        "skills/ccru/SKILL.md": skill,
    }
    with ZipFile(out,"w") as bundle:
        for path, contents in files.items():
            bundle.writestr(ZipInfo(path), contents, compress_type=ZIP_DEFLATED)
    with ZipFile(out) as check:
        assert check.testzip() is None and check.namelist() == list(files)
    print(out.name)
