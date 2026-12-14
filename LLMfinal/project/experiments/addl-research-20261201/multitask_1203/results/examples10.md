# 근거 기반 해설 학습 데이터 예시 10개 (B 학습, 자동 생성 — `mt_prep.py`)

- 정답 해설은 **정답 5항목과 그 결정적 유도만** 사용한다(Tier1). [Tier2·미검증] 표시는 원시 메타의 미검증 필드다.
- 참조 해설(영어) 문장별 판정은 키워드 규칙 결과다(사람 검수 전).

## 1. 서브 득점 — `20210210-M-Australian_Open-R64-Ugo_Humbert-Nick_Kyrgios_113841_114223`
- 정답 5항목: `{"server": "아래쪽", "shot_count": 1, "last_shot": "서브", "end_phase": "서브 종료", "point_winner": "아래쪽"}` / 원시 마지막 타구: `{"shot_outcome": "winner", "technique": "", "wing": "null", "approach_net": false}`, 원시 타구 수 1
- **학습 정답(한국어 해설):** 아래쪽 선수가 서브를 넣습니다. 서브 한 방으로 끝납니다. 아래쪽 선수의 서브 득점입니다.

| 진술 | 근거 |
|---|---|
| 아래쪽 선수가 서브를 넣습니다. | server |
| 서브 한 방으로 끝납니다. 아래쪽 선수의 서브 득점입니다. | shot_count=1 ∧ point_winner=server ⇒ 서브 득점(에이스·서비스 위너 구분 안 함) |

참조 해설 문장 필터:

- 제외: 영상 밖 정보(점수·경기상황): "Humbert starts his service game at 2-all with a fault."
- 제외: 영상 밖 정보(심리·의도): "He'll want to avoid giving Kyrgios too many looks at a second serve here."

## 2. 더블폴트 — `20200129-M-Australian_Open-QF-Rafael_Nadal-Dominic_Thiem_197662_197848`
- 정답 5항목: `{"server": "아래쪽", "shot_count": 1, "last_shot": "서브", "end_phase": "서브 종료", "point_winner": "위쪽"}` / 원시 마지막 타구: `{"shot_outcome": "unforced-error", "technique": "", "wing": "null", "approach_net": false}`, 원시 타구 수 1
- **학습 정답(한국어 해설):** 아래쪽 선수의 서브로 포인트가 시작됩니다. 서브가 들어가지 않아 위쪽 선수가 포인트를 가져갑니다. 더블폴트입니다.

| 진술 | 근거 |
|---|---|
| 아래쪽 선수의 서브로 포인트가 시작됩니다. | server |
| 서브가 들어가지 않아 위쪽 선수가 포인트를 가져갑니다. 더블폴트입니다. | shot_count=1 ∧ point_winner=receiver ⇒ 더블폴트 |

참조 해설 문장 필터:

- 유지 후보: "And there is the double fault!"
- 제외: 검증 가능 주장 없음: "The changing court position from Nadal perhaps playing on his mind."
- 유지 후보(이름은 위치로 치환 필요): "Thiem tries to force the issue on the second serve and nets it."
- 제외: 영상 밖 정보(점수·경기상황): "A cheap gift makes it 15-all."

## 3. 리턴 실수 — `20210909-W-US_Open-SF-Aryna_Sabalenka-Leylah_Fernandez_202959_203074`
- 정답 5항목: `{"server": "위쪽", "shot_count": 2, "last_shot": "포핸드", "end_phase": "서브 종료", "point_winner": "위쪽"}` / 원시 마지막 타구: `{"shot_outcome": "forced-error", "technique": "ground", "wing": "forehand", "approach_net": false}`, 원시 타구 수 2
- **학습 정답(한국어 해설):** 위쪽 선수의 서브로 포인트가 시작됩니다. 아래쪽 선수의 리턴이 실패하며 위쪽 선수가 포인트를 가져갑니다.

