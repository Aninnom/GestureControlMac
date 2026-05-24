"""
MediaPipe Tasks API에 필요한 모델 파일을 다운로드.

MediaPipe 0.10 후반부터 legacy `mp.solutions` API가 제거되고
Tasks API로 통합됐다. Tasks API는 모델 파일(.task)을 패키지에
내장하지 않고 별도 다운로드 방식을 사용한다.

사용법:
    python scripts/download_models.py
"""
from __future__ import annotations

import sys
import urllib.request
from pathlib import Path


# (filename, url, expected_min_size_bytes) — 사이즈 검증으로 다운로드 실패 감지
MODELS: list[tuple[str, str, int]] = [
    (
        "hand_landmarker.task",
        "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task",
        3_000_000,  # ~7MB 정도지만 최소 3MB는 되어야 정상
    ),
]


def download(url: str, dest: Path) -> int:
    """파일 다운로드. 반환: 받은 바이트 수."""
    with urllib.request.urlopen(url, timeout=60) as response, dest.open("wb") as f:
        data = response.read()
        f.write(data)
        return len(data)


def main() -> int:
    # 프로젝트 루트의 models/ 폴더에 저장
    models_dir = Path(__file__).resolve().parent.parent / "models"
    models_dir.mkdir(exist_ok=True)

    print("=" * 60)
    print(" MediaPipe Tasks API 모델 다운로드")
    print("=" * 60)
    print(f" 저장 경로: {models_dir}")
    print("-" * 60)

    failed = 0
    for filename, url, min_size in MODELS:
        dest = models_dir / filename

        if dest.exists() and dest.stat().st_size >= min_size:
            size_kb = dest.stat().st_size / 1024
            print(f"  [SKIP] {filename} 이미 존재 ({size_kb:.1f} KB)")
            continue

        print(f"  [DL]   {filename}")
        print(f"         ← {url}")
        try:
            size = download(url, dest)
            if size < min_size:
                print(f"  [FAIL] 파일 크기가 너무 작음 ({size} bytes). 다운로드 실패 추정.")
                dest.unlink(missing_ok=True)
                failed += 1
            else:
                print(f"  [OK]   저장됨 ({size / 1024:.1f} KB)")
        except Exception as e:
            print(f"  [FAIL] {type(e).__name__}: {e}")
            failed += 1

    print("-" * 60)
    if failed == 0:
        print(" ✅ 모든 모델 다운로드 완료")
        return 0
    else:
        print(f" ⚠️  {failed}개 실패 — 위 메시지 확인")
        return 1


if __name__ == "__main__":
    sys.exit(main())
