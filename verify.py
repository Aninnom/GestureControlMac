"""
설치 검증 스크립트
- 필수 라이브러리 import 확인
- PyTorch MPS(Apple Silicon GPU) 사용 가능 여부 확인
- MediaPipe 모듈 로드 확인

사용법:
    python verify.py
"""
import sys
import platform
from pathlib import Path


def check(name: str, fn):
    """fn()을 실행하고 OK/FAIL을 출력. 실패해도 다음 검사 계속 진행."""
    try:
        result = fn()
        print(f"  [OK]   {name}: {result}")
        return True
    except Exception as e:
        print(f"  [FAIL] {name}: {type(e).__name__}: {e}")
        return False


def main() -> int:
    print("=" * 60)
    print(" GestureControlMac — 환경 검증")
    print("=" * 60)
    print(f" Python   : {sys.version.split()[0]}")
    print(f" Platform : {platform.system()} {platform.release()} ({platform.machine()})")
    print("-" * 60)

    results = []

    # --- 핵심 라이브러리 import 검증 ---
    print("\n[1] 라이브러리 import 검증")
    results.append(check("numpy",        lambda: __import__("numpy").__version__))
    results.append(check("opencv",       lambda: __import__("cv2").__version__))
    results.append(check("mediapipe",    lambda: __import__("mediapipe").__version__))
    results.append(check("torch",        lambda: __import__("torch").__version__))
    results.append(check("torchvision",  lambda: __import__("torchvision").__version__))
    results.append(check("PyQt6",        lambda: __import__("PyQt6.QtCore", fromlist=["QT_VERSION_STR"]).QT_VERSION_STR))
    results.append(check("pyautogui",    lambda: __import__("pyautogui").__version__))
    results.append(check("pynput",       lambda: __import__("pynput").__class__.__module__))
    results.append(check("matplotlib",   lambda: __import__("matplotlib").__version__))
    results.append(check("tqdm",         lambda: __import__("tqdm").__version__))

    # --- PyTorch 디바이스 검증 ---
    print("\n[2] PyTorch 디바이스 검증")
    import torch

    def mps_check():
        if not torch.backends.mps.is_available():
            raise RuntimeError("MPS unavailable (built without MPS or non-Apple Silicon)")
        if not torch.backends.mps.is_built():
            raise RuntimeError("MPS not built into this PyTorch")
        # 실제 작은 연산 한 번 돌려서 확인
        x = torch.randn(3, 3, device="mps")
        y = x @ x.T
        return f"available, test tensor shape={tuple(y.shape)}"

    results.append(check("MPS (Apple Silicon GPU)", mps_check))

    # --- MediaPipe Tasks API (HandLandmarker) 로드 검증 ---
    # MediaPipe 0.10 후반부터 legacy `mp.solutions`가 제거됨 → Tasks API 사용
    print("\n[3] MediaPipe HandLandmarker (Tasks API) 로드")

    def mp_check():
        from mediapipe.tasks import python as mp_python
        from mediapipe.tasks.python import vision as mp_vision

        model_path = Path(__file__).resolve().parent / "models" / "hand_landmarker.task"
        if not model_path.exists():
            raise FileNotFoundError(
                f"{model_path} 없음. 먼저 `python scripts/download_models.py` 실행 필요"
            )

        base_options = mp_python.BaseOptions(model_asset_path=str(model_path))
        options = mp_vision.HandLandmarkerOptions(
            base_options=base_options,
            num_hands=1,
            running_mode=mp_vision.RunningMode.IMAGE,
        )
        detector = mp_vision.HandLandmarker.create_from_options(options)
        detector.close()
        return f"HandLandmarker loaded & closed cleanly ({model_path.stat().st_size / 1024:.1f} KB model)"

    results.append(check("mediapipe.tasks HandLandmarker", mp_check))

    # --- 결과 요약 ---
    print("\n" + "=" * 60)
    passed = sum(results)
    total = len(results)
    if passed == total:
        print(f" ✅ ALL OK — {passed}/{total} 검사 통과")
        print("=" * 60)
        return 0
    else:
        print(f" ⚠️  {passed}/{total} 통과 — 실패 항목을 위에서 확인하세요")
        print("=" * 60)
        return 1


if __name__ == "__main__":
    sys.exit(main())
