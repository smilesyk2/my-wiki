# =============================================
# config.py — 여기서 설정만 바꾸면 됩니다
# =============================================

# LLM 제공자 선택: "anthropic" 또는 "gemini"
LLM_PROVIDER = "anthropic"

# API 키
ANTHROPIC_API_KEY = "sk-ant-여기에입력"
GEMINI_API_KEY = "AI-여기에입력"

# Obsidian iCloud 볼트 경로 (Mac에서 확인 후 수정)
# 기본 경로 예시:
OBSIDIAN_VAULT_PATH = "/Users/yourname/Library/Mobile Documents/iCloud~md~obsidian/Documents/MyVault"

# 벡터 DB 저장 경로 (변경 불필요)
CHROMA_DB_PATH = "./chroma_db"

# 검색 시 참고할 메모 개수
TOP_K = 3

# 서버 포트
PORT = 8501


def get_llm():
    if LLM_PROVIDER == "anthropic":
        from llm.anthropic_llm import ClaudeLLM
        return ClaudeLLM(ANTHROPIC_API_KEY)
    elif LLM_PROVIDER == "gemini":
        from llm.gemini_llm import GeminiLLM
        return GeminiLLM(GEMINI_API_KEY)
    else:
        raise ValueError(f"지원하지 않는 LLM: {LLM_PROVIDER}")
