import os
from langchain_chroma import Chroma
from langchain_community.embeddings import SentenceTransformerEmbeddings

def check_db():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    persist_path = os.path.join(current_dir, "..", "chroma_db")
    
    # 1. 確保資料夾存在
    if not os.path.exists(persist_path):
        print(f"❌ 錯誤：找不到資料庫路徑 {persist_path}")
        return

    # 2. 初始化嵌入模型
    embedding_function = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")
    
    # 3. 嘗試載入現有資料庫
    try:
        db = Chroma(persist_directory=persist_path, embedding_function=embedding_function)
        # 這裡是最重要的測試：查看資料庫中有多少個 Document
        count = db._collection.count()
        print(f"✅ 資料庫連接成功！")
        print(f"📊 目前資料庫中存有 {count} 個區塊 (chunks)。")
    except Exception as e:
        print(f"❌ 無法讀取資料庫，錯誤訊息: {e}")

if __name__ == "__main__":
    check_db()