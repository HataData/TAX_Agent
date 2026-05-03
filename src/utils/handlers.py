import os
from pathlib import Path

# 定義根目錄
BASE_DIR = Path(__file__).resolve().parent.parent.parent
OUTPUT_DIR = BASE_DIR / "output"

def ensure_directory(directory_path):
    """確保目錄存在"""
    if not os.path.exists(directory_path):
        os.makedirs(directory_path)
    return directory_path

def save_uploaded_file(file):
    """儲存上傳的收據檔案"""
    target_dir = ensure_directory(BASE_DIR / "uploads")
    file_path = target_dir / file.name
    with open(file_path, "wb") as f:
        f.write(file.getbuffer())
    return str(file_path)

def save_result_file(content, filename, subfolder="reports"):
    """儲存 AI 分析結果，這就是解決 ImportError 的關鍵"""
    target_dir = ensure_directory(OUTPUT_DIR / subfolder)
    file_path = target_dir / filename
    
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)
        
    return str(file_path)