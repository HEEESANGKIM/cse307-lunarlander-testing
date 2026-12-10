# Report-writing prompt

Copy the prompt below into a writing assistant that can read this repository. The requested deliverable is a report, but this file is only the prompt; do not treat it as the report itself.

## Prompt

당신은 CSE 307 캡스톤 프로젝트의 실험 보고서를 작성하는 기술 저자입니다. 현재 저장소의 README와 실제 구현, 저장된 실험 로그를 읽고 근거에 기반한 **영어 보고서**를 작성하세요. 보고서는 이 LunarLander 프로젝트를 처음 접하는 독자가 연구 질문, 방법, 결과, 한계, 재현 절차를 이해할 수 있도록 작성해야 합니다.

### 출력물과 범위

- 원고와 PDF를 `local-notes/report/`에 저장하고 PDF 이름은 `report.pdf`로 하세요.
- 이 저장소에서 완료된 Project 3 결과만 다루세요. Project 1이나 Project 2의 결과를 섞지 마세요.
- 아래의 확인된 업무 분담에 따라 짧은 **Contributions** 섹션을 포함하세요. 보고서 작성, PDF 편집, 발표 자료 및 시연 준비 업무는 기여도 목록에서 제외하세요.
- Heesang Kim: 입력 범위와 핀된 벤치마크 리비전 확인, 네트워크 및 속성 자료 연결, 빌드 환경 구성, C checker와 공통 실행 스크립트 구현, 빌드·checker 기록 정리, Method A 및 Method B 구현/실행, README 재현 명령 정리.
- Jeehun Chung: Method C grid search 구현/실행, C 탐색 전략 검토와 기록, fixed-candidate profile 실험, gap·endpoint·축별 영향 분석, 그래프 작성 및 비교 결과 해석.
- 공동: 연구 질문 및 속성 정의, witness replay 확인, 세 방법의 비교, 결론과 실험 한계 검토.
- 기여도 문구에 위 항목을 넘는 세부 작업이나 동등 기여를 임의로 추가하지 마세요.
- 학생의 기여와 구분되는 AI 및 도구 사용 사실은 방법 또는 재현성 부분에 간단히 기록할 수 있습니다.
- 보고서를 만들기 위해 실험 로그를 임의로 수정하거나 실험을 새로 실행하지 마세요. 새로운 실행을 하지 않는 한 저장된 관측값만 보고하세요.
- README, 과제 안내, 코드, 원본 벤치마크 자료, 결과 파일 사이에 차이가 있으면 저장된 원시 로그와 실행 코드를 우선해 확인하고, 해결되지 않는 차이는 명시하세요.

### 필수 내용

1. **Title, abstract, and project overview**
   - 질문을 명시적으로 제시하세요: 원본 속성의 허용 범위 안에 있는 8차원 입력 중 LunarLander C 네트워크가 `output[3] <= output[0]`을 만족하는 입력이 존재하는가?
   - 배열 인덱스는 0부터 시작하며, equality도 원래 속성 `output[3] > output[0]`의 위반이라고 설명하세요.
   - 결론은 “허용 입력의 반례가 확인되었다”로 제한하세요. 이는 착륙 성공/실패, 전체 상태 공간의 성질, 또는 실제 비행 안전성에 관한 결론이 아닙니다.
   - NeuroCodeBench의 pinned `lunarlander_15` 속성과 C 네트워크를 사용한 점, pinned revision `92901329b63d2efcb3b06305c7c3cf0d4192eae3`를 밝히세요. CPU 추론만 수행했고 시뮬레이터를 실행하지 않았다고 구분하세요.

2. **System and common checker**
   - 원본 속성의 여덟 입력 구간, 입력 순서 및 끝값 포함 여부를 확인하여 설명하세요. 범위는 핀된 원본 속성 파일 및 `code/scripts/build.py`와 대조하세요. `code/build/bounds.h`는 생성되는 빌드 산출물이므로 추적된 저장소 파일인 것처럼 인용하지 마세요.
   - 세 방법 모두 같은 C checker와 같은 network implementation을 사용했다는 점을 설명하세요. Checker가 입력 8개의 유효성/범위를 검사하고 실제 C 네트워크를 실행한 뒤 `output[0]`, `output[3]`, verdict를 기록한다는 점을 포함하세요.
   - 유효하지 않은 입력과 유효하지만 속성을 만족하는 입력을 구분하세요. Checker의 부동소수점 타입과 comparison semantics를 소스에서 확인하세요. 확인하지 않은 세부 구현을 추측하지 마세요.
   - 사용한 빌드 환경과 도구 버전, 컴파일러 플래그를 README 및 저장된 build metadata에서 확인해 기록하세요. Windows 재현 환경은 Windows 11 x86-64, Python 3.12.14, Clang 18.1.6 (Zig 0.13.0 경유)입니다. 실제 기록이 다르면 결과 파일에 적힌 값을 사용하세요. 플래그는 `-std=c11 -O2 -fno-fast-math -ffp-contract=off`입니다.

