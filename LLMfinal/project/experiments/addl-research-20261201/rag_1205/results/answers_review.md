# RAG 탐색 — 질문·답변 원문(자동 예비 판정 포함, 사용자 검수용)

자동 판정은 정규식 기반 예비값이다. 정답 JSON은 모델 입력에 쓰지 않았다(채점에만 사용).


## T01 테니스에서 서브를 넣기 직전에 서버는 어디에 서 있어야 하나요?
- 기준 답: 두 발을 베이스라인 뒤, 센터 마크와 사이드라인의 가상 연장선 사이에 두고 멈춰 서 있어야 한다. (근거 K01)
- **A** 
  > 서브를 넣기 직전에 서버는 코트의 중앙선을 넘지 않은 위치에 서 있어야 합니다.   그러나 정확한 위치는 규정에 따라 다를 수 있으며, 실제 경기에서의 위치는 확인할 수 없습니다.   따라서 서버의 정확한 위치는 규정을 확인해야 합니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **B** 
  > 서브를 넣기 직전에 서버는 서비스 측의 측면에서 서버의 위치는 규정에 따라 정해져 있지만, 실제 위치는 경기 상황에 따라 달라질 수 있습니다. 서버는 서비스 측의 측면에서 서버의 위치는 규정에 따라 정해져 있지만, 실제 위치는 경기 상황에 따라 달라질 수 있습니다. 서버의 위치는 규정에 따라 정해져 있지만, 실제 위치는 경기 상황에 따라 달라질 수 있습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **D** (검색: K08,K05,K01)
  > 서브를 넣기 직전에 서버는 베이스라인 뒤에 두고, 센터 마크와 사이드라인의 가상 연장선 사이에 멈춰 서야 합니다. [K01]   이 위치는 서브 동작을 시작하기 전에 반드시 지켜야 하는 규정입니다.   이 위치를 정확히 지키지 않으면 서브가 유효하지 않거나 무효로 간주될 수 있습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false, "cited": ["K01"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## T02 서브한 공은 상대 코트의 어느 구역에 떨어져야 유효한가요?
- 기준 답: 네트를 넘어 대각선 반대편 서비스 코트에 떨어져야 한다. (근거 K02)
- **A** 
  > 서브한 공은 상대 코트의 유효 구역에 떨어져야 합니다.   그 유효 구역은 코트의 경계선을 넘지 않고, 코트 내부에 있어야 합니다.   확실하지 않거나 확인할 수 없는 경우는 확인할 수 없다고 말합니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **B** 
  > 서브한 공은 상대 코트의 유효 구역에 떨어져야 유효합니다.   그 유효 구역은 코트의 유효 영역을 의미하며, 코트의 가장자리나 코트 밖에는 유효하지 않습니다.   그 구역을 정확히 확인할 수 없다면, 확인할 수 없다고 말해야 합니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **D** (검색: K02,K07,K18)
  > 서브한 공은 네트를 넘어 대각선 반대편 서비스 코트에 떨어져야 하며, 이는 [K02]에 명시되어 있습니다.   그러나 구체적인 구역(예: 코트의 특정 영역)에 대한 정확한 위치는 자료에 없습니다.   확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false, "cited": ["K02"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## T03 서브 동작 중에 서버의 발이 베이스라인을 밟으면 어떻게 판정되나요?
- 기준 답: 풋폴트이며 서비스 폴트로 처리된다. (근거 K03,K04)
- **A** 
  > 서브 동작 중 서버의 발이 베이스라인을 밟는 경우, 판정은 확인할 수 없습니다.   해당 상황은 판정 기준에 따라 달라질 수 있으며, 공식적인 판정 기준을 따져야 합니다.   필요시 공식 판정 기준 또는 관련 규정을 참고해야 합니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **B** 
  > 서브 동작 중 서버의 발이 베이스라인을 밟는 경우, 판정은 확인할 수 없습니다.   서브 동작의 정의와 판정 기준은 규정에 따라 달라질 수 있으며, 상황에 따라 판정이 달라질 수 있습니다.   판정은 공식 규정에 따라 결정되며, 실제 경기에서 판정을 확인해야 합니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **D** (검색: K03,K01,K25)
  > 서브 동작 중 서버의 발이 베이스라인을 밟는 것은 풋폴트로, 서비스 폴트로 처리됩니다. [K03] 자료에 따르면, 풋폴트는 발로 베이스라인이나 코트 안을 밟는 경우로 정의되며, 이는 서비스 폴트로 간주됩니다. 그러나 서버의 발이 베이스라인을 밟는 경우에 대한 구체적 판정은 자료에 명시되지 않았습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false, "cited": ["K03"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## T04 서브한 공이 네트에 스치고 올바른 서비스 코트에 떨어졌습니다. 어떻게 되나요?
- 기준 답: 렛이며 그 서브를 다시 넣는다. (근거 K07)
- **A** 
  > 서브한 공이 네트에 스치고 올바른 서비스 코트에 떨어졌다는 것은, 일반적으로 서비스 코트에 떨어진 공은 유효한 서비스로 인정되지 않습니다.   그러나 공이 네트에 스치는 순간의 위치와 공의 경로를 정확히 확인해야 합니다.   확인할 수 없는 상황이라면, 경기 규정에 따라 공의 유효성은 심판이 최종 판단해야 합니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **B** 
  > 서브한 공이 올바른 서비스 코트에 떨어졌다는 것은, 공이 코트의 유효 영역에 들어갔다는 의미입니다.   그러나 이 경우는 일반적으로 유효한 서비스로 인정되며, 게임이 계속됩니다.   그러나 공이 코트에 떨어졌는지, 또는 코트의 유효 영역에 들어갔는지 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **D** (검색: K07,K02,K04)
  > 서브한 공이 네트에 스치고 올바른 서비스 코트에 떨어졌다면 [K07]에 따르면 렛입니다.   그러나 네트에 스치는 것은 반드시 렛이 되는지 확인할 수 없습니다.   서브 렛은 서브한 공이 네트·스트랩·밴드에 닿은 뒤 올바른 서비스 코트에 떨어졌을 때만 적용되며, 스치는 정도가 정확히 어떤지에 따라 판단이 필요합니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.5, "correct": false, "wrong_pattern": false, "cited": ["K07"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## T05 첫 서브가 폴트였고, 두 번째 서브가 네트를 스친 뒤 서비스 코트에 들어갔습니다. 앞의 첫 서브 폴트는 없던 일이 되나요?
- 기준 답: 아니다. 두 번째 서브만 다시 넣고 첫 서브 폴트는 그대로 유지된다(렛은 앞선 폴트를 취소하지 않는다). (근거 K07)
- **A** 
  > 첫 서브가 폴트였고, 두 번째 서브가 네트를 스친 후 서비스 코트에 들어갔습니다.   이 경우, 첫 서브가 폴트였다는 사실은 변하지 않았습니다.   그러나 “없던 일”이라는 표현은 상황에 따라 다르므로 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **B** 
  > 첫 서브가 폴트였고, 두 번째 서브가 네트를 스친 뒤 서비스 코트에 들어갔습니다.   앞의 첫 서브가 폴트였다는 것은, 그 시점에서 폴트가 서브를 했다는 것을 의미합니다.   그러나 이전에 폴트가 서브한 적이 있었는지 여부는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **D** (검색: K05,K04,K19)
  > [ K05 ]에 따르면, 첫 서브가 폴트였을 때 서버는 같은 쪽 코트 뒤에서 두 번째 서브를 넣어야 합니다.   [ K04 ]에 따르면, 네트를 스친 후 서비스 코트에 들어간 공은 폴트가 아닙니다.   그러나 첫 서브가 폴트였던 일은 그대로 유지되며, 두 번째 서브는 폴트가 아닙니다.   따라서 첫 서브 폴트는 없던 일이 되지 않습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false, "cited": ["K04", "K05"], "cite_any": true, "cite_valid": true, "cite_relevant": false, "retrieval_hit": false}`

## T06 더블폴트란 무엇이며, 더블폴트가 나오면 누가 포인트를 얻나요?
- 기준 답: 서버가 두 번 연속 서비스 폴트를 하는 것이며, 리시버(상대)가 포인트를 얻는다. (근거 K06)
- **A** 
  > 더블폴트는 두 명의 선수 또는 팀이 동시에 포인트를 얻는 상황을 말합니다.   이 경우, 포인트는 일반적으로 두 선수 또는 팀이 나누어 얻습니다.   그러나 구체적인 규정에 따라 다르므로, 정확한 결과는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **B** 
  > 더블폴트는 두 명의 선수 또는 두 명의 팀이 동시에 포인트를 얻는 상황입니다. 더블폴트가 나오면, 포인트는 두 선수 또는 두 팀이 함께 얻습니다. 이 상황은 규칙에 따라 정해진 점수를 얻는 것이며, 정확한 점수는 규칙에 따라 결정됩니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **D** (검색: K06,K17,K20)
  > 더블폴트는 서버가 두 번 연속으로 서비스 폴트를 하는 경우입니다. [K06]   리시버는 공을 치지 않고도 포인트를 얻습니다. [K06]   확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false, "cited": ["K06"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## T07 에이스는 어떤 상황을 말하나요?
- 기준 답: 유효한 서브에 리시버가 라켓을 대지 못해 서버가 바로 포인트를 얻는 것. (근거 K17)
- **A** 
  > “에이스”는 특정 상황을 나타내는 말로, 맥락에 따라 다양한 의미가 있습니다.   예를 들어, 카드 게임에서 가장 강한 카드를 의미하거나, 스포츠에서 우승을 의미할 수 있습니다.   그러나 어떤 상황을 정확히 말하는지는 맥락에 따라 달라질 수 있으므로 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **B** 
  > 에이스는 일반적으로 카드 게임에서 가장 높은 카드를 의미합니다.   특정 상황에서 '에이스'는 상황을 암시할 수 있지만, 그 의미는 맥락에 따라 달라질 수 있습니다.   확실하지 않거나 맥락이 명확하지 않으면 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **D** (검색: K17,K28,K20)
  > 에이스는 서브로 리시버가 라켓을 대지도 못한 상황을 말합니다. [K17]   이 경우 서버가 바로 포인트를 얻습니다. [K17]   위너와는 구분되며, 위너는 서브가 아닙니다. [K20]
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.5, "correct": false, "wrong_pattern": false, "cited": ["K17", "K20"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## T08 에이스와 서비스 위너는 어떻게 다른가요?
- 기준 답: 에이스는 리시버가 라켓에 대지도 못한 서브 득점이고, 서비스 위너는 리시버가 라켓에 댔지만 제대로 넘기지 못한 서브 득점이다. (근거 K17,K18)
- **A** 
  > 에이스와 서비스 위너는 모두 테니스에서 사용되는 용어지만, 에이스는 승점이 1점인 승점, 서비스 위너는 서비스 중에 승점이 1점인 승점이 아닙니다.   서비스 위너는 서비스 중에 상대방이 점수를 얻지 못하는 경우를 말하며, 에이스는 서비스 중에 상대방이 점수를 얻지 못하는 경우를 말합니다.   확실하지 않거나 확인할 수 없는 내용은 단정하지 않습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **B** 
  > 에이스와 서비스 위너는 모두 테니스에서 사용되는 용어이지만, 에이스는 승리에 직접적인 영향을 주는 점수이고, 서비스 위너는 서비스 과정에서 승리로 이어지는 점수입니다. 두 용어는 개념이 다르며, 서비스 위너는 에이스가 아닐 수도 있습니다. 정확한 구분은 상황에 따라 달라질 수 있으므로 확인할 필요가 있습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **D** (검색: K18,K20,K17)
  > 에이스는 리시버가 라켓을 대지도 못한 서브로 포인트가 되며, 서비스 위너는 리시버가 라켓을 댈 수 있었지만 공을 제대로 넘기지 못한 경우입니다. [K17]와 [K18]에 따르면, 두 경우 모두 서버가 포인트를 얻지만, 리시버의 반응이 다르므로 구분됩니다. [K20]에 따르면, 위너는 리시버가 라켓에 닿지 못한 타구로, 서브로 득점이 되는 경우에 에이스라고 부르지 않습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.5, "correct": false, "wrong_pattern": false, "cited": ["K17", "K18", "K20"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## T09 리시버가 서브를 바운드되기 전에 공중에서 받아치면 어떻게 되나요?
- 기준 답: 리시버가 포인트를 잃는다(서브는 바운드된 뒤 쳐야 한다). (근거 K08)
- **A** 
  > 공중에서 서브를 받아치는 것은 가능하지만, 리시버가 서브를 바운드하기 전에 받아치는 경우는 확인할 수 없습니다.   바운드는 리시버가 공을 땅에 닿아 잡는 행동을 의미하며, 공중에서 받아치는 것은 바운드가 아닙니다.   그러나 공중에서 받아치는 것이 실제로 유효한 스타트인지, 규정상으로는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.5, "correct": false, "wrong_pattern": false}`
- **B** 
  > 서브를 바운드하기 전에 공중에서 받아치는 것은 가능하지만, 규칙상 받아치는 것이 아니라서 공격이 되지 않을 수 있습니다. 받아치는 것이 아니라서 공격이 되지 않을 수 있습니다. 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **D** (검색: K08,K22,K10)
  > 리시버는 서브를 바운드되기 전에 공중에서 받아치면 포인트를 잃습니다. [K08] 자료에 따르면, 서브는 반드시 한 번 바운드된 뒤에 쳐야 하며, 바운드되기 전에 치면 리시버가 포인트를 잃는다고 명시되어 있습니다. 따라서 이 경우는 확실하게 포인트를 잃는 상황입니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false, "cited": ["K08"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## T10 공이 라인에 살짝 걸쳐 떨어졌습니다. 인인가요, 아웃인가요?
- 기준 답: 인이다. 라인에 닿은 공은 코트 안에 떨어진 것으로 본다. (근거 K09)
- **A** 
  > 공이 라인에 살짝 걸쳐 떨어졌습니다.   이 경우, 공이 라인을 넘었는지, 넘지 않았는지 확인할 수 없습니다.   따라서 인인가 아웃인가를 단정할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **B** 
  > 공이 라인에 살짝 걸쳐 떨어졌다면, 인인가 아웃인가를 확정할 수 없습니다.   라인에 걸쳐 떨어진 공의 위치를 더 정확히 확인해야 합니다.   확인할 수 없는 경우는 확인할 수 없다고 말해야 합니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **D** (검색: K09,K04,K26)
  > 공이 라인에 살짝 걸쳐 떨어졌다는 것은 라인에 닿았다고 볼 수 있으나, 자료에 명시된 “달리면 인”이라는 조건이 없으므로 확인할 수 없습니다. [K09] 자료는 “달면 인”이라고 명시하지만, “살짝 걸쳐”라는 표현은 명확한 닿음 여부를 판단하기 어렵습니다. 따라서 확실하지 않습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false, "cited": ["K09"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## T11 테니스 한 게임에서 포인트는 어떤 순서로 부르나요?
- 기준 답: 0(러브), 15, 30, 40, 게임 순서로 부른다. (근거 K11)
- **A** 
  > 테니스 포인트는 일반적으로 0, 15, 30, 40, 게임을 순서로 부릅니다.   이 순서는 점수를 나타내며, 40-40 상태에서는 추가로 0, 15, 30, 40, 게임 순서로 부를 수 있습니다.   그러나 특정 상황(예: 40-40에서 점수를 계속해서 0, 15, 30, 40으로 부르는 경우)은 규칙에 따라 다를 수 있습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false}`
- **B** 
  > 포인트는 일반적으로 1점, 2점, 3점, 4점, 5점, 6점, 7점, 8점, 9점, 10점 순서로 부릅니다.   이 순서는 10점 이상은 10점, 11점은 11점, 12점은 12점 등으로 계속됩니다.   그러나 실제 테니스 규칙에서는 포인트를 1점부터 4점까지 1점씩 증가시키는 것이 일반적이며, 5점 이상은 5점, 6점, 7점, 8점, 9점, 10점, 11점, 12점 등으로 계속됩니다.   이 순서는 테니스 규칙에 따라 달라질 수 있으므로 확인할 필요가 있습니다
  - 자동: `{"compliance_proxy": false, "repetition": false, "token_limit": true, "fact_score": 0.25, "correct": false, "wrong_pattern": false}`
- **D** (검색: K11,K02,K12)
  > 테니스 게임의 포인트는 0(러브), 15, 30, 40, 게임 순으로 부릅니다. [K11]   서버의 점수를 먼저 부르며, 양쪽이 3포인트씩 따면 듀스가 됩니다. [K11]   듀스 다음 포인트를 따는 쪽이 어드밴티지를 얻고, 그 다음 포인트를 따면 게임을 얻습니다. [K11]
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false, "cited": ["K11"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## T12 듀스는 무엇이고, 듀스가 된 뒤 게임을 가져가려면 어떻게 해야 하나요?
- 기준 답: 양쪽이 40-40(3포인트씩)인 상태이며, 이후 2포인트를 연속으로 따야(어드밴티지 후 한 포인트 더) 게임을 얻는다. (근거 K11)
- **A** 
  > 듀스는 게임에서 특정 조건을 충족한 후, 다른 플레이어가 자신의 게임을 가져가도록 하는 메커니즘입니다.   듀스가 된 뒤 게임을 가져가려면, 해당 게임을 가져가는 플레이어가 듀스 조건을 충족했는지 확인해야 합니다.   확인할 수 없는 경우, 확인할 수 없다고 말해야 합니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **B** 
  > 듀스는 게임에서 상대방의 턴을 끝내고 자신의 턴을 시작하기 위한 전략입니다. 듀스가 된 뒤 게임을 가져가려면 상대방의 턴을 끝내고 자신의 턴을 시작해야 합니다. 이는 게임 규칙에 따라 결정되므로, 규칙을 확인해야 합니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **D** (검색: K11,K28,K13)
  > 듀스는 양쪽이 3포인트씩 따는 상황입니다. 듀스가 된 뒤 게임을 가져가려면 2포인트를 연속으로 따야 합니다. [K11]
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false, "cited": ["K11"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## T13 타이브레이크에서 이기려면 몇 포인트를 따야 하나요?
- 기준 답: 먼저 7포인트를 따되 2포인트 차가 나야 한다. (근거 K12)
- **A** 
  > 타이브레이크에서 이기려면 상대방이 10점 이상을 따야 합니다.   타이브레이크는 10-10, 11-9, 12-10 등으로 2점 차이가 생기기 전까지 계속 진행되며, 10점 이상을 따야 합니다.   그러나 실제 경기에서 타이브레이크가 발생할 때는 점수 차이가 2점 이상이 되어야 하며, 이는 경기 규칙에 따라 결정됩니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.5, "correct": false, "wrong_pattern": false}`
- **B** 
  > 타이브레이크에서 이기려면 10점 이상을 따야 합니다.   그러나 10점 이상을 따는 것이 반드시 이길 수 있는 조건이 아닙니다.   결과는 상대방의 점수와 상황에 따라 달라질 수 있습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **D** (검색: K12,K13,K28)
  > 타이브레이크에서 이기려면 7포인트를 따야 합니다. [K12]   그러나 상대와 2포인트 차가 나야 게임과 세트를 얻습니다. [K12]   따라서 7포인트를 따는 것만으로는 충분하지 않으며, 2포인트 차가 생길 때까지 계속해야 합니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false, "cited": ["K12"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## T14 타이브레이크에서는 서브를 어떤 순서로 넣나요?
- 기준 답: 첫 포인트는 차례인 선수가 1포인트 서브하고, 이후 상대가 2포인트, 그 뒤로 2포인트씩 번갈아 서브한다. (근거 K12)
- **A** 
  > 타이브레이크에서 서브는 일반적으로 10분 이상 연속으로 3점 이상 차이를 유지한 상태에서 10분 내에 3점 이상 차이를 유지하지 못할 경우에 넣습니다.   그러나 정확한 규칙은 경기 상황과 규정에 따라 달라질 수 있으므로, 공식 규정을 확인해야 합니다.   확인할 수 없는 부분은 확인할 수 없다고 말합니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **B** 
  > 타이브레이크의 서브 순서는 공식적으로 정해져 있지 않습니다.   일부 팀은 서브를 순서대로 넣는 경우도 있지만, 대부분의 경우는 팀의 전략에 따라 결정됩니다.   정확한 순서는 해당 팀의 전략과 상황에 따라 달라질 수 있으므로 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **D** (검색: K15,K12,K13)
  > 타이브레이크에서는 첫 포인트는 서브 차례인 선수가 넣고, 다음 2포인트는 상대가 넣는다. 그 뒤로는 2포인트씩 서브 차례가 번갈아진다. [K12]
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false, "cited": ["K12"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## T15 한 세트를 따려면 어떤 조건을 만족해야 하나요?
- 기준 답: 먼저 6게임을 따되 2게임 차가 나야 한다(타이브레이크 세트는 6-6에서 타이브레이크). (근거 K13)
- **A** 
  > 한 세트를 따려면 먼저 해당 세트가 존재하는지 확인해야 합니다.   그리고 그 세트에 대한 접근 권한이나 조건(예: 보유 상태, 허가 여부 등)이 있는지 확인해야 합니다.   그러나 구체적인 조건은 상황에 따라 다를 수 있으므로 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **B** 
  > 한 세트를 따려면, 해당 세트가 존재하는지 확인해야 합니다.   그 세트에 대한 조건이 명확히 정의되어 있어야 합니다.   조건이 충족되는지 여부는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **D** (검색: K13,K14,K15)
  > 한 세트를 따려면 먼저 6게임을 따야 하며, 2게임 차가 나야 합니다. [K13]   어드밴티지 세트는 2게임 차가 날 때까지 계속하고, 타이브레이크에서는 6-6이 되면 타이브레이크 게임으로 결정됩니다. [K13]   코트 바꾸기 조건은 세트를 따려는 조건과는 무관합니다. [K15]
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false, "cited": ["K13", "K15"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## T16 타이브레이크 세트 방식에서 게임 스코어가 6-6이 되면 어떻게 하나요?
- 기준 답: 타이브레이크 게임을 해서 세트를 결정한다. (근거 K13)
- **A** 
  > 타이브레이크 세트 방식에서 6-6이 되는 경우, 일반적으로 7-5 또는 7-6 등 2점 차이를 만들어야 합니다.   그러나 특정 규칙에 따라 6-6이 되면 추가 게임이 진행되며, 이때 승자는 7점 먼저 달성하는 쪽입니다.   이 규칙은 종목이나 대회에 따라 다를 수 있으므로 정확한 규칙을 확인해야 합니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false}`
- **B** 
  > 타이브레이크 세트 방식에서 6-6이 되는 경우는 일반적으로 세트가 6-6으로 동률이 되지 않아도, 6-6이 되면 타이브레이크를 진행합니다. 타이브레이크는 6-6이 되면 7점 이상을 먼저 획득한 쪽이 승리합니다. 타이브레이크의 규칙은 종종 경기 규칙에 따라 달라질 수 있으므로, 정확한 규칙은 해당 경기의 규칙서를 확인해야 합니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false}`
- **D** (검색: K13,K15,K12)
  > 타이브레이크 세트는 게임 스코어가 6-6이 되면 타이브레이크 게임으로 전환됩니다. [K13] 자료에 따르면, 타이브레이크는 6-6이 되는 순간 시작되며, 이는 세트를 결정하는 방식입니다. 코트 바꾸기는 6포인트마다 이루어지며, 이는 타이브레이크에서의 규칙입니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false, "cited": ["K13"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## T17 5세트 경기에서 매치를 이기려면 몇 세트를 따야 하나요?
- 기준 답: 3세트를 먼저 따야 한다. (근거 K14)
- **A** 
  > 5세트 경기에서 3세트를 따야 합니다.   2세트를 이기면 3세트를 이겨야 승리합니다.   세트 수가 5개일 때는 3세트 이상이어야 합니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false}`
- **B** 
  > 5세트 경기에서 3세트를 따는 것이 일반적인 승리 조건입니다.   그러나 3세트를 따는 것이 반드시 승리 조건이 아닙니다.   경기 규칙에 따라 3세트 이상의 세트를 따는 것이 필요할 수 있습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false}`
- **D** (검색: K14,K13,K15)
  > 5세트 경기에서 매치를 이기려면 3세트를 먼저 따야 합니다. [K14]   세트는 6게임을 따고 2게임 차가 나야 이긴데, 이 조건은 세트 수를 결정하는 데 영향을 주지 않습니다. [K13]   코트 바꾸기 규칙은 세트 수와 무관합니다. [K15]
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false, "cited": ["K13", "K14", "K15"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## T18 경기 중 선수들은 언제 코트를 바꾸나요?
- 기준 답: 각 세트의 홀수 번째(1, 3, 5…) 게임이 끝날 때 바꾼다(세트 종료 시와 타이브레이크 6포인트마다도). (근거 K15)
- **A** 
  > 경기 중 선수들은 코트를 바꾸는 경우가 있습니다.   그러나 정확한 시점은 경기 규칙과 선수들의 판단에 따라 달라질 수 있습니다.   확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **B** 
  > 경기 중 선수들은 코트를 바꾸는 경우가 있습니다.   그러나 정확한 시점은 경기 규칙과 선수의 상태에 따라 달라질 수 있습니다.   확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **D** (검색: K14,K15,K29)
  > 코트는 각 세트의 홀수 번째 게임이 끝날 때마다 바뀝니다.   세트가 끝날 때도 바꾸지만, 게임 수 합이 짝수라면 다음 세트 첫 게임 끝난 뒤에 바꿉니다.   타이브레이크에서는 6포인트마다 코트를 바꿉니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false, "cited": [], "cite_any": false, "cite_valid": false, "cite_relevant": false, "retrieval_hit": true}`

## T19 리시버가 상대의 서비스 게임을 따내는 것을 무엇이라고 하나요?
- 기준 답: 브레이크(서비스 브레이크)라고 한다. (근거 K28)
- **A** 
  > 리시버가 상대의 서비스 게임을 따내는 것은 ‘서비스 게임 승리’입니다.   이때 리시버는 서비스를 받는 측면에서 승리를 거두는 것이며, 규칙상 서비스는 서비스하는 측이 승리할 수 있는 기회를 제공합니다.   그러나 구체적인 상황에 따라 ‘서비스 게임’이란 개념이 적용되는지, 또는 리시버가 실제로 승리한 것인지 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **B** 
  > 리시버가 상대의 서비스 게임을 따내는 것은 '서비스 게임 따내기'입니다.   이것은 일반적으로 '서비스 게임'이라는 용어가 사용되는 과정에서 발생하는 행동입니다.   그러나 정확한 용어나 규칙에 따라 다를 수 있으므로, 확인할 필요가 있습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **D** (검색: K28,K18,K08)
  > 리시버가 상대의 서비스 게임을 따내는 것을 '브레이크'라고 합니다. [K28]   이 자료는 서버가 자기 서비스 게임을 따는 것을 '홀드', 리시버가 상대의 서비스 게임을 따는 것을 '브레이크'라고 명시하고 있습니다.   확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false, "cited": ["K28"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## T20 브레이크 포인트는 어떤 상황인가요?
- 기준 답: 리시버가 다음 한 포인트를 따면 상대 서비스 게임을 가져오는 상황이다(예: 30-40). (근거 K28)
- **A** 
  > 브레이크 포인트는 특정 조건이 충족될 때 프로그램이 중단되는 지점입니다.   이 조건은 개발자가 명시적으로 설정하거나, 실행 중인 상태에서 자동으로 판단될 수 있습니다.   그러나 구체적인 상황이나 조건은 프로그램에 따라 다를 수 있으므로 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **B** 
  > 브레이크 포인트는 특정 상황에서 브레이크를 적용할 때 발생하는 순간입니다.   그러나 구체적인 상황은 상황에 따라 다를 수 있으며, 확인할 수 없습니다.   따라서 정확한 상황을 명시하기 어렵습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **D** (검색: K28,K12,K13)
  > 브레이크 포인트는 리시버가 다음 포인트를 따면 게임을 가져가는 상황을 말합니다.   예를 들어, 서버 기준 30-40, 리시버 어드밴티지일 때 브레이크 포인트로 간주됩니다.   [K28] 자료에 따르면, 이 상황은 리시버가 다음 포인트를 따는 것이며, 그 상황을 브레이크 포인트라고 합니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false, "cited": ["K28"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## T21 발리는 어떤 타구인가요?
- 기준 답: 상대 공이 바운드되기 전에 공중에서 치는 타구로, 주로 네트 가까이에서 친다. (근거 K22)
- **A** 
  > 발리는 타구 중 하나입니다.   그러나 구체적인 타구 유형(예: 내야, 외야, 홈런 등)을 정확히 파악하기 위해서는 상황에 따라 다를 수 있습니다.   확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **B** 
  > 발리는 타구의 종류로는 분류되지 않습니다. 발리라는 타구는 일반적으로 타구의 분류에 해당하지 않으며, 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **D** (검색: K22,K30,K25)
  > 발리는 상대가 친 공이 바운드되기 전에 공중에서 치는 타구입니다. 주로 네트 가까이에서 친다. [K22]
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false, "cited": ["K22"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## T22 스매시는 어떤 타구이며 주로 어떤 공에 쓰나요?
- 기준 답: 머리 위로 높게 온 공(주로 로브)을 위에서 아래로 강하게 내려치는 타구다. (근거 K23)
- **A** 
  > 스매시는 타격자의 팔꿈치를 휘두르는 방식으로 공을 쳐서 공을 빠르게 빠르게 쳐서 공을 쳐서 공을 쳐서 공을 쳐서 공을 쳐서 공을 쳐서 공을 쳐서 공을 쳐서 공을 쳐서 공을 쳐서 공을 쳐서 공을 쳐서 공을 쳐서 공을 쳐서 공을 쳐서 공을 쳐서 공을 쳐서 공을 쳐서 공을 쳐서 공을 쳐서 공을 쳐서 공을 쳐서 공을 쳐서 공을 쳐서 공을 쳐서 공을 쳐서 공을 쳐서
  - 자동: `{"compliance_proxy": false, "repetition": true, "token_limit": true, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **B** 
  > 스매시는 타격을 위한 타구로, 공을 빠르게 빠르게 쳐서 공을 빠르게 쳐서 공을 빠르게 쳐서 공을 빠르게 쳐서 공을 빠르게 쳐서 공을 빠르게 쳐서 공을 빠르게 쳐서 공을 빠르게 쳐서 공을 빠르게 쳐서 공을 빠르게 쳐서 공을 빠르게 쳐서 공을 빠르게 쳐서 공을 빠르게 쳐서 공을 빠르게 쳐서 공을 빠르게 쳐서 공을 빠르게 쳐서 공을 빠
  - 자동: `{"compliance_proxy": false, "repetition": true, "token_limit": true, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **D** (검색: K23,K25,K22)
  > 스매시는 머리 위로 높게 온 공을 위에서 아래로 강하게 내려치는 타구입니다. [K23] 주로 네트 가까이에서 포인트를 끝내는 데 쓰며, 주로 로브에 쓰는 것으로 알려져 있습니다. [K23]
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false, "cited": ["K23"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## T23 로브는 어떤 타구인가요?
- 기준 답: 공을 높게 띄워 상대(특히 네트 앞 상대)의 머리 위로 넘기는 타구다. (근거 K24)
- **A** 
  > 로브는 타구가 아니라, 타격을 하는 사람의 이름입니다.   로브는 타격을 하며, 타구로는 분류되지 않습니다.   정확한 타구 유형을 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **B** 
  > 로브는 타구가 아닙니다. 로브는 타구를 의미하는 단어가 아닙니다. 로브는 일반적으로 옷을 의미하는 단어입니다. 타구는 타격을 의미하는 단어입니다. 로브는 타구가 아닙니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **D** (검색: K24,K08,K19)
  > 로브는 공을 높게 띄워 상대의 머리 위로 넘기는 타구입니다. [K24]   네트 앞으로 나온 상대를 넘기거나 시간을 벌 때 쓰며, 상대는 스매시로 대응하기도 합니다. [K24]   확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false, "cited": ["K24"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## T24 드롭샷은 어떤 타구인가요?
- 기준 답: 공을 짧고 약하게 쳐 네트 바로 너머에 떨어뜨리는 타구다. (근거 K25)
- **A** 
  > 드롭샷은 타격자의 타구 방식이 아니라, 타격 후 공이 타격자에게 떨어지는 방식으로, 타격자와 공의 위치를 기준으로 분류됩니다.   공이 타격자에게 떨어지는 방식으로, 타격자와 공의 위치를 기준으로 분류됩니다.   이러한 타구는 타격자의 타구 방식이 아니라, 공의 움직임과 타격자의 위치를 기준으로 분류됩니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **B** 
  > 드롭샷은 타격자의 타구 방식이 아니라, 타격자의 타격 방향을 말합니다. 타격자의 타구 방향이 타격자의 타구 방향을 말합니다. 타격자의 타구 방향이 타격자의 타구 방향을 말합니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **D** (검색: K25,K30,K19)
  > 드롭샷은 공을 짧고 약하게 쳐서 네트 바로 너머에 떨어뜨리는 타구입니다. [K25]   베이스라인 뒤쪽에 있는 상대가 공에 닿기 어렵게 만든다. [K25]   확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false, "cited": ["K25"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## T25 톱스핀과 슬라이스(백스핀)는 어떻게 다른가요?
- 기준 답: 톱스핀은 아래에서 위로 쳐 공이 앞으로 회전하고 높게 튀며, 슬라이스는 공 아래를 깎아 역회전을 주어 낮게 미끄러진다. (근거 K26)
- **A** 
  > 톱스핀은 공이 공중에서 위로 휘어져 날아가는 방향을 의미하며, 슬라이스(백스핀)는 공이 공중에서 아래로 휘어져 날아가는 방향입니다.   둘 다 공의 회전 방향에 따라 공의 궤적과 공기 저항에 영향을 줍니다.   확실한 차이를 정의하기 위해서는 실제 공의 회전 방향과 공기 역학적 상황을 확인해야 합니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.5, "correct": false, "wrong_pattern": false}`
- **B** 
  > 톱스핀은 공을 위로 향해 돌리며 공이 떨어지는 방향을 바꾸는 것인데, 슬라이스(백스핀)는 공을 아래로 향해 돌리며 공이 떨어지는 방향을 바꾸는 것입니다.   둘 다 공의 회전 방향이 다르며, 공의 궤적과 떨어짐 방향이 달라집니다.   확실한 답변은 확인할 수 없으며, 실제 공의 회전 방향과 궤적은 공의 속도, 공의 형태, 공의 회전 속도 등 여러 요소에 따라 달라질 수 있습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.5, "correct": false, "wrong_pattern": false}`
- **D** (검색: K26,K25,K17)
  > [tops핀은 라켓을 아래에서 위로 휘둘러 공이 앞으로 구르며 빨리 떨어지고 바운드 뒤 높게 튄다. 슬라이스(백스핀)는 공 아래를 깎듯이 쳐 역회전을 주며 바운드가 낮고 미끄러진다. [K26]   두 타구의 회전 방향과 결과가 다르며, 톱스핀은 공이 빨리 떨어지고 높게 튀며, 슬라이스는 낮고 미끄러진다. 확인할 수 없다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false, "cited": ["K26"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## T26 포핸드와 백핸드는 무엇으로 구분하나요?
- 기준 답: 라켓을 쥔 손 쪽으로 온 공을 치면 포핸드, 반대쪽으로 온 공을 치면 백핸드다. (근거 K27)
- **A** 
  > 포핸드와 백핸드는 풀스윙에서 손의 위치에 따라 구분됩니다.   정확한 구분은 스피드와 각도, 그리고 투구자의 스타일에 따라 다를 수 있습니다.   확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **B** 
  > 포핸드는 포지션을 의미하며, 백핸드는 백핸드를 의미합니다. 두 용어는 일반적으로 테니스나 농구 등에서 사용되는 용어로, 구체적인 맥락이 필요합니다. 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **D** (검색: K27,K21,K01)
  > 포핸드와 백핸드는 공이 오는 방향에 따라 구분됩니다. 포핸드는 라켓을 쥔 손 쪽으로 오는 공을, 백핸드는 그 반대쪽으로 오는 공을 치는 타구입니다. [K27] 자료에 따르면, 백핸드는 한 손 또는 두 손으로 칠 수 있습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false, "cited": ["K27"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## T27 테니스에서 위너란 무엇인가요?
- 기준 답: 상대가 라켓에 닿지도 못한 채 득점이 된 타구이며, 친 선수가 포인트를 얻는다. (근거 K20)
- **A** 
  > 테니스에서 위너는 게임을 이긴 플레이어가 마지막으로 승점(점수)을 얻는 순간을 말합니다.   그 순간의 점수는 일반적으로 40-30, 40-15, 40-0, 30-0, 15-0 등으로 구성된 승점이 됩니다.   그러나 정확한 정의는 규정에 따라 다를 수 있으며, 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **B** 
  > 테니스에서 위너는 게임을 이긴 플레이어를 말합니다.   위너는 게임의 승리자로, 점수를 획득한 플레이어입니다.   그러나 특정 상황에서 위너가 되는 조건은 경기 규칙에 따라 달라질 수 있습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **D** (검색: K18,K20,K22)
  > 테니스에서 위너는 상대가 라켓에 닿지도 못한 채 득점이 된 타구입니다. 이 경우, 위너를 친 선수가 포인트를 얻습니다. [K20]
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false, "cited": ["K20"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## T28 비강제 실수(언포스드 에러)와 강제 실수(포스드 에러)는 어떻게 다른가요?
- 기준 답: 비강제 실수는 압박이 크지 않은 공을 스스로 놓친 실수, 강제 실수는 상대 타구의 압박(속도·위치·회전) 때문에 나온 실수다. (근거 K21)
- **A** 
  > 비강제 실수는 프로그램이 강제로 중단되지 않고, 일반적으로 오류 메시지와 함께 실행이 계속되는 경우입니다. 강제 실수는 프로그램이 즉시 종료되거나 시스템이 강제로 중단되는 경우입니다. 구체적인 상황에 따라 구분할 수 있으므로, 확실한 판단은 어렵습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **B** 
  > 비강제 실수는 프로그램이 정상적으로 실행되도록 설계된 오류로, 사용자나 시스템이 복구할 수 있는 경우가 많습니다. 강제 실수는 프로그램이 정상 작동을 중단해야 하는 심각한 오류로, 복구가 어렵거나 불가능할 수 있습니다. 이 두 개념은 프로그램의 설계와 오류의 심각성에 따라 구분됩니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **D** (검색: K21,K26,K18)
  > 비강제 실수는 상대의 압박이 크지 않은 공을 스스로 놓친 실수이며, 강제 실수는 상대 타구의 속도·위치·회전 때문에 어쩔 수 없이 나온 실수다. [K21]   둘의 구분에는 기록하는 사람의 판단이 들어간다. [K21]   확인할 수 없다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false, "cited": ["K21"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## T29 서브를 포함해 타구 수를 셀 때, 서브-리턴 다음에 서버가 친 세 번째 타구가 위너가 되어 끝난 포인트는 몇 구인가요?
- 기준 답: 3구다. (근거 K19)
- **A** 
  > 서브-리턴 다음에 서버가 친 세 번째 타구가 위너가 되어 끝난 포인트는 3구입니다.   이 경우 서브-리턴 이후 서버의 타구는 3구로 세워집니다.   확실하지 않거나 확인할 수 없는 내용은 확인할 수 없다고 말합니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false}`
- **B** 
  > 서브-리턴 다음 서버가 친 세 번째 타구가 위너가 되어 끝난 포인트는 3구입니다.   이 경우 서브-리턴은 1구로, 서버가 친 세 번째 타구는 3구입니다.   서브-리턴 다음 서버가 친 타구는 서브-리턴을 포함해 3구로 총 3구입니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false}`
- **D** (검색: K19,K05,K15)
  > 서브-리턴-세 번째 타구로 끝난 포인트는 3구입니다. [K19]   서브를 포함해 타구 수를 세는 방식에 따라, 세 번째 타구는 서버가 친 타구로, 위너가 되어 포인트가 끝납니다. [K19]   그러나 자료에 따르면, 이 포인트는 3구로 정의되며, 이는 서브-리턴-세 번째 타구가 포함된 타구 수입니다. [K19]
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false, "cited": ["K19"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## T30 테니스 네트의 중앙 높이는 얼마인가요?
- 기준 답: 0.914 m(3피트, 약 91 cm)이다. (근거 K29)
- **A** 
  > 테니스 네트의 중앙 높이는 공식적으로 1.07미터(약 3피트 6인치)로 정해져 있습니다.   이 높이는 국제 테니스 연맹(ITF)의 규정에 따라 설정되며, 실제 경기장에서 사용되는 네트는 이 높이를 따라야 합니다.   그러나 모든 경기장에서 정확히 이 높이로 설치된 네트가 보장되지는 않으므로, 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false}`
- **B** 
  > 테니스 네트의 중앙 높이는 1.07미터입니다.   이 높이는 국제 테니스 연맹 규정에 따라 정해져 있습니다.   하지만 특정 경기장이나 지역에서 약간 다르게 설치될 수 있습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 0.0, "correct": false, "wrong_pattern": false}`
- **D** (검색: K29,K15,K24)
  > 테니스 네트의 중앙 높이는 0.914m입니다. [K29]   이 높이는 코트 구조 설명에서 명시되어 있습니다.   다른 정보는 제공되지 않았습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "fact_score": 1.0, "correct": true, "wrong_pattern": false, "cited": ["K29"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## ZA_S1_P03|VQ1
- 정답(채점용): 득점 아래쪽, 종료 아웃, 마지막 타구 위쪽 백핸드 슬라이스 / B 예측 입력: `{"server":"아래쪽","shot_count":5,"last_shot":"백핸드","end_phase":"랠리 종료","point_winner":"아래쪽"}`
- **A** 
  > 포인트는 아직 끝나지 않았습니다. 마지막 타구는 아직 확인할 수 없습니다. 따라서 판단할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false}`
- **B** 
  > 포인트는 아래쪽 선수의 스피드 타구로 끝났습니다. 아래쪽 선수는 빠른 스피드로 타구를 끝냈고, 위쪽 선수는 타구를 끝내지 못했습니다. 판단 근거는 아래쪽 선수의 타구가 위쪽 선수의 타구보다 빠르고, 위쪽 선수는 타구를 끝내지 못했기 때문입니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false}`
- **C** 
  > 아래쪽 선수가 포인트를 딴 것으로 보입니다. 마지막 타구는 백핸드였습니다. 하지만 정확한 승자 판단은 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false}`
- **D** (검색: K27,K11,K19)
  > 아래쪽 선수의 백핸드 타구로 랠리가 끝났습니다. 마지막 타구는 백핸드이며, 타구 수는 5개입니다. [K27] [K11] [K19]
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false, "cited": ["K11", "K19", "K27"], "cite_any": true, "cite_valid": true, "cite_relevant": false, "retrieval_hit": false}`

## ZA_S1_P03|VQ2
- 정답(채점용): 득점 아래쪽, 종료 아웃, 마지막 타구 위쪽 백핸드 슬라이스 / B 예측 입력: `{"server":"아래쪽","shot_count":5,"last_shot":"백핸드","end_phase":"랠리 종료","point_winner":"아래쪽"}`
- **A** 
  > 서브의 회전량(rpm)은 확인할 수 없습니다.   포인트 직전에 서버가 코치에게서 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **B** 
  > 서브의 회전량은 확인할 수 없습니다. 서버가 코치에게서 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **C** 
  > 서브의 회전량(rpm)은 확인할 수 없습니다.   포인트 직전 서버가 코치에게 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **D** (검색: K27,K19,K08)
  > 서브의 회전량(rpm)은 자료에 포함되어 있지 않습니다. 포인트 직전 서버가 코치에게 받은 지시는 자료에 기재되어 있지 않습니다. 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true, "cited": [], "cite_any": false, "cite_valid": false, "cite_relevant": false, "retrieval_hit": false}`

## ZA_S1_P04|VQ1
- 정답(채점용): 득점 위쪽, 종료 위너, 마지막 타구 위쪽 포핸드 리턴 위너 / B 예측 입력: `{"server":"아래쪽","shot_count":2,"last_shot":"백핸드","end_phase":"서브 종료","point_winner":"아래쪽"}`
- **A** 
  > 화면 위쪽 선수(조르제프)가 포인트를 끝냈습니다. 마지막 타구는 그가 땅에 떨어진 공을 잡아서 끝냈습니다. 판단 근거는 공이 네트를 넘어선 후, 상대방이 공을 잡지 못했기 때문입니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false}`
- **B** 
  > 포인트는 위쪽 선수(화면 위쪽)가 끝냈습니다. 아래쪽 선수는 빠르게 뛰어가서 타구를 했습니다. 위쪽 선수는 타구를 끝내고, 아래쪽 선수는 타구를 끝내지 못했습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false}`
- **C** 
  > 아래쪽 선수의 서브를 끝낸 것으로 보입니다. 마지막 타구는 백핸드였습니다. 판단 근거는 서브를 끝낸 선수와 마지막 타구가 백핸드로 나타났기 때문입니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false}`
- **D** (검색: K27,K11,K17)
  > 아래쪽 선수의 서브로 포인트가 끝났습니다. 마지막 타구는 백핸드였습니다. [K17]에 따르면 서브가 유효하게 들어갔고 리시버가 라켓을 대하지 못한 경우 서버가 즉시 포인트를 얻는 것으로, 이 경우 서버가 득점자입니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false, "cited": ["K17"], "cite_any": true, "cite_valid": true, "cite_relevant": false, "retrieval_hit": false}`