| 진술 | 근거 |
|---|---|
| 위쪽 선수의 서브로 포인트가 시작됩니다. | server |
| 아래쪽 선수의 리턴이 실패하며 위쪽 선수가 포인트를 가져갑니다. | shot_count=2 ∧ point_winner=server ⇒ 리턴 실수 |

참조 해설 문장 필터:

- 유지 후보(이름은 위치로 치환 필요): "Sabalenka goes for the aggressive return down the line but misses the mark!"
- 제외: 검증 가능 주장 없음: "That is a massive hold for Leylah Fernandez."
- 제외: 영상 밖 정보(점수·경기상황): "She navigates the danger and leads 5-4 in the deciding set."
- 제외: 영상 밖 정보(심리·의도): "Now, the immense pressure shifts squarely onto Sabalenka's shoulders to serve to stay in the US Open."

## 4. 리턴 위너 — `20220127-W-Australian_Open-SF-Iga_Swiatek-Danielle_Collins_114961_115052`
- 정답 5항목: `{"server": "아래쪽", "shot_count": 2, "last_shot": "포핸드", "end_phase": "랠리 종료", "point_winner": "위쪽"}` / 원시 마지막 타구: `{"shot_outcome": "winner", "technique": "ground", "wing": "forehand", "approach_net": false}`, 원시 타구 수 2
- **학습 정답(한국어 해설):** 아래쪽 선수의 서브로 포인트가 시작됩니다. 위쪽 선수가 포핸드 리턴으로 바로 득점합니다.

| 진술 | 근거 |
|---|---|
| 아래쪽 선수의 서브로 포인트가 시작됩니다. | server |
| 위쪽 선수가 포핸드 리턴으로 바로 득점합니다. | shot_count=2 ∧ point_winner=receiver ⇒ 리턴 위너, last_shot |

참조 해설 문장 필터:

- 제외: 검증 가능 주장 없음: "That is absolutely scorching!"
- 유지 후보(이름은 위치로 치환 필요): "Collins unloads on the inside-out forehand return, leaving Swiatek flat-footed."
- 제외: 영상 밖 정보(점수·경기상황,통계·순위·기록): "That winner brings up two match points—Danielle Collins is on the brink of her first Grand Slam final."

## 5. 랠리 위너 (짧은) — `20220906-W-US_Open-QF-Caroline_Garcia-Cori_Gauff_24506_24688`
- 정답 5항목: `{"server": "위쪽", "shot_count": 3, "last_shot": "백핸드", "end_phase": "랠리 종료", "point_winner": "위쪽"}` / 원시 마지막 타구: `{"shot_outcome": "winner", "technique": "ground", "wing": "backhand", "approach_net": false}`, 원시 타구 수 3
- **학습 정답(한국어 해설):** 위쪽 선수의 서브로 포인트가 시작됩니다. 3구 짧은 랠리가 이어집니다. 마지막은 위쪽 선수의 백핸드 위너입니다.

| 진술 | 근거 |
|---|---|
| 위쪽 선수의 서브로 포인트가 시작됩니다. | server |
| 3구 짧은 랠리가 이어집니다. | shot_count(구간: 1–4 짧음, 5–8 중간, 9+ 긺) |
| 마지막은 위쪽 선수의 백핸드 위너입니다. | last_shot, point_winner, 홀짝(타자=득점자 ⇒ 위너) |

참조 해설 문장 필터:

- 제외: 검증 가능 주장 없음: "Coco Gauff finding the angles!"
- 유지 후보(이름은 위치로 치환 필요): "She handles the deep return and unleashes a backhand inside-out winner that Garcia can only watch."
- 제외: 영상 밖 정보(심리·의도): "That's the quality she needs to stay in this set."

