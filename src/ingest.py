import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_community.embeddings import SentenceTransformerEmbeddings

def ingest_data():
    # 自動定位路徑：取得 src 目錄，再往上找 data/knowledge_base
    current_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(current_dir, "..", "data", "knowledge_base")
    persist_path = os.path.join(current_dir, "..", "chroma_db")

    print(f"正在從此路徑讀取文件: {os.path.abspath(data_path)}")

    # 1. 載入文件
    docs = []
    if not os.path.exists(data_path):
        print(f"錯誤：找不到資料夾 {data_path}")
        return

    for file in os.listdir(data_path):
        if file.endswith(".pdf"):
            file_path = os.path.join(data_path, file)
            print(f"正在載入: {file}")
            loader = PyPDFLoader(file_path)
            docs.extend(loader.load())
    
    if not docs:
        print("沒有找到 PDF 文件，請確認檔案是否已放入 data/knowledge_base")
        return

    # 2. 切塊處理
    print("正在進行文本切分...")
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    splits = text_splitter.split_documents(docs)
    
    # 3. 嵌入與存入 ChromaDB
    print(f"正在將 {len(splits)} 個區塊寫入向量資料庫...")
    embedding_function = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")
    vectorstore = Chroma.from_documents(
        documents=splits, 
        embedding=embedding_function,
        persist_directory=persist_path
    )
    print(f"✅ 成功！知識庫已建立於: {persist_path}")

if __name__ == "__main__":
    ingest_data()