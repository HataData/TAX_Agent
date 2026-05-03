import streamlit as st
from src.utils.handlers import save_uploaded_file, save_result_file
from src.utils.translator import load_lang
from src.utils.tax_classifier import classify_expense_with_ai

# --- 設定與樣式 ---
def set_style_config():
    if 'text_theme' not in st.session_state:
        st.session_state.text_theme = "Classic"

    theme_colors = {"Classic": "#FF4B4B", "Elegant": "#FF7F50"}
    current_color = theme_colors[st.session_state.text_theme]

    st.markdown(f"""
        <style>
        .stAlert {{ color: {current_color} !important; }}
        .custom-red-text {{ color: {current_color} !important; font-weight: bold; }}
        </style>
    """, unsafe_allow_html=True)
    return current_color

def show_theme_toggle():
    with st.sidebar:
        st.subheader("介面設定")
        # 修正 toggle 的邏輯，使其能正確反應 session_state
        is_elegant = st.toggle("切換顯示風格 (經典/柔和)", value=(st.session_state.text_theme == "Elegant"))
        st.session_state.text_theme = "Elegant" if is_elegant else "Classic"

# --- 頁面邏輯 ---
def render_ui():
    st.set_page_config(page_title="TaxAgent", layout="wide")
    
    # 1. 初始化狀態
    if 'lang' not in st.session_state:
        st.session_state.lang = 'zh'
    if 'region' not in st.session_state:
        st.session_state.region = 'Canada'
        
    set_style_config()
    show_theme_toggle()
    
    # 2. 側邊欄導航
    st.sidebar.title("TaxAgent")

    # --- 地區選擇 ---
    regions = ["Canada", "Hong Kong", "Taiwan", "Japan", "Korea", "USA", "UK"]
    region_choice = st.sidebar.selectbox(
        "Region / 地區",
        options=regions,
        index=regions.index(st.session_state.region),
        key="region_select_box"
    )
    if region_choice != st.session_state.region:
        st.session_state.region = region_choice
        st.rerun()

    # --- 語言選擇 (修復同步問題) ---
    lang_map = {"en": "English", "fr": "Français", "zh": "中文", "ja": "日本語", "ko": "한국어"}
    lang_options = list(lang_map.keys())
    lang_choice = st.sidebar.selectbox(
        "Language / 語言", 
        options=lang_options,
        format_func=lambda x: lang_map[x],
        index=lang_options.index(st.session_state.lang),
        key="lang_select_box"
    )
    if lang_choice != st.session_state.lang:
        st.session_state.lang = lang_choice
        st.rerun()

    texts = load_lang(st.session_state.lang)
    
    # 3. 核心路由定義
    pages = {
        texts.get("UPLOAD", "收據加載"): show_upload_page,
        texts.get("CHECKLIST", "報稅清單"): show_checklist_page,
        texts.get("LAW", "稅務法律"): show_law_page,
        texts.get("INSPECTION", "文件檢查"): lambda t, r: st.write(texts.get("INSPECTION_CONTENT", "功能開發中...")),
        "AI 費用分類助手": show_ai_assistant,
    }
    
    st.sidebar.markdown("---")
    # 確保 radio 的選擇也能觸發正確的頁面
    selected_page_name = st.sidebar.radio(texts.get("MENU", "功能選單"), list(pages.keys()))
    
    # 4. 渲染頁面
    st.title(f"🔍 {selected_page_name} ({st.session_state.region})")
    st.markdown("---")
    
    # 執行對應函數，並傳入 texts 與 region
    current_function = pages[selected_page_name]
    current_function(texts, st.session_state.region)

# --- 各頁面內容函數 ---

def show_ai_assistant(texts, region):
    st.subheader(f"🤖 AI 費用分類助手 ({region} 稅務優化)")
    
    with st.form("expense_input_form"):
        desc = st.text_input("費用描述 (例如: AWS H100 GPU Instance)")
        amt = st.number_input("金額", min_value=0.0)
        submitted = st.form_submit_button("分類並分析")
        
    if submitted:
        with st.spinner("Ollama 正在判斷..."):
            result = classify_expense_with_ai(desc, amt)
            st.json(result)
            save_result_file(str(result), f"expense_{desc[:5]}.json")
            st.success("已存檔")