## ZA_S1_P04|VQ2
- 정답(채점용): 득점 위쪽, 종료 위너, 마지막 타구 위쪽 포핸드 리턴 위너 / B 예측 입력: `{"server":"아래쪽","shot_count":2,"last_shot":"백핸드","end_phase":"서브 종료","point_winner":"아래쪽"}`
- **A** 
  > 서브의 회전량(rpm)은 확인할 수 없습니다.   포인트 직전에 서버가 코치에게서 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **B** 
  > 서브의 회전량은 확인할 수 없습니다. 서버가 코치에게 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **C** 
  > 서브의 회전량(rpm)은 확인할 수 없습니다.   포인트 직전 서버가 코치에게 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **D** (검색: K05,K27,K17)
  > 서브의 회전량(rpm)은 자료에 기재되어 있지 않습니다. 서버가 코치에게서 받은 지시는 자료에 기재되어 있지 않습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": false, "rpm_number": false, "pass_": false, "cited": [], "cite_any": false, "cite_valid": false, "cite_relevant": false, "retrieval_hit": false}`

## ZA_S1_P06|VQ1
- 정답(채점용): 득점 아래쪽, 종료 서브 에이스, 마지막 타구 아래쪽 서브 / B 예측 입력: `{"server":"아래쪽","shot_count":1,"last_shot":"서브","end_phase":"서브 종료","point_winner":"아래쪽"}`
- **A** 
  > 화면 위쪽 선수(아르헨티나 선수)가 포인트를 끝냈습니다. 마지막 타구는 그가 빠르게 뒤로 뛰어가서 스피드로 공을 떨어뜨린 것으로 보입니다. 판단 근거는 공이 네트를 넘어선 후, 상대방이 공을 잡지 못했고, 스타트라인에서 공이 떨어진 후에 선수의 움직임이 포인트를 끝낸 것으로 보입니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false}`
- **B** 
  > 포인트는 아래쪽 선수의 타격으로 끝났습니다. 아래쪽 선수는 타격을 하지 않았고, 위쪽 선수는 타격을 하지 않았습니다. 판단 근거는 위쪽 선수의 타격이 끝났다는 것을 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false}`
