import importlib.metadata
import re
import sys
import tomllib
from pathlib import Path


_EXE_VERSION_RE = re.compile(
    r"[_-](v?\d+\.\d+(?:\.\d+)*(?:-[0-9A-Za-z.-]+)?)(?:\s*\(\d+\))?$",
    re.IGNORECASE,
)


def _normalize_version(raw: str) -> str:
    val = raw.strip()
    if not val:
        return "unknown"
    return val if val.lower().startswith("v") else f"v{val}"


def extract_version_from_exe_path(exe_path: str) -> str | None:
    """Extract a release version tag (e.g. 'v1.0.6') from a distributed executable path."""
    stem = Path(exe_path).stem
    match = _EXE_VERSION_RE.search(stem)
    if not match:
        return None
    return _normalize_version(match.group(1))


def get_app_version() -> str:
    """Resolve the application version from the running exe filename, embedded build tag, or package metadata."""
    if getattr(sys, "frozen", False):
        exe_version = extract_version_from_exe_path(sys.executable)
        if exe_version:
            return exe_version

    try:
        from boresight._version import __version__  # type: ignore[import-not-found]

        if __version__:
            return _normalize_version(__version__)
    except ImportError:
        pass

    try:
        return _normalize_version(importlib.metadata.version("boresight-mtf-tool"))
    except importlib.metadata.PackageNotFoundError:
        pass

    pyproject_path = Path(__file__).resolve().parents[3] / "pyproject.toml"
    if pyproject_path.is_file():
        try:
            with pyproject_path.open("rb") as fh:
                data = tomllib.load(fh)
            project_version = data.get("project", {}).get("version")
            if project_version:
                return _normalize_version(str(project_version))
        except (OSError, tomllib.TOMLDecodeError):
            pass

    return "unknown"
