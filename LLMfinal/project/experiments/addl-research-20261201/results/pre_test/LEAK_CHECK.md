# 데이터 중복·누수 검사 (ID·경기·구간 기준, test-B 라벨 미열람)

| 세트 | 클립 | 고유 | 경기 |
|---|---|---|---|
| train_A(r1) | 3113 | 3113 | 165 |
| train_B | 6442 | 6442 | 165 |
| train_C | 9539 | 9539 | 165 |
| train_D | 21236 | 21236 | 165 |
| val340 | 340 | 340 | 17 |
| valB | 680 | 680 | 17 |
| test400 | 400 | 400 | 20 |
| test380 | 380 | 380 | 19 |
| testB | 380 | 380 | 19 |

학습 세트 포함 관계: {'train_A(r1)⊂train_B': True, 'train_B⊂train_C': True, 'train_C⊂train_D': True}

| 쌍 | 클립 겹침 | 경기 겹침 |
|---|---|---|
| train_A(r1)|val340 | 0 | 0 |
| train_A(r1)|valB | 0 | 0 |
| train_A(r1)|test400 | 0 | 0 |
| train_A(r1)|test380 | 0 | 0 |
| train_A(r1)|testB | 0 | 0 |
| train_B|val340 | 0 | 0 |
| train_B|valB | 0 | 0 |
| train_B|test400 | 0 | 0 |
| train_B|test380 | 0 | 0 |
| train_B|testB | 0 | 0 |
| train_C|val340 | 0 | 0 |
| train_C|valB | 0 | 0 |
| train_C|test400 | 0 | 0 |
| train_C|test380 | 0 | 0 |
| train_C|testB | 0 | 0 |
| train_D|val340 | 0 | 0 |
| train_D|valB | 0 | 0 |
| train_D|test400 | 0 | 0 |
| train_D|test380 | 0 | 0 |
| train_D|testB | 0 | 0 |
| val340|valB | 0 | 17 |
| val340|test400 | 0 | 0 |
| val340|test380 | 0 | 0 |
| val340|testB | 0 | 0 |
| valB|test400 | 0 | 0 |
| valB|test380 | 0 | 0 |
| valB|testB | 0 | 0 |
| test400|test380 | 380 | 19 |
| test400|testB | 0 | 19 |
| test380|testB | 0 | 19 |

같은 경기 안 프레임 구간 겹침(다른 세트 간): {}

같은 연도·선수 조합의 다른 경기 ID: 9건; 그중 학습↔평가 걸침: ['20190121-W-Australian_Open-R16-Serena_Williams-Simona_Halep', '20200131-M-Australian_Open-SF-Dominic_Thiem-Alexander_Zverev', '20230716-M-Wimbledon-F-Novak_Djokovic-Carlos_Alcaraz', '20250907-M-US_Open-F-Jannik_Sinner-Carlos_Alcaraz']
세트 내부 중복: {'train_A(r1)': 0, 'train_B': 0, 'train_C': 0, 'train_D': 0, 'val340': 0, 'valB': 0, 'test400': 0, 'test380': 0, 'testB': 0}
프레임 내용(png SHA-256) 세트 간 중복: {"frames_hashed": 279828, "pairs": {}}
test-B 준비(ID 기준): {'ids': 380, 'video_present': 380, 'frames_in_pool_manifest': 380, 'labels_file_opened': False}

**판정: 누수 없음**