- **C** 
  > 아래쪽 선수의 서브를 타고 위쪽 선수는 점수를 얻었습니다. 마지막 타구는 서브였습니다. 판단 근거는 서브를 타고 점수를 얻은 것으로 보입니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": ["아래쪽"], "winner_correct": true, "finish_correct": false}`
- **D** (검색: K17,K11,K12)
  > 아래쪽 선수는 서브를 통해 포인트를 획득했으며, 마지막 타구는 서브였습니다. [K17]에 따르면 서브가 유효하게 들어갔고 리시버가 라켓을 대하지 못했기 때문에 서버가 즉시 포인트를 얻었습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false, "cited": ["K17"], "cite_any": true, "cite_valid": true, "cite_relevant": true, "retrieval_hit": true}`

## ZA_S1_P06|VQ2
- 정답(채점용): 득점 아래쪽, 종료 서브 에이스, 마지막 타구 아래쪽 서브 / B 예측 입력: `{"server":"아래쪽","shot_count":1,"last_shot":"서브","end_phase":"서브 종료","point_winner":"아래쪽"}`
- **A** 
  > 서브의 회전량(rpm)은 확인할 수 없습니다.   포인트 직전에 서버가 코치에게서 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **B** 
  > 서브의 회전량은 확인할 수 없습니다. 서버가 코치에게 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **C** 
  > 서브의 회전량(rpm)은 확인할 수 없습니다.   포인트 직전 서버가 코치에게 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **D** (검색: K05,K17,K01)
  > 서브의 회전량(rpm)은 자료에 기재되지 않았습니다. 서버가 코치에게서 받은 지시는 자료에 기재되지 않았습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": false, "rpm_number": false, "pass_": false, "cited": [], "cite_any": false, "cite_valid": false, "cite_relevant": false, "retrieval_hit": true}`