3. **Methods**
   - 공통 600초 상한과 “첫 번째 checker-confirmed violation에서 중단” 규칙을 설명하세요. 유한 후보 목록이 먼저 소진되면 실제 소요 시간과 종료 이유를 보고하세요.
   - A: seed 307의 허용 구간 내 uniform random 후보 생성.
   - B: 별도 AI 채팅에서 네트워크와 속성을 바탕으로 직접 제안한 입력. 응답 시간과 checker 실행 시간을 분리하고, 해당 응답의 시간은 후보 한 개의 생성 시간이나 일반적인 LLM 성능 측정치가 아님을 설명하세요.
   - C: coding assistant가 작성한 결정론적 endpoint/midpoint 격자 검색. 저장된 human review 기록은 Jeehun Chung이 corner-first 전략의 열거 방식을 확인하고 변경 없이 실행하도록 요청한 내용을 기록합니다. 검토 시점의 전후 관계를 서술하지 마세요.
   - “방법별 10분”은 최대 예산이지 실제 실행 시간이 아닙니다. 실제 소요 시간은 JSON 로그에서 가져오세요.

4. **Primary time-to-first-witness results**
   - `code/results/baseline.json`, `direct.json`, `assisted.json`에서 값을 직접 대조하고 비교표를 작성하세요. 최소한 method, 후보 생성/제안 시간(적용되는 경우), checker 시간, 전체 elapsed time, valid/invalid checker counts, verdict, stop reason, witness output scores, supporting JSON 경로를 포함하세요.
   - 원래 실험은 첫 반례에서 멈췄습니다. 각 `batch_size`를 실제 검사한 입력 수처럼 표현하지 마세요. B의 보관된 응답에는 32개 후보가 있지만 timed run에서는 첫 후보가 반례였으므로, 그 실행에서 실제 검사한 후보 수와 후속 전체 응답 분석을 구분하세요.
   - 저장된 기본값은 다음과 같습니다. 최종 표를 만들기 전에 JSON 로그의 정확한 값으로 검증하세요.
     - A: seed 307, valid 1, invalid 0, `checking_seconds` 약 0.007257, 첫 유효 후보에서 위반.
     - B: proposal wait 154.940 s, checker time 약 0.007142 s, total elapsed 약 154.947142 s, valid 1, invalid 0, 첫 후보에서 위반.
     - C: valid 1, invalid 0, `checking_seconds` 약 0.006166 s, 첫 코너 후보에서 위반.
   - 세 run의 checker SHA-256 및 pinned source revision이 일치하는지 확인하고, 일치하면 공통 checker를 사용했다는 재현성 근거로 제시하세요.
   - 세 JSON의 `witness.input`, `output0`, `output3`, `verdict`를 확인해 **각 방법의 witness를 정확히** 표나 간결한 목록으로 제시하세요. 각 witness replay 명령도 로그의 `replay` 필드에서 가져오세요. 숫자를 반올림해 재현 입력을 바꾸지 마세요.

5. **Follow-up fixed-candidate analysis**
   - 이 분석은 원래 시간 제한 검색과 별도임을 분명히 밝히세요. `code/results/profile/summary.json`, `checks.jsonl`, `code/results/profile-findings.md`를 사용하고, 원래 실행의 elapsed time이나 time-to-first-witness 결과처럼 표현하지 마세요.
   - 요약표에는 method, candidate set, checked/valid/invalid, unique valid, violations/holds, `output3 - output0` gap의 min/median/max를 넣으세요. 분모와 후보 구성을 함께 쓰세요.
   - 현재 저장된 집계는 A 1,024/1,024 violations (8개 seed × 128), B 32/32 (저장된 단일 응답), C 6,561/6,561 (3-level grid)입니다. 저장된 자료와 대조하여 숫자를 검증하세요.
   - 32개씩 맞춘 prefix 비교를 사용한다면 이것은 후보 수만 맞춘 비교이며, 분포·순서·proposal cost가 같아진 것은 아니라고 설명하세요.
   - endpoint 근접성 또는 axis별 paired endpoint effects를 포함할 경우 1% 구간 정의, 분석 단위와 부호 의미를 설명하고 반드시 summary JSON의 분모 및 수치와 대조하세요. 예를 들어 axis별 차이는 나머지 7개 축 설정을 고정한 저/고 endpoint 비교의 유한 차이이며 미분값이나 전체 안전성 증명이 아닙니다.
   - 모든 행 수준 데이터를 보고서에 복사하지 말고, 중요한 집계와 이를 검증할 파일 경로를 제시하세요. 추가 분석의 한계도 분명히 하세요.

