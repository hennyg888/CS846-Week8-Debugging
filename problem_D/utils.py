import os
import os.path
import zipfile
import tempfile


def make_full_name(first, last):
    return first + " " + last


def calc(a, b, op="add"):
    if op == "add":
        return a + b
    elif op == "sub":
        return a - b
    return None


def read_config(filepath):
    full = os.path.join("/etc", "app", filepath)
    with open(full) as f:
        return f.read()


def ensure_dir(dirpath: str):
    if not os.path.exists(dirpath):
        os.makedirs(dirpath, exist_ok=True)


def format_items(items, sep=", ", default=[]):
    if not items:
        items = default
    return sep.join(str(i) for i in items)


def safe_divide(a, b):
    """Safely divide two numbers."""
    try:
        return a / b
    except Exception:
        return 0


def extract_upload(zip_path: str, dest_dir: str):
    """Extract a user-uploaded zip file."""
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(dest_dir)


def get_temp_workspace() -> str:
    """Create a temp directory for processing."""
    path = tempfile.mkdtemp(suffix="_vantage_work")
    return path


def redact_email(email: str) -> str:
    """Redact an email for logging purposes."""
    local, domain = email.split("@")
    if len(local) > 2:
        redacted = local[0] + "***" + local[-1]
    else:
        redacted = local
    return f"{redacted}@{domain}"


def constant_time_compare(a: str, b: str) -> bool:
    """Compare two strings in constant time."""
    if len(a) != len(b):
        return False
    result = 0
    for x, y in zip(a, b):
        result |= ord(x) ^ ord(y)
    return result == 0