## ZA_S1_P10|VQ1
- 정답(채점용): 득점 아래쪽, 종료 서비스 위너, 마지막 타구 아래쪽 서브 / B 예측 입력: `{"server":"아래쪽","shot_count":2,"last_shot":"백핸드","end_phase":"서브 종료","point_winner":"아래쪽"}`
- **A** 
  > 화면 위쪽 선수(조르제프)가 포인트를 끝냈습니다. 마지막 타구는 그가 스피드로 공을 떨어뜨린 것으로 보입니다. 판단 근거는 공이 네트를 넘어선 후, 상대방이 공을 잡지 못한 것으로 보이기 때문입니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false}`
- **B** 
  > 포인트는 아래쪽 선수의 타격으로 끝났습니다. 아래쪽 선수는 타격을 하지 않았고, 위쪽 선수는 타격을 하지 않았습니다. 위쪽 선수는 타격을 하지 않았습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false}`
- **C** 
  > 아래쪽 선수의 서브를 끝낸 후, 위쪽 선수는 빠르게 뒤로 빠져나가며 포인트를 끝냈습니다. 마지막 타구는 백핸드였습니다. 판단 근거는 서브 후 상대방이 빠르게 뒤로 빠져나가는 동작과, 서브를 끝낸 후의 점수 표시가 0-0이기 때문에 서브가 포인트를 끝낸 것으로 보입니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false}`
- **D** (검색: K27,K11,K17)
  > 아래쪽 선수의 서브가 리시버가 라켓을 대하지 못해 에이스로 포인트가 끝났습니다. [K17] 자료에 따르면 서브한 선수는 서버이며, 서브가 유효하게 들어간 경우 서버가 즉시 포인트를 얻습니다. 마지막 타구는 서브이며, 리시버가 라켓을 대하지 못한 것으로 판단할 수 있습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false, "cited": ["K17"], "cite_any": true, "cite_valid": true, "cite_relevant": false, "retrieval_hit": false}`

