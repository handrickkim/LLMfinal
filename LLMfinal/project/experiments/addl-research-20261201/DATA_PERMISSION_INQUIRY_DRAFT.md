# Inquiry draft (NOT SENT) — TennisVL data use

Recipients: the TennisExpert / TennisVL authors (contact from the arXiv paper or the GitHub repository LZYAndy/TennisExpert), or the course instructor / university research office.

Fill in before sending: the bracketed fields. Check the contact address on the paper first.

---

**Subject:** Permission inquiry: academic use of TennisVL clips for an undergraduate course project

Dear TennisExpert / TennisVL authors,

I am an undergraduate student at [UNIVERSITY]. As a final project for an LLM course, I am working on automated Korean tennis commentary. The project fine-tunes a vision-language model (Qwen3-VL-4B with QLoRA) on rally-level clips to recognise structured point facts: server, point winner, shot count, last shot and end phase. The work is non-commercial and fits the purpose stated in your paper: academic research in sports video understanding and automated commentary generation.

Before I continue, I would like to confirm how your data may be used.

1. **Video distribution.** Appendix G of your paper (arXiv:2603.13397) says that raw video files are not distributed and that TennisVL provides YouTube URLs. The GitHub README links a Google Drive archive `output_clips.zip` that contains the clips. Is downloading clips from that archive an intended and permitted way to obtain the data for academic research?
2. **Model training.** May the clips and annotations be used to fine-tune a model for non-commercial academic research? I have used about 3,850 clips so far and would like to download about 4,400 more (about 7.8 GB) for training and held-out evaluation.
3. **Results and models.** May I report aggregate evaluation metrics in a course presentation and a private academic portfolio? Could fine-tuned adapter weights be shared in the future, or should they remain private?
4. **Redistribution.** I do not plan to redistribute any video clips, frames or annotation files. Please let me know if there are other conditions I should follow, such as a citation or a specific license for the annotations.

Until I hear from you, I will not download additional clips, publish videos or frames, or release model weights. I will cite your paper in any report that uses the data.

Thank you for releasing TennisVL. I would be grateful for your guidance.

Best regards,
[NAME]
[UNIVERSITY / DEPARTMENT]
[EMAIL]

---

## Points to raise with the course instructor or university (Korean summary)

- **명시된 조건**: 논문 부록 0.G는 "학술 연구 전용, 상업·비연구 금지"이고, 이 프로젝트의 목적과 일치한다. 그러나 정식 라이선스 문서는 없다.
- **확인할 점**:
  - 논문과 README의 영상 배포 방식이 다르다.
  - 영상 권리는 방송사·원 게시자에게 있다.
- **확인 요청 범위**: 비공개 수업 발표에서 집계 지표 사용, 추가 다운로드·학습, 모델 가중치 비공개 유지 원칙.
