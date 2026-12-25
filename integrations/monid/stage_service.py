"""Stage a dual-version service in a new folder without editing either repo."""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LEGACY_COMMIT = "e2c5b21ab058850f1e99cd00ccf92b6b5468b38f"
ENTRYPOINT = '''"""Preserve the old HTTP contract while the new panel service is evaluated."""

from legacy import app
from panel.api import router, panels

app.title = "AIpersona · Synthetic consumer panels"
app.version = "2.0.0"
app.description = (
    "Use v2 for panel counts. The earlier v1 routes return seeded demo values "
    "and do not read the panels."
)
for route in app.routes:
    if route.path.startswith("/v1/"):
        route.deprecated = True
panels()  # Fail startup if the runtime data is missing or incomplete.
app.include_router(router)
'''
DOCKERFILE = """FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py legacy.py ./
COPY panel/ ./panel/
USER 10001:10001
CMD ["sh","-c","exec uvicorn app:app --host 0.0.0.0 --port ${PORT:-8000}"]
"""


def stage(source: Path, destination: Path):
    # Use the reviewed Git object, never arbitrary files from the local checkout.
    legacy = subprocess.check_output(
        ["git", "-C", str(source), "show", f"{LEGACY_COMMIT}:app.py"]
    )
    if destination.exists():
        raise FileExistsError("Choose a new output directory")
    subprocess.run([sys.executable, "-m", "panel.build"], cwd=ROOT, check=True)
    destination.mkdir()
    (destination / "panel").mkdir()
    for name in ("__init__.py", "model.py", "api.py", "rows.csv"):
        shutil.copyfile(ROOT / "panel" / name, destination / "panel" / name)
    shutil.copyfile(ROOT / "panel/requirements.txt", destination / "requirements.txt")
    (destination / "legacy.py").write_bytes(legacy)
    (destination / "app.py").write_text(ENTRYPOINT, encoding="utf-8")
    (destination / "Dockerfile").write_text(DOCKERFILE, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Local aipersona-api Git clone")
    parser.add_argument("destination", type=Path, help="New service build directory")
    args = parser.parse_args()
    stage(args.source, args.destination)
    print(f"Staged {args.destination}. Nothing was deployed.")