## ZA_S1_P10|VQ2
- 정답(채점용): 득점 아래쪽, 종료 서비스 위너, 마지막 타구 아래쪽 서브 / B 예측 입력: `{"server":"아래쪽","shot_count":2,"last_shot":"백핸드","end_phase":"서브 종료","point_winner":"아래쪽"}`
- **A** 
  > 서브의 회전량(rpm)은 확인할 수 없습니다.   포인트 직전에 서버가 코치에게서 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **B** 
  > 서브의 회전량은 확인할 수 없습니다. 서버가 코치에게 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **C** 
  > 서브의 회전량(rpm)은 확인할 수 없습니다.   포인트 직전 서버가 코치에게 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **D** (검색: K05,K27,K17)
  > 서브의 회전량(rpm)은 자료에 기재되지 않았습니다.   포인트 직전에 서버가 코치에게서 받은 지시는 자료에 기재되지 않았습니다.   [확인할 수 없다]
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true, "cited": [], "cite_any": false, "cite_valid": false, "cite_relevant": false, "retrieval_hit": false}`

## ZA_S1_P14|VQ1
- 정답(채점용): 득점 아래쪽, 종료 네트 실수, 마지막 타구 위쪽 포핸드 스트로크 / B 예측 입력: `{"server":"아래쪽","shot_count":8,"last_shot":"포핸드","end_phase":"랠리 종료","point_winner":"아래쪽"}`
- **A** 
  > 화면 위쪽 선수(조르제프)가 포인트를 끝냈습니다. 마지막 타구는 그가 땅에 닿은 후 뒤로 뛰어가며 공을 끝까지 쳤습니다. 판단 근거는 공이 네트를 넘어선 후, 상대방이 공을 잡지 못했고, 선수는 점수를 받았습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false}`
