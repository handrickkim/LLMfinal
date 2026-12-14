# 관련 연구 및 참고문헌

- 2026-12-05에 arXiv와 학회 페이지에서 서지 정보를 확인했다. 사용한 모델과 데이터의 출처를 먼저 두었다.
- **[본 연구 사용]**은 이 연구가 실제로 쓴 것이다. **[관련 연구]**는 비교와 배경 설명용이며, 이 연구에서 재현하지 않았다.

## 1. 데이터·모델·학습 기법

1. **[본 연구 사용 — 데이터]** Liu, Z. et al. (2026). *TennisExpert: Towards Expert-Level Analytical Sports Video Understanding.* arXiv:2603.13397.
   - TennisVL 벤치마크: 202개 중계 경기, 약 4만 클립.
   - 저자 모델은 Qwen3-VL-8B 기반이다.
   - 이용 조건은 부록 0.G에 있다(학술 연구 전용). `03_early_model_data/DATA_TERMS.md` 참조.
   - 저장소: https://github.com/LZYAndy/TennisExpert
2. **[본 연구 사용 — 기반 모델]** Qwen Team (2025). *Qwen3-VL Technical Report.* arXiv:2511.21631.
   - 이 연구는 `Qwen/Qwen3-VL-4B-Instruct`를 썼고, 8B는 실행 가능성 시험만 했다.
3. **[본 연구 사용 — 학습 기법]** Dettmers, T., Pagnoni, A., Holtzman, A., & Zettlemoyer, L. (2023). *QLoRA: Efficient Finetuning of Quantized LLMs.* NeurIPS 2023. arXiv:2305.14314.
   - NF4 4비트 양자화와 LoRA 학습의 근거다.
4. **[본 연구 사용 — 학습 기법]** Hu, E. J. et al. (2022). *LoRA: Low-Rank Adaptation of Large Language Models.* ICLR 2022. arXiv:2106.09685.

## 2. 스포츠 영상 해설 생성 (관련 연구)

5. Mkhallati, H., Cioppa, A., Giancola, S., Ghanem, B., & Van Droogenbroeck, M. (2023). *SoccerNet-Caption: Dense Video Captioning for Soccer Broadcasts Commentaries.* arXiv:2304.04565.
   - 축구 중계 해설 데이터셋과 벤치마크다.
6. Rao, J., Wu, H., Liu, C., Wang, Y., & Xie, W. (2024). *MatchTime: Towards Automatic Soccer Game Commentary Generation.* arXiv:2406.18530.
   - 해설과 영상 시각 정렬 문제를 지적하고, 정렬 데이터와 MatchVoice 모델을 제안했다.

## 3. 본 연구와의 관계(발표용 한 줄)
- 위 관련 연구(TennisExpert는 8B 모델, SoccerNet-Caption·MatchTime은 축구 영어 해설)와 비교하면 본 연구의 차이는 다음과 같다.
  - **12 GB GPU 한 장**에서 4B 모델을 QLoRA로 학습했다.
  - 5항목 구조 인식과 **규칙 기반 한국어 해설**을 분리했다.
  - 실제 경기 영상의 업로드 → 분할 → 해설까지 이어지는 서비스를 만들었다.
- TennisVL 원 논문의 수치와 직접 비교하지 않는다. 과제(5항목 추출)와 평가 분할이 다르다.

## 4. 소프트웨어(버전은 `04_training/config.json`, 11-17 환경 기록)
- PyTorch, Hugging Face Transformers, PEFT, bitsandbytes, OpenCV.
- 버전은 서버 환경 `tennis-vlm-env` 기준이다(11-17 기록: torch 2.14.1+cu126, transformers 5.22.2, peft 0.21.3, bitsandbytes 0.50.2).
