import os
from pathlib import Path
from typing import List, Dict


def load_obsidian_vault(vault_path: str) -> List[Dict]:
    """
    Obsidian 볼트 경로에서 모든 .md 파일을 읽어 반환합니다.
    반환 형식: [{"id": 파일명, "content": 내용, "path": 전체경로}, ...]
    """
    docs = []
    vault = Path(vault_path)

    if not vault.exists():
        raise FileNotFoundError(f"볼트 경로를 찾을 수 없습니다: {vault_path}")

    for md_file in vault.rglob("*.md"):
        try:
            content = md_file.read_text(encoding="utf-8").strip()
            if not content:
                continue
            docs.append({
                "id": md_file.stem,          # 파일명 (확장자 제외)
                "content": content,
                "path": str(md_file.relative_to(vault)),
            })
        except Exception as e:
            print(f"[경고] {md_file} 읽기 실패: {e}")

    print(f"[로더] {len(docs)}개 메모 로드 완료")
    return docs