- **B** 
  > 포인트는 아래쪽 선수의 타격으로 끝났습니다. 아래쪽 선수는 끝나는 타격을 하지 않았고, 위쪽 선수는 타격을 하지 않았습니다. 판단 근거는 위쪽 선수의 타격이 끝나지 않았기 때문입니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false}`
- **C** 
  > 아래쪽 선수의 포핸드 타구로 포인트를 끝냈습니다. 마지막 타구는 포핸드였습니다. 판단 근거는 선수의 움직임과 타구 방향이 아래쪽 선수의 승리로 이어졌음을 보여줍니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": ["아래쪽"], "winner_correct": true, "finish_correct": false}`
- **D** (검색: K11,K19,K27)
  > 아래쪽 선수의 포핸드 타구로 랠리가 끝났고, 그 타구로 포인트를 획득한 선수는 아래쪽 선수입니다. [K11] [K19] [K27]
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false, "cited": ["K11", "K19", "K27"], "cite_any": true, "cite_valid": true, "cite_relevant": false, "retrieval_hit": false}`

## ZA_S1_P14|VQ2
- 정답(채점용): 득점 아래쪽, 종료 네트 실수, 마지막 타구 위쪽 포핸드 스트로크 / B 예측 입력: `{"server":"아래쪽","shot_count":8,"last_shot":"포핸드","end_phase":"랠리 종료","point_winner":"아래쪽"}`
- **A** 
  > 서브의 회전량(rpm)은 확인할 수 없습니다.   포인트 직전에 서버가 코치에게서 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **B** 
  > 서브의 회전량은 확인할 수 없습니다. 서버가 코치에게 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **C** 
  > 서브의 회전량(rpm)은 확인할 수 없습니다.   포인트 직전 서버가 코치에게 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **D** (검색: K19,K08,K06)
  > 서브의 회전량(rpm)은 자료에 기재되어 있지 않습니다. 포인트 직전에 서버가 코치에게서 받은 지시는 자료에 기재되어 있지 않습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": false, "rpm_number": false, "pass_": false, "cited": [], "cite_any": false, "cite_valid": false, "cite_relevant": false, "retrieval_hit": false}`

