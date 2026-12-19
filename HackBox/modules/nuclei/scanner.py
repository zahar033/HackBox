import shutil
from typing import Iterable, Optional

from .profiles import get_profile


def is_installed(binary: str = "nuclei") -> bool:
    return shutil.which(binary) is not None


def build_command(
    target: str,
    profile_id: str,
    severities: Iterable[str],
    binary: str = "nuclei",
    templates_dir: Optional[str] = None,
    rate_limit: Optional[int] = None,
    timeout: Optional[int] = None,
    extra_args: Optional[Iterable[str]] = None,
):
    if not target:
        raise ValueError("Ціль не вказана")

    profile = get_profile(profile_id)
    args = ["-target", target, "-jsonl", "-silent"]

    tags = profile.get("tags") or []
    if tags:
        args += ["-tags", ",".join(tags)]

    severities = list(severities or [])
    if severities:
        args += ["-severity", ",".join(severities)]

    if templates_dir:
        args += ["-templates", templates_dir]

    if rate_limit:
        args += ["-rate-limit", str(rate_limit)]

    if timeout:
        args += ["-timeout", str(timeout)]

    if extra_args:
        args += list(extra_args)

    return binary, args
