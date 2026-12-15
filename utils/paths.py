import os


def project_root():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def tool_dirs():
    """Folders that hold the project's Python + Go tooling, in priority order."""
    root = project_root()
    home = os.path.expanduser("~")
    return [
        os.path.join(root, ".venv", "bin"),
        os.path.join(home, "go", "bin"),
        "/opt/homebrew/bin",
        "/usr/local/bin",
    ]


def tool_path(existing=None):
    parts = []
    for path in tool_dirs():
        if path and path not in parts:
            parts.append(path)
    if existing is None:
        existing = os.environ.get("PATH", "")
    for path in existing.split(os.pathsep):
        if path and path not in parts:
            parts.append(path)
    return os.pathsep.join(parts)


def tool_env(base=None):
    """Copy of the environment with the project's tool folders first on PATH."""
    env = dict(os.environ if base is None else base)
    env["PATH"] = tool_path(env.get("PATH", ""))
    return env
