"""Re-download the Valo.Data OpenAPI document and regenerate `src/valotcg/models.py`.

Usage:
    uv run python scripts/regenerate.py            # download, then generate
    uv run python scripts/regenerate.py --offline  # generate from the pinned openapi.json
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent
SPEC_URL = "https://api.valotcg.com/data/v1/openapi.json"
SPEC_PATH = ROOT / "openapi.json"
MODELS_PATH = ROOT / "src" / "valotcg" / "models.py"
# Request bodies keep strict enums; every other model is parsed from responses.
REQUEST_MODELS = {"BatchRequest", "CompareRequest"}
LITERAL = re.compile(r"Literal\[([^\]]*)\]")


def download_spec() -> None:
    response = httpx.get(SPEC_URL, timeout=30, follow_redirects=True)
    response.raise_for_status()
    spec = response.json()
    SPEC_PATH.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"openapi.json updated (API version {spec['info']['version']}, {len(spec['paths'])} paths)")


def generate_models() -> None:
    command = [
        "datamodel-codegen",
        "--input",
        str(SPEC_PATH),
        "--input-file-type",
        "openapi",
        "--output",
        str(MODELS_PATH),
        "--output-model-type",
        "pydantic_v2.BaseModel",
        "--target-python-version",
        "3.10",
        "--use-standard-collections",
        "--use-union-operator",
        "--use-schema-description",
        "--field-constraints",
        "--use-double-quotes",
        "--enum-field-as-literal",
        "all",
        "--disable-timestamp",
        "--formatters",
        "ruff-format",
        "--custom-file-header",
        '"""Pydantic models generated from openapi.json by scripts/regenerate.py. Do not edit by hand."""',
    ]
    subprocess.run(command, check=True, cwd=ROOT)
    make_responses_lenient()
    # Normalise with the project's ruff settings so the output is stable across runs.
    subprocess.run(
        ["ruff", "check", "--select", "I", "--fix", "--quiet", str(MODELS_PATH)], check=True, cwd=ROOT
    )
    subprocess.run(["ruff", "format", "--quiet", str(MODELS_PATH)], check=True, cwd=ROOT)
    print(f"{MODELS_PATH.relative_to(ROOT)} regenerated")


def make_responses_lenient() -> None:
    """Forward compatibility: response enums also accept any string, so a value added by the API
    parses instead of failing. Unknown fields are ignored (pydantic default) or kept (`extra="allow"`)."""
    blocks = re.split(r"(?m)^(?=class )", MODELS_PATH.read_text(encoding="utf-8"))
    out = []
    for block in blocks:
        name = re.match(r"class (\w+)", block)
        if name and name.group(1) not in REQUEST_MODELS:
            block = LITERAL.sub(lambda m: f"Literal[{m.group(1)}] | str", block)
        if 'extra="forbid"' in block:
            raise SystemExit("extra='forbid' in generated models: responses must stay forward compatible")
        out.append(block)
    MODELS_PATH.write_text("".join(out), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--offline", action="store_true", help="skip the download and use the pinned openapi.json"
    )
    args = parser.parse_args()
    if not args.offline:
        download_spec()
    generate_models()
    return 0


if __name__ == "__main__":
    sys.exit(main())
