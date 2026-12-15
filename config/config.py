from dotenv import load_dotenv
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Always load the project-local .env, regardless of the current working dir.
load_dotenv(os.path.join(BASE_DIR, "config", ".env"))


def config():
    """
    Load the configuration settings from environment variables or default values.
    Returns a dictionary containing all the necessary configuration values.
    """
    # An empty/absent WATCH_DIR falls back to the folder the project lives in,
    # so a fresh `git clone` works without editing anything.
    watch_dir = os.getenv("WATCH_DIR") or (BASE_DIR + "/")
    if not watch_dir.endswith("/"):
        watch_dir += "/"

    return {
        "WATCH_DIR": watch_dir,
        "DB_NAME": os.getenv("DB_NAME", "watch"),
        "DB_HOST": os.getenv("DB_HOST", "127.0.0.1"),
        "DB_PORT": int(os.getenv("DB_PORT", 27017)),
        "DB_USERNAME": os.getenv("DB_USERNAME") or None,
        "DB_PASSWORD": os.getenv("DB_PASSWORD") or None,
        "AUTH_SOURCE": os.getenv("AUTH_SOURCE", "admin"),
        "WEBHOOK_URL": os.getenv("WEBHOOK_URL", ""),
        "DEBUG": os.getenv("DEBUG", "False").lower() in ["true", "1", "t"],
        "SECRET_KEY": os.getenv("SECRET_KEY", "supersecretkey"),
        # Credit shown in the UI footer (and the API docs contact).
        "AUTHOR_NAME": os.getenv("AUTHOR_NAME") or "AM\u00a1N",
        "AUTHOR_URL": (os.getenv("AUTHOR_URL") or "").strip(),
        # Optional AbuseIPDB browser session (whois scraping is behind Cloudflare).
        "ABUSEIPDB_SESSION": (os.getenv("ABUSEIPDB_SESSION") or "").strip(),
        # Full Cookie header copied from a logged-in browser (may include cf_clearance).
        "ABUSEIPDB_COOKIE": (os.getenv("ABUSEIPDB_COOKIE") or "").strip(),
        # gau passive URL sources and per-request timeout (seconds).
        "GAU_PROVIDERS": (os.getenv("GAU_PROVIDERS") or "wayback,urlscan").strip(),
        "GAU_TIMEOUT": os.getenv("GAU_TIMEOUT", "12"),
    }
