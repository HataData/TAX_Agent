import json
import os

def load_lang(lang_code):
    file_path = f"locales/{lang_code}.json"
    
    # 檢查檔案是否存在且不為空
    if not os.path.exists(file_path) or os.path.getsize(file_path) == 0:
        return {"error": "Language file empty or missing"}
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except json.JSONDecodeError:
        return {"error": "Invalid JSON format"}