## 6. 랠리 위너 (중간·긴) — `20230126-W-Australian_Open-SF-Aryna_Sabalenka-Magda_Linette_21617_21860`
- 정답 5항목: `{"server": "위쪽", "shot_count": 6, "last_shot": "백핸드", "end_phase": "랠리 종료", "point_winner": "아래쪽"}` / 원시 마지막 타구: `{"shot_outcome": "winner", "technique": "ground", "wing": "backhand", "approach_net": false}`, 원시 타구 수 6
- **학습 정답(한국어 해설):** 위쪽 선수가 서브를 넣습니다. 6구 중간 길이의 랠리가 이어집니다. 마지막은 아래쪽 선수의 백핸드 위너입니다.

| 진술 | 근거 |
|---|---|
| 위쪽 선수가 서브를 넣습니다. | server |
| 6구 중간 길이의 랠리가 이어집니다. | shot_count(구간: 1–4 짧음, 5–8 중간, 9+ 긺) |
| 마지막은 아래쪽 선수의 백핸드 위너입니다. | last_shot, point_winner, 홀짝(타자=득점자 ⇒ 위너) |

참조 해설 문장 필터:

- 제외: 검증 가능 주장 없음: "Stunning redirection from Magda Linette!"
- 유지 후보(이름은 위치로 치환 필요): "She isn't intimidated by the Sabalenka pace; she takes the ball early and changes direction down the line—first off the forehand, then finishes with a laser backhand winner."
- 제외: 검증 가능 주장 없음: "That's how you neutralize power."

## 7. 랠리 강요 실수 (중간·긴) — `20200901-M-US_Open-R128-Andy_Murray-Yoshihito_Nishioka_49848_50050`
- 정답 5항목: `{"server": "위쪽", "shot_count": 5, "last_shot": "포핸드", "end_phase": "랠리 종료", "point_winner": "아래쪽"}` / 원시 마지막 타구: `{"shot_outcome": "forced-error", "technique": "ground", "wing": "forehand", "approach_net": false}`, 원시 타구 수 5
- **학습 정답(한국어 해설):** 위쪽 선수의 서브로 포인트가 시작됩니다. 5구 중간 길이의 랠리가 이어집니다. 위쪽 선수가 포핸드에서 실수하고, 포인트는 아래쪽 선수에게 갑니다.

| 진술 | 근거 |
|---|---|
| 위쪽 선수의 서브로 포인트가 시작됩니다. | server |
| 5구 중간 길이의 랠리가 이어집니다. | shot_count(구간: 1–4 짧음, 5–8 중간, 9+ 긺) |
| 위쪽 선수가 포핸드에서 실수하고, 포인트는 아래쪽 선수에게 갑니다. | last_shot, point_winner, 홀짝(타자≠득점자 ⇒ 실수) |

참조 해설 문장 필터:

- 제외: 검증 가능 주장 없음: "Excellent aggression from Nishioka!"
- 유지 후보(이름은 위치로 치환 필요): "He pins Murray back with a deep return, steps in on the short ball, and rips a backhand approach."
- 유지 후보(이름은 위치로 치환 필요): "Murray is completely rushed and nets the forehand."
- 제외: 영상 밖 정보(점수·경기상황): "Danger signs now at 15-30."

## 8. 랠리 자책 실수 (짧은) — `20240125-W-Australian_Open-SF-Dayana_Yastremska-Qinwen_Zheng_107086_107207`
- 정답 5항목: `{"server": "아래쪽", "shot_count": 3, "last_shot": "포핸드", "end_phase": "랠리 종료", "point_winner": "위쪽"}` / 원시 마지막 타구: `{"shot_outcome": "unforced-error", "technique": "ground", "wing": "forehand", "approach_net": false}`, 원시 타구 수 3
- **학습 정답(한국어 해설):** 아래쪽 선수가 서브를 넣습니다. 3구 짧은 랠리가 이어집니다. 아래쪽 선수의 포핸드가 실수로 이어지며 위쪽 선수가 득점합니다.

| 진술 | 근거 |
|---|---|
| 아래쪽 선수가 서브를 넣습니다. | server |
| 3구 짧은 랠리가 이어집니다. | shot_count(구간: 1–4 짧음, 5–8 중간, 9+ 긺) |
| 아래쪽 선수의 포핸드가 실수로 이어지며 위쪽 선수가 득점합니다. | last_shot, point_winner, 홀짝(타자≠득점자 ⇒ 실수) |

