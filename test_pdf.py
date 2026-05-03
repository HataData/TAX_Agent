import os
from langchain_chroma import Chroma
from langchain_community.embeddings import SentenceTransformerEmbeddings

def test_retrieval(query):
    # 設定路徑
    current_dir = os.path.dirname(os.path.abspath(__file__))
    persist_path = os.path.join(current_dir, "..", "chroma_db")
    
    # 1. 加載向量資料庫
    embedding_function = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")
    db = Chroma(persist_directory=persist_path, embedding_function=embedding_function)
    
    # 2. 執行檢索 (找出最相關的 3 個片段)
    docs = db.similarity_search(query, k=3)
    
    print(f"\n🔍 針對問題: '{query}'")
    print(f"找到 {len(docs)} 個相關稅務片段:\n")
    
    for i, doc in enumerate(docs):
        print(f"--- 片段 {i+1} (來自: {doc.metadata.get('source', '未知')}) ---")
        print(doc.page_content[:300] + "...") # 印出前 300 字
        print("\n")

if __name__ == "__main__":
    test_retrieval("自雇人士可以抵扣哪些商業支出？")