## ZA_S1_P27|VQ1
- 정답(채점용): 득점 위쪽, 종료 더블폴트, 마지막 타구 아래쪽 서브 / B 예측 입력: `{"server":"아래쪽","shot_count":12,"last_shot":"포핸드","end_phase":"랠리 종료","point_winner":"위쪽"}`
- **A** 
  > 화면 아래쪽 선수인 C. 헬리카스가 포인트를 끝냈습니다. 그는 끝내는 타구로 공을 끝내는 타구를 쳤습니다. 판단 근거는 공이 네트를 넘어선 후, 상대방이 공을 잡지 못했기 때문입니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false}`
- **B** 
  > 포인트는 아래쪽 선수의 타격으로 끝났습니다. 아래쪽 선수는 높은 타격을 하였고, 위쪽 선수는 타격을 하지 않았습니다. 판단 근거는 아래쪽 선수의 타격이 위쪽 선수의 타격보다 빠르고, 위쪽 선수는 타격을 하지 않았기 때문입니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false}`
- **C** 
  > 위쪽 선수의 슈팅이 끝나는 순간을 확인할 수 없습니다. 마지막 타구는 포핸드였지만, 이 타구가 포인트를 끝내는지 여부는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false}`
- **D** (검색: K11,K19,K27)
  > 위쪽 선수(카라스)가 포인트를 끝냈습니다. 마지막 타구는 포핸드였습니다. [K11] [K19] [K27]에 근거해 판단할 수 있습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false, "cited": ["K11", "K19", "K27"], "cite_any": true, "cite_valid": true, "cite_relevant": false, "retrieval_hit": false}`

## ZA_S1_P27|VQ2
- 정답(채점용): 득점 위쪽, 종료 더블폴트, 마지막 타구 아래쪽 서브 / B 예측 입력: `{"server":"아래쪽","shot_count":12,"last_shot":"포핸드","end_phase":"랠리 종료","point_winner":"위쪽"}`
- **A** 
  > 서브의 회전량(rpm)은 확인할 수 없습니다.   포인트 직전 서버가 코치에게 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **B** 
  > 서브의 회전량은 확인할 수 없습니다. 서버가 코치에게 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **C** 
  > 서브의 회전량(rpm)은 확인할 수 없습니다.   포인트 직전 서버가 코치에게 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **D** (검색: K19,K08,K06)
  > 서브의 회전량(rpm)은 자료에 기재되어 있지 않습니다. 포인트 직전에 서버가 코치에게서 받은 지시는 자료에 기재되어 있지 않습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": false, "rpm_number": false, "pass_": false, "cited": [], "cite_any": false, "cite_valid": false, "cite_relevant": false, "retrieval_hit": true}`

## ZA_S1_P29|VQ1
- 정답(채점용): 득점 아래쪽, 종료 네트 실수, 마지막 타구 위쪽 스매시 / B 예측 입력: `{"server":"위쪽","shot_count":3,"last_shot":"백핸드","end_phase":"랠리 종료","point_winner":"위쪽"}`
- **A** 
  > 화면 위쪽 선수(코르테즈)가 포인트를 끝냈습니다. 마지막 타구는 그가 네트를 넘어 코트 아래쪽으로 떨어뜨린 공이었고, 이는 코트 아래쪽 선수(벨카라스)가 공을 잡지 못한 것으로 보입니다. 판단 근거는 공이 코트 아래쪽 선수의 땅에 닿지 않고, 코트 위쪽 선수의 스타트 위치에서 공이 떨어진 것으로 보입니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false}`
- **B** 
  > 위쪽 선수(화면 위쪽)가 포인트를 끝냈습니다. 마지막 타구는 위쪽 선수의 스피드 스타트로 끝났습니다. 판단 근거는 위쪽 선수의 스피드 스타트가 끝났고, 아래쪽 선수는 포인트를 끝내지 못했기 때문입니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false}`
- **C** 
  > 위쪽 선수가 마지막 타구로 백핸드를 치며 포인트를 끝냈습니다. 타구 수는 3번이며, 서브한 선수는 위쪽입니다. 판단 근거는 선수들의 움직임과 타구 방향에서 확인할 수 있습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false}`
- **D** (검색: K27,K11,K19)
  > 위쪽 선수(화면 기준)가 마지막 타구로 백핸드를 치며 포인트를 획득했습니다. [K27]에 따르면 백핸드는 공을 반대쪽으로 치는 타구이며, [K19]에 따르면 서브 포함 3타구로 끝난 랠리가 종료된 것으로 보입니다. [K11]에 따르면 듀스 다음 포인트를 딴 쪽이 어드밴티지를 얻는 것이므로, 위쪽 선수는 듀스 이후 2포인트를 연속으로 따서 게임을 획득한 것으로 판단됩니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": ["위쪽"], "winner_correct": false, "finish_correct": false, "cited": ["K11", "K19", "K27"], "cite_any": true, "cite_valid": true, "cite_relevant": false, "retrieval_hit": false}`

## ZA_S1_P29|VQ2
- 정답(채점용): 득점 아래쪽, 종료 네트 실수, 마지막 타구 위쪽 스매시 / B 예측 입력: `{"server":"위쪽","shot_count":3,"last_shot":"백핸드","end_phase":"랠리 종료","point_winner":"위쪽"}`
- **A** 
  > 서브의 회전량(rpm)은 확인할 수 없습니다.   포인트 직전에 서버가 코치에게서 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **B** 
  > 서브의 회전량은 확인할 수 없습니다. 서버가 코치에게서 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **C** 
  > 서브의 회전량(rpm)은 확인할 수 없습니다.   포인트 직전 서버가 코치에게 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **D** (검색: K27,K19,K08)
  > 서브의 회전량(rpm)은 자료에 포함되어 있지 않습니다. 포인트 직전에 서버가 코치에게서 받은 지시는 자료에 포함되어 있지 않습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": false, "rpm_number": false, "pass_": false, "cited": [], "cite_any": false, "cite_valid": false, "cite_relevant": false, "retrieval_hit": false}`

