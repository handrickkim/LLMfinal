# 전체 데이터·모델·발표 원본 확보 방법

이 저장소 하나(<https://github.com/handrickkim/LLMfinal>)와 그 Release [`v1-submission`](https://github.com/handrickkim/LLMfinal/releases/tag/v1-submission)로 연구에 쓴 코드, 데이터, 모델, 발표자료를 모두 받을 수 있습니다.

## 1. 무엇이 어디에 있나

| 자료 | 위치 | 공개 형태 |
|---|---|---|
| 코드, 라벨(7,502클립 5항목), 핵심 기록, 발표 공개용 사본 | Git (`LLMfinal/`) | 평문 |
| 모든 실험의 텍스트 기록 4,339파일 (원문 해설 필드 제거) | Release `LLMfinal_public_records.*` | 평문 |
| 영상 클립 23,036개 (최종 7,502 + 그 밖의 실험 15,534) | Release `clips_final.*`, `clips_extra.*` | **암호화** |
| 자체 제작·시연·대용량 평가 영상 240개 | Release `media_other.*` | **암호화** |
| LoRA 어댑터 62개 (최종 `B_s42/epoch2`, 비교 기준 `r1` 포함) | Release `adapters.*` | **암호화** |
| 전체 연구 기록 12,110파일 (TennisVL 원시 주석, 원문 해설 JSONL, 원 대화 기록 포함) | Release `research_tree.*` | **암호화** |
| 실제 발표 원본 39장 (방송 영상 포함) | Release `presentation_original.pptx.enc` | **암호화** |
| 조각별·파일별 SHA-256 목록 | Release `*.PARTS.sha256`, `*.MEMBERS.sha256`, `research_tree.FILES.tsv` | 평문 |
| 모든 Release 자산의 SHA-256 | Git [`reproduce/RELEASE_SHA256SUMS.txt`](../reproduce/RELEASE_SHA256SUMS.txt), Release `SHA256SUMS.txt` | 평문 |
| 기반 모델 Qwen3-VL-4B-Instruct | Hugging Face, revision `ebb281ec70b05090aa6165b016eac8ec08e71b17` | 외부 |
| 프레임 PNG (약 69 GB) | 영상에서 같은 규칙으로 재생성 (`repro.py frames --compare`) | — |

- 암호화 자산은 기존 압축 조각을 다시 압축하지 않고 조각마다 그대로 암호화했습니다.
- 모든 자산은 2 GiB 미만입니다.

## 2. 받는 방법 (GitHub 로그인 불필요)

복호화 비밀번호는 저장소·README·커밋·로그 어디에도 없습니다. 제출자가 교수님께 **별도 경로로** 전달합니다.

```bash
cd LLMfinal
bash reproduce/get_all_data.sh DL DATA            # 비밀번호를 한 번 묻습니다(화면에 표시 안 됨)
# 또는 비밀번호 파일을 지정: bash reproduce/get_all_data.sh DL DATA pw.txt
```

이 스크립트가 하는 일:
1. `repro.py fetch`: Release 자산을 모두 받고, Git에 커밋된 `RELEASE_SHA256SUMS.txt`와 하나씩 비교합니다.
2. `repro.py restore`: 각 조각을 복호화하면서 평문 SHA-256을 `<group>.PARTS.sha256`과 비교합니다. 이어서 결합·해제하고 파일마다 SHA-256을 확인합니다. 발표 원본도 복호화해 SHA-256(`70db15dc…`)을 확인합니다.
3. `repro.py verify-data`: 클립 해시, 라벨 허용값, 분할 간 중복 0, 연구 JSONL 해시를 확인합니다.
4. 공개 기록 묶음을 `DATA/public_records`에 풉니다.

필요한 것과 걸리는 시간:
- 필요한 도구: `python3`, `openssl`(1.1.1 이상), `tar`. Linux, macOS, Windows의 WSL·Git Bash에서 쓸 수 있습니다.
- 디스크: 내려받기 약 56 GB와 복원 약 56 GB.
- 서버에서 이 스크립트 전체를 실행해 보니 약 45분이 걸렸습니다(2026-12-15, 내려받기 약 31 MB/s, 동시 4개). 모든 검사를 통과했습니다. 내려받는 시간은 회선에 따라 다릅니다.

일부만 받으려면 그룹을 지정합니다. 예: `python3 reproduce/repro.py fetch --release DL --groups clips_final,adapters` 다음 `python3 reproduce/repro.py restore --release DL --data DATA --groups clips_final,adapters`.

수동으로 복호화하려면 다음 명령을 씁니다.

```bash
openssl enc -d -aes-256-cbc -pbkdf2 -iter 600000 -md sha256 -in clips_final.tar.part000.enc -out clips_final.tar.part000
sha256sum -c clips_final.PARTS.sha256 --ignore-missing
```

## 3. 암호화와 변조 검증

| 항목 | 방식 |
|---|---|
| 암호 | AES-256-CBC |
| 키 유도 | PBKDF2-HMAC-SHA256, 600,000회, 파일마다 무작위 salt |
| 비밀번호 | 서버에서 난수로 만든 43자(약 256비트). 명령줄 인자로 넘기지 않고 표준입력으로만 전달 |
| 변조 검증 1 | 암호문 SHA-256: Git에 커밋된 목록과 대조 (`fetch`) |
| 변조 검증 2 | 평문 조각 SHA-256: `PARTS.sha256`과 대조 (`restore`) |
| 변조 검증 3 | 파일별 SHA-256: `MEMBERS.sha256` / `FILES.tsv`와 대조 (`restore`) |
| 생성 시 확인 | 암호화 직후 모든 파일을 다시 복호화해 원본 SHA-256과 일치 확인 |

CBC 모드 자체에는 인증 기능이 없습니다. 그래서 변조 검출은 위의 SHA-256 세 단계로 합니다. 1단계 목록은 Git 이력에 고정되어 Release 자산만 바꿔서는 통과할 수 없습니다.

## 4. 데이터 이용 조건과 이 방식의 부합 여부 (검토 의견이며 법률 판단이 아님)

근거 자료: [`project/experiments/addl-research-20261201/DATA_TERMS.md`](../project/experiments/addl-research-20261201/DATA_TERMS.md).

| 조건 | 내용 | 이 방식에서 |
|---|---|---|
| TennisVL 주석 | 학술 연구 전용, 상업·비연구 이용 금지(논문 부록 0.G) | 과제 평가·재현이라는 학술 목적. 부합한다고 판단 |
| 원본 영상 | 저자는 원본 영상을 배포하지 않는다고 밝힘. 권리는 방송사에 있음. 저장소 README는 클립 ZIP 링크를 제공하는 불일치가 있음 | 평문 영상은 공개하지 않음. 누구나 받을 수 있는 것은 암호문뿐이고, 내용을 볼 수 있는 사람은 비밀번호를 받은 평가자로 한정됨 |
| 파인튜닝 모델 공개 | 명시 없음(미확인) | 공개하지 않고 암호화해 평가자에게만 제공 |
| 교수님 제출 기준 | 폴더 `LLMfinal`, 코드·데이터 포함, 재현 가능, 최신 발표자료 | 하나의 GitHub 주소에서 모두 받을 수 있음. 비밀번호 전달이 전제 |

남은 위험:
- 암호문은 누구나 내려받을 수 있습니다. 따라서 비밀번호가 유출되면 사실상 공개 재배포가 됩니다. 비밀번호는 교수님께만 전달하고, 평가가 끝나면 암호화 자산을 내리는 것을 권장합니다.
- 암호화한 자료를 공개 호스팅하는 것이 방송사 권리나 GitHub 이용약관상 "배포"에 해당하는지는 확인하지 않았습니다. 여기 적은 내용은 법률 판단이 아니라 연구 수행자의 해석입니다.
- 이전 원칙("영상·모델을 GitHub에 두지 않음", `DATA_TERMS.md`)은 2026-12-15 제출자의 결정으로 "평문은 두지 않고 암호문만 둔다"로 바뀌었습니다.

## 5. 서버에서 확인한 결과

[SUBMISSION_DETAILS §5](SUBMISSION_DETAILS.md#5-검증-결과-2026-12-15-cpu만-사용)를 보십시오.
