import os


def env(name: str, default: str = "") -> str:
    return (os.environ.get(name) or default).strip()


def num(name: str, default: int) -> int:
    try:
        return max(0, int(env(name)))
    except ValueError:
        return default


def scrub(text: str) -> str:
    """Never let the E2B key out in an error message."""
    key = env("E2B_API_KEY")
    return text.replace(key, "••••") if key else text
