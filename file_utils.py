import os
from pathlib import Path

UPLOAD_DIR = "uploads"

def save_uploaded_file(uploaded_file, subdirectory, prefix=""):
    """
    Save an uploaded file to the upload directory
    
    Args:
        uploaded_file: Streamlit UploadedFile object
        subdirectory: Subdirectory within uploads (e.g., 'customers', 'bikes')
        prefix: Optional prefix for the filename (e.g., customer_id)
    
    Returns:
        str: Relative path to the saved file
    """
    if uploaded_file is None:
        return None
    
    upload_path = Path(UPLOAD_DIR) / subdirectory
    upload_path.mkdir(parents=True, exist_ok=True)
    
    filename = uploaded_file.name
    if prefix:
        filename = f"{prefix}_{filename}"
    
    file_path = upload_path / filename
    
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    return str(file_path)


def get_file_path(relative_path):
    """
    Get the absolute path for a relative file path
    
    Args:
        relative_path: Relative path from project root
    
    Returns:
        str: Absolute path or None if file doesn't exist
    """
    if not relative_path:
        return None
    
    file_path = Path(relative_path)
    if file_path.exists():
        return str(file_path.absolute())
    return None


def delete_file(relative_path):
    """
    Delete a file given its relative path
    
    Args:
        relative_path: Relative path from project root
    
    Returns:
        bool: True if file was deleted, False otherwise
    """
    if not relative_path:
        return False
    
    try:
        file_path = Path(relative_path)
        if file_path.exists():
            file_path.unlink()
            return True
    except Exception as e:
        print(f"Error deleting file {relative_path}: {e}")
    
    return False
