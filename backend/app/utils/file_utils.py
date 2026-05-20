import os
import uuid
from werkzeug.utils import secure_filename


def allowed_file(filename: str, allowed_extensions: set) -> bool:
    """Return True if file has an allowed extension."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed_extensions


def save_uploaded_file(file, upload_dir: str) -> tuple[str, str]:
    """
    Save an uploaded file to upload_dir with a UUID-prefixed name.
    Returns: (saved_path, original_filename)
    """
    original_name = secure_filename(file.filename)
    unique_name = f"{uuid.uuid4().hex}_{original_name}"
    save_path = os.path.join(upload_dir, unique_name)
    file.save(save_path)
    return save_path, original_name


def get_file_size_mb(file_path: str) -> float:
    """Return file size in MB."""
    return os.path.getsize(file_path) / (1024 * 1024)