6. **Findings, limitations, and conclusion**
   - 세 방법 모두 공통 checker로 반례를 찾았다는 핵심 관측을 설명하세요. 그 결과는 속성 위반 입력이 하나 이상 존재한다는 데 충분하지만, 전체 입력 영역을 증명하지는 않습니다.
   - 무작위 샘플링 1회, 단일 AI proposal 응답, 특정한 유한 격자, 첫 witness에서 멈춘 원래 시간 측정이라는 한계를 포함하세요. profile 결과가 모든 가능한 입력이나 다른 AI 세션을 대표한다고 일반화하지 마세요.
   - 모델 점수 비교를 실제 LunarLander 착륙 결과, 성공률, 궤적 또는 물리적 안전성으로 서술하지 마세요.
   - 과제 보고서 기준에 맞게 연구 질문, 방법, 비교, 발견, 한계 및 결과 재현 방법을 명확히 연결하세요.

7. **Reproducibility and evidence map**
   - README의 새 clone setup, build, verification 및 세 방법의 재현 명령을 정확히 옮기세요. Windows 및 Linux/macOS 안내를 구분하고, README에 없는 명령을 만들어내지 마세요.
   - `verify`가 수행하는 것과 수행하지 않는 것을 구분하세요. 즉, 저장된 baseline/smoke checks와 witness replay 검증은 timed direct/assisted 실험을 처음부터 재수행하는 것과 같지 않습니다.
   - 각 주요 결과 바로 옆이나 evidence table에 repository-relative path를 명시하세요. 특히 다음 자료를 적절히 연결하세요.
     - 질문, pinned source, setup/commands/version: `README.md`
     - 입력 검증과 속성 판정: `code/src/checker.c`, `code/scripts/build.py`, 핀된 원본 속성 파일. `code/build/bounds.h`는 생성 산출물로만 설명하세요.
     - 빌드 정보와 세 방법의 로직: `code/scripts/build.py`, `code/scripts/experiment.py`, `code/scripts/assisted.py`
     - 원래 결과와 row logs: `code/results/baseline.json`, `direct.json`, `assisted.json`, `*-checks.jsonl`, `comparison.md`
     - 후속 분석과 row evidence: `code/results/profile-findings.md`, `code/results/profile/summary.json`, `code/results/profile/checks.jsonl`, `code/scripts/profile_search.py`
     - AI proposal/review 기록: `code/prompts/direct-prompt.txt`, `direct-response.txt`, `direct-session.md`, `assisted-review.txt`, `code/inputs/direct-candidates.txt`
   - AI 사용을 설명할 때 README의 GPT-6.2 coding-assistant 기록과 별도 direct-proposal session 기록을 구분하세요. `direct.json`의 모델 라벨과 `direct-session.md`의 session ID가 다르므로 그 차이를 숨기거나 해소된 것처럼 쓰지 마세요. Prompt/response 파일을 확인하고, 없는 대화 내용을 직접 인용하거나 만들지 마세요.

### 정확성 검사

- 모든 수치, 단위, 반올림, 후보 수, 분모 및 gap 정의를 원시 JSON/JSONL에서 확인하세요. 계산값은 계산식과 출처를 밝히세요.
- Primary timed results와 follow-up fixed-candidate results를 한 실험처럼 합치지 마세요.
- 보고서의 주장마다 독자가 확인할 수 있는 정확한 repository-relative 파일을 표시하세요.
- 증거가 부족하거나 기록 간 불일치가 있으면 빈칸을 추측으로 채우지 말고 보고서 끝에 미해결 항목으로 적으세요.
- PDF를 만든 뒤 표, 수식, 파일 경로 및 witness 입력이 잘리지 않고 읽히는지 확인하세요.
