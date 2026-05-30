#!/bin/bash
# =============================================
# start_wiki.sh — Mac 시작 시 자동 실행 스크립트
# =============================================
# 사용법:
#   chmod +x start_wiki.sh
#   ./start_wiki.sh
#
# Mac 부팅 시 자동 실행하려면:
#   시스템 설정 → 일반 → 로그인 항목 → 이 파일 추가

cd "$(dirname "$0")"

# 가상환경이 있으면 활성화
if [ -d "venv" ]; then
    source venv/bin/activate
fi

echo "Wiki 서버 시작 중..."
echo "접속 주소: http://$(tailscale ip 2>/dev/null | head -1):8501"

streamlit run ui/app.py \
    --server.address 0.0.0.0 \
    --server.port 8501 \
    --server.headless true \
    --browser.gatherUsageStats false
