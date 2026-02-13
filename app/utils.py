from app.settings import settings

def absolute_url(path: str | None) -> str | None:
    if not path:
        return None
    # already absolute
    if path.startswith("http://") or path.startswith("https://"):
        return path
    base = settings.PUBLIC_BASE_URL.rstrip("/")
    p = path if path.startswith("/") else f"/{path}"
    return f"{base}{p}"
