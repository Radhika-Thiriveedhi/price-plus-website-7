import os
import uuid
from flask import current_app
from werkzeug.utils import secure_filename


def allowed_file(filename: str, allowed_extensions=None) -> bool:
    if not filename or "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    allowed = allowed_extensions or current_app.config.get(
        "ALLOWED_IMAGE_EXTENSIONS", {"png", "jpg", "jpeg", "webp", "gif"}
    )
    return ext in allowed


def save_uploaded_file(file_storage, subfolder: str, prefix: str = "file", allow_pdf: bool = False):
    """Safely persist an uploaded image or receipt file and return stored filename."""
    if not file_storage or not getattr(file_storage, "filename", None):
        return None
    allowed = (
        current_app.config.get("ALLOWED_DOCUMENT_EXTENSIONS")
        if allow_pdf
        else current_app.config.get("ALLOWED_IMAGE_EXTENSIONS")
    )
    if not allowed_file(file_storage.filename, allowed):
        return None

    original = secure_filename(file_storage.filename)
    ext = original.rsplit(".", 1)[1].lower()
    unique_name = f"{prefix}_{uuid.uuid4().hex[:10]}.{ext}"
    upload_root = current_app.config["UPLOAD_ROOT"]
    target_dir = os.path.join(upload_root, subfolder)
    os.makedirs(target_dir, exist_ok=True)
    file_storage.save(os.path.join(target_dir, unique_name))
    return unique_name


def sanitize_search_query(query: str) -> str:
    return " ".join((query or "").split())[:100].strip()


def validate_positive_price(price_val) -> float:
    try:
        val = round(float(price_val), 2)
    except (TypeError, ValueError):
        raise ValueError("Price must be a valid number.")
    if val <= 0 or val > 1_000_000:
        raise ValueError("Price must be greater than zero and realistic.")
    return val



def resolve_safe_file(directory: str, filename: str):
    """Return resolved path inside directory only when filename stays strictly within bounds."""
    if not filename:
        return None
    root = os.path.realpath(directory)
    target = os.path.realpath(os.path.join(root, filename))
    if not target.startswith(root + os.sep):
        return None
    if not os.path.isfile(target):
        return None
    return target



def sanitize_csv_cell(value) -> str:
    """Neutralize spreadsheet formula triggers (=, +, -, @, tab, cr) in CSV cells."""
    if value is None:
        return ""
    text = str(value)
    if text and text[0] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + text
    return text



def validate_pincode(pincode: str) -> bool:
    clean = (pincode or "").strip()
    return clean.isalnum() and 4 <= len(clean) <= 12


def normalize_sku(sku: str):
    clean = "".join(ch for ch in (sku or "").strip().upper() if ch.isalnum() or ch in ("-", "_"))
    return clean[:64] or None



def build_export_filename(prefix: str, item_id: int, ext: str = "csv") -> str:
    """Build sanitized download filename for comparison and history exports."""
    clean_prefix = secure_filename(prefix or "export") or "export"
    clean_ext = "".join(ch for ch in (ext or "csv").lower() if ch.isalnum()) or "csv"
    return f"{clean_prefix}_{int(item_id)}.{clean_ext}"
