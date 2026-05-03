import ollama
import json

def classify_expense_with_ai(expense_description, amount):
    """
    呼叫 Ollama 將單據分類為 CRA 規定的稅務類別
    """
    
    # 這是關鍵的 Prompt：明確告知規則
    prompt = f"""
    你是一個專業的加拿大稅務會計師，專精於科技業與 AI 工程師的稅務申報。
    請分析以下費用並回傳 JSON 格式結果：
    
    費用描述: {expense_description}
    金額: {amount}
    
    分類邏輯:
    1. GPU/Cloud/API (如 AWS, H100): 分類為 'Operating Expense (Business)'
    2. 電腦設備/硬體: 分類為 'Capital Cost Allowance (CCA)'
    3. 網絡/軟體訂閱: 分類為 'Operating Expense (Deductible)'
    
    請回傳以下 JSON 結構，不要包含任何開場白：
    {{
        "category": "分類類別",
        "type": "Operating 或 CCA",
        "reason": "簡單的專業理由",
        "deductible_percentage": "100% 或其他比例"
    }}
    """
    
    response = ollama.chat(model='llama3', messages=[{'role': 'user', 'content': prompt}])
    
    # 清理回應內容 (確保它是純 JSON)
    try:
        content = response['message']['content'].strip()
        # 移除 markdown code block 符號
        if content.startswith("```"):
            content = content.replace("```json", "").replace("```", "").strip()
        return json.loads(content)
    except:
        return {"error": "分類失敗，請確認費用描述"}