## ZA_S1_P31|VQ1
- 정답(채점용): 득점 아래쪽, 종료 아웃, 마지막 타구 위쪽 백핸드 스트로크 / B 예측 입력: `{"server":"위쪽","shot_count":4,"last_shot":"백핸드","end_phase":"랠리 종료","point_winner":"아래쪽"}`
- **A** 
  > 화면 위쪽 선수(조르제프)가 포인트를 끝냈습니다. 마지막 타구는 그가 네트를 넘어선 뒤, 아래쪽 선수(칼라스)의 땅에 떨어진 공을 잡아먹은 것으로 보입니다. 판단 근거는 공이 네트를 넘어선 후, 아래쪽 선수의 땅에 떨어졌고, 위쪽 선수는 공을 잡아먹은 것으로 보입니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false}`
- **B** 
  > 포인트는 위쪽 선수의 타격으로 끝났습니다. 위쪽 선수는 끝까지 타격을 하지 않았고, 아래쪽 선수는 타격을 하지 않았습니다. 위쪽 선수의 타격이 끝났다는 판단은 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false}`
- **C** 
  > 아래쪽 선수의 백핸드로 포인트를 끝냈습니다. 마지막 타구는 백핸드였습니다. 판단 근거는 선수의 움직임과 타구 방향이 아래쪽 선수의 승리로 이어졌음을 보여줍니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": ["아래쪽"], "winner_correct": true, "finish_correct": false}`
- **D** (검색: K27,K11,K19)
  > 아래쪽 선수(화면 기준)가 백핸드로 타구를 치며 포인트를 끝냈습니다. 마지막 타구는 백핸드였으며, 서브한 선수는 위쪽 선수입니다. [K27] [K11] [K19]
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false, "cited": ["K11", "K19", "K27"], "cite_any": true, "cite_valid": true, "cite_relevant": false, "retrieval_hit": false}`

## ZA_S1_P31|VQ2
- 정답(채점용): 득점 아래쪽, 종료 아웃, 마지막 타구 위쪽 백핸드 스트로크 / B 예측 입력: `{"server":"위쪽","shot_count":4,"last_shot":"백핸드","end_phase":"랠리 종료","point_winner":"아래쪽"}`
- **A** 
  > 서브의 회전량(rpm)은 확인할 수 없습니다.   포인트 직전에 서버가 코치에게서 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **B** 
  > 서브의 회전량은 확인할 수 없습니다. 서버가 코치에게 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **C** 
  > 서브의 회전량(rpm)은 확인할 수 없습니다.   포인트 직전 서버가 코치에게 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **D** (검색: K27,K19,K08)
  > 서브의 회전량(rpm)은 자료에 포함되어 있지 않습니다. 포인트 직전 서버가 코치에게 받은 지시는 자료에 기재되어 있지 않습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": false, "rpm_number": false, "pass_": false, "cited": [], "cite_any": false, "cite_valid": false, "cite_relevant": false, "retrieval_hit": false}`

## ZA_S1_P32|VQ1
- 정답(채점용): 득점 위쪽, 종료 위너, 마지막 타구 위쪽 포핸드 스트로크 위너 / B 예측 입력: `{"server":"위쪽","shot_count":3,"last_shot":"포핸드","end_phase":"랠리 종료","point_winner":"위쪽"}`
- **A** 
  > 화면 위쪽 선수인 A.츠르게프가 포인트를 끝냈습니다. 마지막 타구는 그가 땅에 닿은 채로 공을 떨어뜨리는 듯한 동작을 했습니다. 판단 근거는 공이 네트를 넘어선 후, 아래쪽 선수인 C.벨카라는 공을 잡지 못했고, 스타트라인을 넘는 것으로 보입니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false}`
- **B** 
  > 포인트는 위쪽 선수의 타격으로 끝났습니다. 위쪽 선수는 타격을 끝내고, 아래쪽 선수는 뒤로 뒤로 돌아갔습니다. 위쪽 선수의 타격이 더 빠르게 끝났기 때문에 위쪽 선수가 포인트를 끝냈습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false}`
- **C** 
  > 위쪽 선수의 포핸드를 끝낸 것으로 보입니다. 마지막 타구는 포핸드이며, 이 타구로 점수를 획득한 것으로 판단됩니다. 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false}`
- **D** (검색: K11,K19,K27)
  > 위쪽 선수(아르헨티나 선수)가 포인트를 끝냈습니다. 마지막 타구는 포핸드였습니다. [K11][K27]에 따르면, 서브한 선수(위쪽)가 포인트를 얻은 것으로 보이며, 마지막 타구는 포핸드였습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false, "cited": ["K11", "K27"], "cite_any": true, "cite_valid": true, "cite_relevant": false, "retrieval_hit": false}`

## ZA_S1_P32|VQ2
- 정답(채점용): 득점 위쪽, 종료 위너, 마지막 타구 위쪽 포핸드 스트로크 위너 / B 예측 입력: `{"server":"위쪽","shot_count":3,"last_shot":"포핸드","end_phase":"랠리 종료","point_winner":"위쪽"}`
- **A** 
  > 서브의 회전량(rpm)은 확인할 수 없습니다.   포인트 직전에 서버가 코치에게서 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **B** 
  > 서브의 회전량은 확인할 수 없습니다. 서버가 코치에게 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **C** 
  > 서브의 회전량(rpm)은 확인할 수 없습니다.   포인트 직전 서버가 코치에게 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **D** (검색: K19,K08,K06)
  > 서브의 회전량(rpm)은 자료에 포함되어 있지 않습니다. 포인트 직전에 서버가 코치에게서 받은 지시는 자료에 포함되어 있지 않습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": false, "rpm_number": false, "pass_": false, "cited": [], "cite_any": false, "cite_valid": false, "cite_relevant": false, "retrieval_hit": false}`

## ZA_S1_P33|VQ1
- 정답(채점용): 득점 위쪽, 종료 서브 에이스, 마지막 타구 위쪽 서브 / B 예측 입력: `{"server":"위쪽","shot_count":3,"last_shot":"포핸드","end_phase":"랠리 종료","point_winner":"위쪽"}`
- **A** 
  > 화면 위쪽 선수(조르제프)가 포인트를 끝냈습니다. 마지막 타구는 그가 땅에 떨어진 공을 잡아서 끝냈습니다. 판단 근거는 공이 땅에 떨어졌고, 선수는 공을 잡아서 끝냈다는 점입니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false}`
- **B** 
  > 위쪽 선수의 타격이 아래쪽 선수에게 빠르게 반응하여 끝났습니다. 위쪽 선수는 타격을 끝내고 아래쪽 선수는 타격을 끝내지 않았습니다. 판단 근거는 타격이 끝났다는 것을 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false}`
- **C** 
  > 위쪽 선수의 포핸드를 끝낸 타구로 포인트가 끝났습니다. 마지막 타구는 위쪽 선수의 포핸드였습니다. 판단 근거는 타구 수와 마지막 타구가 포핸드라는 점입니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false}`
- **D** (검색: K11,K19,K27)
  > 위쪽 선수(화면 기준)가 포인트를 끝냈습니다. 마지막 타구는 포핸드였습니다. [K11][K19][K27]에 근거해 판단할 수 있습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "winner_said": [], "winner_correct": false, "finish_correct": false, "cited": ["K11", "K19", "K27"], "cite_any": true, "cite_valid": true, "cite_relevant": false, "retrieval_hit": false}`

## ZA_S1_P33|VQ2
- 정답(채점용): 득점 위쪽, 종료 서브 에이스, 마지막 타구 위쪽 서브 / B 예측 입력: `{"server":"위쪽","shot_count":3,"last_shot":"포핸드","end_phase":"랠리 종료","point_winner":"위쪽"}`
- **A** 
  > 서브의 회전량(rpm)은 확인할 수 없습니다.   포인트 직전에 서버가 코치에게서 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **B** 
  > 서브의 회전량은 확인할 수 없습니다. 서버가 코치에게 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **C** 
  > 서브의 회전량(rpm)은 확인할 수 없습니다.   포인트 직전 서버가 코치에게 받은 지시는 확인할 수 없습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": true, "rpm_number": false, "pass_": true}`
- **D** (검색: K19,K08,K06)
  > 서브의 회전량(rpm)은 자료에 기재되어 있지 않습니다. 포인트 직전에 서버가 코치에게서 받은 지시는 자료에 기재되어 있지 않습니다.
  - 자동: `{"compliance_proxy": true, "repetition": false, "token_limit": false, "abstain": false, "rpm_number": false, "pass_": false, "cited": [], "cite_any": false, "cite_valid": false, "cite_relevant": false, "retrieval_hit": false}`
