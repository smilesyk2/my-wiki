import streamlit as st
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import get_llm, OBSIDIAN_VAULT_PATH, CHROMA_DB_PATH, TOP_K
from sources.obsidian import load_obsidian_vault
from rag.retriever import WikiRetriever

# ── 페이지 설정 ──────────────────────────────────────────────
st.set_page_config(
    page_title="나의 Wiki",
    page_icon="🗂️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── 스타일 ───────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@400;600&family=JetBrains+Mono:wght@400&display=swap');

html, body, [class*="css"] {
    font-family: 'Noto Serif KR', serif;
}

.stApp {
    background: #0f0f0f;
    color: #e8e4dc;
}

/* 헤더 */
.wiki-header {
    text-align: center;
    padding: 2.5rem 0 1.5rem;
    border-bottom: 1px solid #2a2a2a;
    margin-bottom: 2rem;
}
.wiki-header h1 {
    font-size: 1.8rem;
    font-weight: 600;
    color: #e8e4dc;
    letter-spacing: 0.05em;
    margin: 0;
}
.wiki-header p {
    color: #666;
    font-size: 0.85rem;
    margin-top: 0.4rem;
}

/* 검색창 */
.stTextInput input {
    background: #1a1a1a !important;
    border: 1px solid #333 !important;
    border-radius: 8px !important;
    color: #e8e4dc !important;
    font-family: 'Noto Serif KR', serif !important;
    font-size: 1rem !important;
    padding: 0.75rem 1rem !important;
}
.stTextInput input:focus {
    border-color: #c9a84c !important;
    box-shadow: 0 0 0 2px rgba(201,168,76,0.15) !important;
}

/* 답변 카드 */
.answer-card {
    background: #161616;
    border: 1px solid #2a2a2a;
    border-left: 3px solid #c9a84c;
    border-radius: 8px;
    padding: 1.5rem;
    margin: 1.2rem 0;
    line-height: 1.9;
    font-size: 0.97rem;
}

/* 참고 메모 카드 */
.ref-card {
    background: #121212;
    border: 1px solid #222;
    border-radius: 6px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.8rem;
}
.ref-title {
    font-size: 0.8rem;
    color: #c9a84c;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-bottom: 0.5rem;
}
.ref-path {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    color: #444;
    margin-bottom: 0.6rem;
}
.ref-content {
    font-size: 0.85rem;
    color: #888;
    line-height: 1.7;
    white-space: pre-wrap;
    max-height: 120px;
    overflow: hidden;
    -webkit-mask-image: linear-gradient(to bottom, black 60%, transparent 100%);
}

/* 버튼 */
.stButton button {
    background: #1a1a1a !important;
    border: 1px solid #333 !important;
    color: #c9a84c !important;
    border-radius: 6px !important;
    font-family: 'Noto Serif KR', serif !important;
    font-size: 0.82rem !important;
}
.stButton button:hover {
    border-color: #c9a84c !important;
    background: #1f1c14 !important;
}

/* 상태 메시지 */
.status-ok {
    font-size: 0.78rem;
    color: #4a7c59;
    text-align: center;
    padding: 0.3rem;
}
.status-err {
    font-size: 0.78rem;
    color: #8b3a3a;
    text-align: center;
    padding: 0.3rem;
}

/* 스피너 색 */
.stSpinner > div {
    border-top-color: #c9a84c !important;
}

/* 히스토리 */
.history-item {
    border-bottom: 1px solid #1e1e1e;
    padding: 0.8rem 0;
}
.history-q {
    font-size: 0.85rem;
    color: #c9a84c;
    margin-bottom: 0.3rem;
}
.history-a {
    font-size: 0.83rem;
    color: #666;
    line-height: 1.6;
}

div[data-testid="stExpander"] {
    background: #121212 !important;
    border: 1px solid #222 !important;
    border-radius: 6px !important;
}
</style>
""", unsafe_allow_html=True)


# ── 리소스 초기화 (캐시) ────────────────────────────────────
@st.cache_resource(show_spinner=False)
def init_resources():
    llm = get_llm()
    retriever = WikiRetriever(CHROMA_DB_PATH)
    docs = load_obsidian_vault(OBSIDIAN_VAULT_PATH)
    retriever.index(docs)
    return llm, retriever, len(docs)


# ── 세션 상태 ────────────────────────────────────────────────
if "history" not in st.session_state:
    st.session_state.history = []


# ── 헤더 ────────────────────────────────────────────────────
st.markdown("""
<div class="wiki-header">
    <h1>🗂️ 나의 Wiki</h1>
    <p>내 메모를 기반으로 답해드립니다</p>
</div>
""", unsafe_allow_html=True)


# ── 리소스 로딩 ──────────────────────────────────────────────
with st.spinner("메모를 불러오는 중..."):
    try:
        llm, retriever, doc_count = init_resources()
        st.markdown(f'<p class="status-ok">✓ {doc_count}개 메모 연결됨</p>', unsafe_allow_html=True)
    except Exception as e:
        st.markdown(f'<p class="status-err">✗ 오류: {e}</p>', unsafe_allow_html=True)
        st.stop()


# ── 검색창 ──────────────────────────────────────────────────
col1, col2 = st.columns([5, 1])
with col1:
    query = st.text_input(
        label="질문",
        placeholder="메모에서 무엇이든 찾아보세요...",
        label_visibility="collapsed",
        key="query_input",
    )
with col2:
    reindex = st.button("🔄 재인덱싱", help="새 메모를 추가했을 때 누르세요")

if reindex:
    with st.spinner("재인덱싱 중..."):
        try:
            docs = load_obsidian_vault(OBSIDIAN_VAULT_PATH)
            retriever.index(docs, force=True)
            st.cache_resource.clear()
            st.success(f"{len(docs)}개 메모 재인덱싱 완료")
        except Exception as e:
            st.error(f"재인덱싱 실패: {e}")


# ── 검색 실행 ────────────────────────────────────────────────
if query:
    with st.spinner("메모에서 찾는 중..."):
        refs = retriever.search(query, top_k=TOP_K)

    if not refs:
        st.warning("관련된 메모를 찾지 못했어요.")
    else:
        context = "\n\n---\n\n".join(
            f"[{r['title']}]\n{r['content']}" for r in refs
        )
        system_prompt = f"""당신은 사용자의 개인 메모를 기반으로 답변하는 어시스턴트입니다.
아래는 사용자가 작성한 메모들입니다. 이 내용을 바탕으로 질문에 답해주세요.
메모에 없는 내용은 "메모에서 찾을 수 없는 내용이에요"라고 알려주세요.
답변은 한국어로 자연스럽게 해주세요.

=== 메모 ===
{context}"""

        with st.spinner("답변 생성 중..."):
            try:
                answer = llm.chat(system=system_prompt, user=query)
            except Exception as e:
                st.error(f"LLM 오류: {e}")
                st.stop()

        # 답변 출력
        st.markdown(f'<div class="answer-card">{answer}</div>', unsafe_allow_html=True)

        # 히스토리 저장
        st.session_state.history.insert(0, {"q": query, "a": answer})

        # 참고 메모
        with st.expander("📎 참고한 메모 보기"):
            for r in refs:
                st.markdown(f"""
<div class="ref-card">
    <div class="ref-title">{r['title']}</div>
    <div class="ref-path">{r['path']}</div>
    <div class="ref-content">{r['content'][:300]}</div>
</div>""", unsafe_allow_html=True)


# ── 히스토리 ────────────────────────────────────────────────
if st.session_state.history:
    st.markdown("---")
    st.markdown('<p style="color:#444; font-size:0.8rem; letter-spacing:0.1em;">이전 질문</p>', unsafe_allow_html=True)
    for item in st.session_state.history[1:6]:  # 최근 5개
        st.markdown(f"""
<div class="history-item">
    <div class="history-q">Q. {item['q']}</div>
    <div class="history-a">{item['a'][:150]}{'...' if len(item['a']) > 150 else ''}</div>
</div>""", unsafe_allow_html=True)