참조 해설 문장 필터:

- 제외: 검증 가능 주장 없음: "And she breaks!"
- 제외: 검증 가능 주장 없음: "Yastremska attacks the second serve again, drilling a deep return down the middle that handcuffs Zheng."
- 제외: 메타 불일치(forced): "The Chinese star forces the error, and we are back on serve at 2–2."

## 9. 12구 이상 — `20230127-M-Australian_Open-SF-Novak_Djokovic-Tommy_Paul_82349_82831`
- 정답 5항목: `{"server": "아래쪽", "shot_count": 12, "last_shot": "백핸드", "end_phase": "랠리 종료", "point_winner": "위쪽"}` / 원시 마지막 타구: `{"shot_outcome": "unforced-error", "technique": "ground", "wing": "backhand", "approach_net": false}`, 원시 타구 수 13
- **학습 정답(한국어 해설):** 아래쪽 선수의 서브로 포인트가 시작됩니다. 12구 이상의 긴 랠리가 이어집니다. 마지막 타구는 백핸드였고, 포인트는 위쪽 선수가 가져갑니다.

| 진술 | 근거 |
|---|---|
| 아래쪽 선수의 서브로 포인트가 시작됩니다. | server |
| 12구 이상의 긴 랠리가 이어집니다. | shot_count(구간: 1–4 짧음, 5–8 중간, 9+ 긺) |
| 마지막 타구는 백핸드였고, 포인트는 위쪽 선수가 가져갑니다. | last_shot, point_winner (12구 이상은 홀짝 불가 → 위너/실수 언급 안 함) |

참조 해설 문장 필터:

- 제외: 검증 가능 주장 없음: "This is a tactical clinic."
- 유지 후보(이름은 위치로 치환 필요): "Djokovic uses the slice to slow the tempo, daring Paul to generate his own pace."
- 유지 후보(이름은 위치로 치환 필요): "They trade blows until Paul attempts the backhand down the line and misses the target."
- 제외: 영상 밖 정보(점수·경기상황): "That error grants Djokovic two break points at 15-40."

## 10. 네트 마무리(Tier2) — `20200911-M-US_Open-SF-Dominic_Thiem-Daniil_Medvedev_108853_109288`
- 정답 5항목: `{"server": "아래쪽", "shot_count": 11, "last_shot": "백핸드", "end_phase": "랠리 종료", "point_winner": "위쪽"}` / 원시 마지막 타구: `{"shot_outcome": "unforced-error", "technique": "volley", "wing": "backhand", "approach_net": false}`, 원시 타구 수 11
- **학습 정답(한국어 해설):** 아래쪽 선수가 서브를 넣습니다. 11구 긴 랠리가 이어집니다. 아래쪽 선수가 백핸드에서 실수하고, 포인트는 위쪽 선수에게 갑니다. 마지막 타구는 네트 앞 발리였습니다.

| 진술 | 근거 |
|---|---|
| 아래쪽 선수가 서브를 넣습니다. | server |
| 11구 긴 랠리가 이어집니다. | shot_count(구간: 1–4 짧음, 5–8 중간, 9+ 긺) |
| 아래쪽 선수가 백핸드에서 실수하고, 포인트는 위쪽 선수에게 갑니다. | last_shot, point_winner, 홀짝(타자≠득점자 ⇒ 실수) |
| 마지막 타구는 네트 앞 발리였습니다. | [Tier2·미검증] rally[-1].technique=volley |

참조 해설 문장 필터:

- 제외: 검증 가능 주장 없음: "Brilliant counter-punching!"
- 유지 후보(이름은 위치로 치환 필요): "Thiem attacks the net, but Medvedev dips the pass low, forcing a difficult half-volley that Thiem can't handle."
- 제외: 영상 밖 정보(점수·경기상황,심리·의도): "The pressure is right back on the Austrian at 15-30."
