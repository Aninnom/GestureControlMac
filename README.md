# GestureControlMac

> macBook 카메라로 손 제스처를 인식해 macOS를 제어하는 데스크탑 앱
> **MediaPipe + PyTorch (MLP + LSTM) + PyQt6**

---

## 프로젝트 개요

손동작 하나로 음악 재생, 볼륨 조절, 데스크탑 전환 같은 macOS 동작을 컨트롤할 수 있는 앱입니다. **정적 제스처**(MLP)와 **동적 제스처**(LSTM) 두 모델을 결합한 이중 구조를 채택했습니다.

ML 파이프라인의 전 과정을 직접 구현하는 것을 목표로 합니다:
**데이터 수집 → 전처리 → 학습 → 평가 → 실시간 추론 → 배포**

---

## 데모

> 구현 후 추가 예정 (GIF / 영상 링크)

---

## 기술 스택

| 영역 | 기술 | 선택 이유 |
| --- | --- | --- |
| 손 랜드마크 | **MediaPipe Hands** | CPU에서 ~30fps, 21개 표준 keypoint, 학습 불필요 |
| 정적 분류기 | **MLP (PyTorch)** | 63차원 특징 벡터에 최적, 빠른 학습/추론 |
| 동적 분류기 | **LSTM (PyTorch)** | 30프레임 시퀀스의 시간 의존성 학습 |
| GUI | **PyQt6 + QSS** | Python 단일 스택, 네이티브 macOS 통합 |
| 시스템 제어 | **pyautogui / pynput** | 크로스 플랫폼 키보드/마우스 자동화 |
| 가속 | **PyTorch MPS** | Apple Silicon GPU 활용 |

---

## 제스처 목록

### 정적 (MLP, 1프레임)
| 제스처 | 액션 |
| --- | --- |
| 손바닥 펼침 | 재생 / 일시정지 |
| 주먹 | idle (아무 동작 없음) |
| V 사인 | 스크린샷 |
| 엄지 위 | 볼륨 업 |
| 엄지 아래 | 볼륨 다운 |
| 검지 하나 | Spotlight 열기 |

### 동적 (LSTM, 30프레임 시퀀스 ≈ 1초)
| 제스처 | 액션 |
| --- | --- |
| 오른쪽 스와이프 | 다음 트랙 / 데스크탑 |
| 왼쪽 스와이프 | 이전 트랙 / 데스크탑 |
| 위 스와이프 | 미션 컨트롤 |
| 아래 스와이프 | 데스크탑 보기 |
| 원 그리기 | 화면 잠금 |
| 흔들기 (wave) | 알림 센터 |

---

## 폴더 구조

```
GestureControlMac/
├── data/
│   ├── static/          # 정적 제스처 데이터 (CSV)
│   └── dynamic/         # 동적 제스처 데이터 (.npy 시퀀스)
├── models/              # 학습된 모델 (.pt)
├── src/
│   ├── preprocess.py    # 손목 기준 좌표 정규화 (공통)
│   ├── capture.py       # MediaPipe + 카메라
│   ├── collector.py     # 데이터 수집 UI
│   ├── train_static.py  # MLP 학습
│   ├── train_dynamic.py # LSTM 학습
│   ├── predictor.py     # 실시간 추론 (슬라이딩 윈도우)
│   ├── actions.py       # macOS 제어 모듈
│   └── app.py           # PyQt6 메인 앱
├── configs/
│   └── mappings.json    # 제스처 ↔ 액션 매핑
├── logs/                # 학습 로그, 추론 로그
├── tests/               # 유닛 테스트
├── requirements.txt
└── README.md
```

---

## 설치 & 실행

### 요구사항
- macOS 13 (Ventura) 이상
- Python 3.12
- Apple Silicon Mac 권장 (MPS GPU 가속)
- 시스템 권한: **카메라 접근**, **접근성 제어**

### 1. 저장소 클론 & 가상환경

```bash
git clone https://github.com/<username>/GestureControlMac.git
cd GestureControlMac

python3.12 -m venv .venv
source .venv/bin/activate

pip install --upgrade pip
pip install -r requirements.txt
```

### 2. MediaPipe 모델 다운로드
MediaPipe 0.10 후반부터 Tasks API로 통합되면서 모델 파일(`.task`)을 별도 다운로드해야 합니다.
```bash
python scripts/download_models.py
```

### 3. macOS 권한 설정
1. **카메라**: 첫 실행 시 자동 요청됨 — 허용
2. **접근성**: 시스템 설정 → 개인정보 보호 및 보안 → 접근성 → 터미널(또는 사용 IDE) 추가

### 4. 실행
```bash
# 데이터 수집
python -m src.collector

# 학습
python -m src.train_static
python -m src.train_dynamic

# 메인 앱
python -m src.app
```

---

## 개발 진행 상황

- [x] 1단계 — 환경 세팅, 폴더 구조
- [ ] 2단계 — MediaPipe 연결 & 랜드마크 시각화 (capture.py)
- [ ] 3단계 — 데이터 수집 도구 (collector.py)
- [ ] 4단계 — MLP 학습 (train_static.py)
- [ ] 5단계 — macOS 제어 모듈 (actions.py)
- [ ] 6단계 — LSTM 학습 (train_dynamic.py)
- [ ] 7단계 — 실시간 추론 통합 (predictor.py)
- [ ] 8단계 — PyQt6 GUI 통합 (app.py)

---

## 라이선스
MIT License
