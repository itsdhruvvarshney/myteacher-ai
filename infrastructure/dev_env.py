"""Generate only missing local secrets. Never print or replace existing values."""
import secrets
import sys
from pathlib import Path

target = Path(sys.argv[1] if len(sys.argv)>1 else ".env")
if target.name != ".env" and not target.name.startswith(".env."):
    sys.exit("Choose a local .env file")
existing = target.read_text(encoding="utf-8") if target.exists() else ""
keys = {line.partition("=")[0].strip() for line in existing.splitlines()}
missing = [k for k in ("POSTGRES_PASSWORD", "APP_SECRET", "API_DB_PASSWORD", "WORKER_DB_PASSWORD","OBJECT_SECRET") if k not in keys]
if missing:
    with target.open("a", encoding="utf-8") as output:
        if existing and not existing.endswith("\n"):
            output.write("\n")
        for key in missing:
            output.write(f"{key}={secrets.token_hex(32)}\n")