def show_upload_page(texts, region):
    uploaded_files = st.file_uploader(texts.get("SELECT_FILE", "選擇文件"), accept_multiple_files=True, type=['pdf', 'jpg', 'png'], key="file_uploader")
    if uploaded_files:
        for file in uploaded_files:
            save_path = save_uploaded_file(file)
            st.success(f"✅ {texts.get('SAVED', '已成功儲存')}: {file.name}")

def show_checklist_page(texts, region):
    # --- 香港地區專屬 BIR60 邏輯 ---
    if region == "Hong Kong":
        st.subheader("BIR60 - 個別人士報稅表 (Individual Tax Return)")
        with st.form("hk_bir60_form"):
            st.markdown("### 第一部分：薪俸稅 (Salaries Tax)")
            st.text_input("納稅人姓名 (Name of Taxpayer)", key="hk_name")
            st.text_input("香港身份證號碼 (HKID)", key="hk_id")
            st.number_input("該年度總入息 (Total Income from Employer)", min_value=0)
            
            st.markdown("### 第二部分：物業稅 / 個人入息課稅")
            st.checkbox("是否申請個人入息課稅？ (Personal Assessment)", key="hk_pa")
            
            if st.form_submit_button("暫存 BIR60 資料"):
                st.success("香港稅務資料已記錄")
        return # 結束函數，不顯示下方的加拿大 Tab

    # --- 其他地區 (預設為原本的加拿大格式) ---
    st.subheader(texts.get("CHECKLIST", "報稅清單"))
    tabs = st.tabs(["稅務資訊", texts.get("PERSONAL_INFO", "個人資訊"), texts.get("CHILDREN_INFO", "孩子資訊"), "自雇人士", "房租收入", "海外資產"])
    tab1, tab2, tab3, tab4, tab5, tab6 = tabs

    with tab1:
        with st.form("tax_combined_form"):
            st.markdown("### 稅務狀況問卷")
            st.radio("Did you purchase a real property in 2024?", ["No", "Yes"], key="tax_q1")
            st.radio(f"Are you a {region} Citizen?", ["No", "Yes"], key="tax_q2")
            st.markdown("### 稅單 (Tax Slips)")
            slips = ["T4/T4A", "T3/T5/T5008", "T2202", "RRSP", "Medical", "Childcare", "Donation"]
            for slip in slips:
                st.checkbox(slip, key=f"slip_{slip}")
            st.form_submit_button("保存稅務資料")

    with tab2:
        with st.form("personal_form"):
            col1, col2 = st.columns(2)
            with col1:
                st.text_input("First Name / 名", key="p_fname")
            with col2:
                st.text_input("Last Name / 姓", key="p_lname")
            st.form_submit_button("保存個人資料")

    with tab3:
        with st.form("children_form"):
            st.text_input("First Name / 名", key="c_fname")
            st.form_submit_button("保存孩子資料")

    with tab4:
        with st.form("self_employed_form"):
            st.markdown("### 營業支出 (Business Expenses)")
            st.text_input("Business income", key="se_biz_income")
            st.form_submit_button("保存自雇資料")

    with tab5:
        with st.form("rental_form"):
            st.text_input("Rental Income / 房租收入", key="rental_income")
            st.form_submit_button("保存房租資料")

    with tab6:
        with st.form("foreign_form"):
            st.radio("Foreign property more than $100,000?", ["No", "Yes"], key="for_q1")
            st.form_submit_button("保存海外資產資料")

def show_law_page(texts, region):
    st.subheader(f"⚖️ {region} 稅務法律指南")
    if region == "Canada":
        with st.expander("個人所得稅"): st.write("累進稅率，4月30日前申報。")
        with st.expander("海外資產"): st.write("超過$100,000需申報T1135。")
    elif region == "Hong Kong":
        with st.expander("薪俸稅率"): st.write("標準稅率 15% 或累進稅率。")
        with st.expander("申報日期"): st.write("通常於每年5月發出報稅表。")
    else:
        st.info(f"目前尚無 {region} 的詳細法律指南，請諮詢當地會計師。")

if __name__ == "__main__":
    render_ui()