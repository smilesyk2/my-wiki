# 나의 LLM Wiki

iPhone/iPad의 Obsidian 메모를 기반으로 어디서든 질문할 수 있는 개인 Wiki입니다.

---

## 설치 방법

### 1. Python 가상환경 생성 및 패키지 설치

```bash
cd my-wiki
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. config.py 수정

```python
# LLM 선택: "anthropic" 또는 "gemini"
LLM_PROVIDER = "anthropic"

# API 키 입력
ANTHROPIC_API_KEY = "sk-ant-..."

# Obsidian 볼트 경로 입력 (Mac 터미널에서 아래 명령어로 확인)
# ls ~/Library/Mobile\ Documents/iCloud~md~obsidian/Documents/
OBSIDIAN_VAULT_PATH = "/Users/yourname/Library/Mobile Documents/iCloud~md~obsidian/Documents/MyVault"
```

### 3. 서버 실행

```bash
chmod +x start_wiki.sh
./start_wiki.sh
```

### 4. Tailscale 설정 (외부 접속용)

1. Mac: https://tailscale.com 에서 다운로드 후 로그인
2. iPhone/iPad: App Store에서 Tailscale 설치 후 같은 계정 로그인
3. Mac 터미널에서 IP 확인:
   ```bash
   tailscale ip
   # 예: 100.64.x.x
   ```
4. Safari에서 `http://100.64.x.x:8501` 접속

---

## 사용법

- **질문 입력**: 메모에서 관련 내용을 찾아 AI가 답변
- **🔄 재인덱싱**: 새 메모를 추가했을 때 버튼 클릭
- **참고한 메모 보기**: 어떤 메모를 기반으로 답했는지 확인

---

## LLM 교체

`config.py` 에서 한 줄만 바꾸면 됩니다:

```python
LLM_PROVIDER = "gemini"   # "anthropic" ↔ "gemini"
```

---

## Mac 부팅 시 자동 시작

시스템 설정 → 일반 → 로그인 항목 → `start_wiki.sh` 추가
