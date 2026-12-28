# BioPilot

**연구자가 왜 기각했는지까지 기억하는 AI 연구 파트너**  
**AI research partner that remembers why you said no**

[한국어](#한국어) · [English](#english)

분석화학 실험실을 위한 ELN → Research Memory → Scientific Analysis → AI Partner.  
An ELN for analytical chemistry labs that keeps not only what was done, but why a condition changed and why an AI proposal was rejected.

**Live demo** (read-only, no backend):  
**https://lifst-coder.github.io/biopilot/?scenario=lab**

<!-- Demo GIF placeholder: replace the comment below with docs/images/demo.gif when a recording is ready.
![BioPilot demo](docs/images/demo.gif)
-->

> **Demo GIF** — slot reserved. Drop a short recording at `docs/images/demo.gif` and uncomment the image above.  
> **데모 GIF** — 자리만 비워 두었습니다. 녹화본을 `docs/images/demo.gif`에 넣고 위 주석을 해제하면 됩니다.

---

## 한국어

### 무엇을 기억하나

LC-MS/MS 잔류농약 분석법 개발은 조건을 하나씩 바꿔 보는 일의 연속이다. 남는 것은 회수율과 CSV이고, 사라지는 것은 **왜 그 조건을 바꿨는지**, **왜 AI의 제안을 기각했는지**다. BioPilot은 제안마다 채택·수정·기각과 **사유**를 불변 레코드로 남기고, 그 사유를 다음 비판과 다음 실험 제안에 다시 쓴다.

![#024 비판: 6월에 기각된 2×2 요인 실험의 사유를 기억하고 단일 변수 실험으로 대체한다](docs/images/02-critic-decision-feedback.png)

<sub>Research AI. 넉 달 전 연구자가 "인력이 없다"며 기각한 2×2 요인 실험을 다시 내밀지 않고, 그 사유를 인용하며 단일 변수 실험으로 바꿔 제안한다.</sub>

시간이 3분뿐이라면 데모를 연 뒤 화면 위 안내 바의 ①→④를 누르면 된다  
(기록 → 기준 실험과 비교 → AI 비판 → 연구자 결정이 다음 제안에 반영된 모습).

다른 시나리오: [단일 프로젝트 7개 실험](https://lifst-coder.github.io/biopilot/?scenario=reference)

### 빠른 시작

요구 사항: Python 3.11, Node 22.

```bash
cd backend
uv venv -p 3.11 .venv && source .venv/bin/activate   # 또는 python3.11 -m venv .venv
pip install -e ".[dev]"
uvicorn app.main:app --reload            # 빈 DB면 마이그레이션 → 자동 시드 → 검색 인덱스 동기화
```

```bash
cd frontend
npm ci
npm run dev                              # http://localhost:5173 (/api → :8000 프록시)
```

6개월치 연구실 시드(`lab`)로 실행:

```bash
cd backend && BIOPILOT_SEED_PROFILE=lab BIOPILOT_DATABASE_URL=sqlite:///./lab.db uvicorn app.main:app --reload
```

| 설정 (`backend/.env` 또는 환경변수) | 기본값 | 설명 |
|---|---|---|
| `BIOPILOT_DATABASE_URL` | `sqlite:///./biopilot.db` | DB 위치 |
| `BIOPILOT_SEED_PROFILE` | `reference` | 빈 DB 시드: `reference` \| `lab` |
| `ANTHROPIC_API_KEY` | (없음) | 있으면 Claude 생성 모드 |
| `BIOPILOT_FORCE_RULES_MODE` | `false` | 키가 있어도 규칙 모드 |

백엔드 없이 데모만 보려면: `cd frontend && npm run demo:export && npm run dev:demo`

자세한 재시드·검사 명령은 아래 [로컬 실행](#로컬-실행과-검사)에 있다.

### 현재 상태 (솔직하게)

- **공개 데모는 규칙 모드다.** GitHub Pages 빌드는 정적 파일이고 `ANTHROPIC_API_KEY`가 없다. 비판·정리본·Q&A는 결정론적 규칙 엔진이 만들며, 화면 스키마는 Claude 모드와 같다. Claude 문장을 보려면 로컬에서 키를 넣고 백엔드를 실행해야 한다.
- **공개 데모는 읽기 전용이다.** 조회, 추천 질문, 리포트 내려받기, 예시 프로토콜 조건 추출은 된다. 저장·기각 입력은 "데모 · 읽기 전용" 안내가 뜬다. 기각 사유를 직접 넣고 비판을 다시 돌리려면 로컬 실행이 필요하다.
- **인증·권한은 없다.** 단일 연구실 데모 범위다. 공개 서버에 올리려면 앞단에 인증이 필요하다.
- **qc-validator**는 브라우저에서 단독 실행되는 별도 도구다. 본편 CI·Pages에는 아직 연결되어 있지 않다.
- 알려진 한계와 백로그는 [docs/internal/ISSUES.md](docs/internal/ISSUES.md)에 있다.

### 화면

| | |
|---|---|
| ![Notebook: #024](docs/images/01-notebook-record.png) | ![교차 프로젝트 회상](docs/images/03-cross-project-recall.png) |
| **Notebook** — 기준 실험 대비 바뀐 조건과 저장된 QC 결과를 먼저 보여 준다. | **교차 프로젝트 회상** — 다른 프로젝트에서 같은 흡착제를 쓴 기록과 그때의 기각 사유가 비판보다 먼저 나온다. |
| ![Research AI #024](docs/images/02-critic-decision-feedback.png) | ![Records: 실패 아카이브](docs/images/04-records-failure-archive.png) |
| **Research Critic** — 현재 데이터로 확정할 수 없는 이유, 누락 대조군, 과거 기각 사유를 반영한 대체 제안. | **Records** — 같은 실패의 반복, 작업자 차이, 기록 공백. |
| ![Protocols 버전 계보](docs/screenshots/protocols/after/protocols-lineage-1440.png) | ![Protocols 실행 390px](docs/screenshots/protocols/after/run-390.png) |
| **Protocols** — SOP 버전별로 저장된 QC가 얼마나 통과했는지. | **실험대 실행** — 휴대폰 폭에서 단계를 체크하고, 프로토콜과 다른 점이 실험 기록이 된다. |

### 아키텍처

```
 연구자 입력                                                              연구자 결정 + 사유
     │                                                                          ▲   │
     ▼                                                                          │   ▼
┌──────────┐  DTO   ┌─────────────┐        ┌───────────────┐  Evidence  ┌──────┴──────┐
│ L1  ELN  │──────▶│ L2 Memory   │──────▶ │ L3 Analysis   │──────────▶│ L4 Partner  │
│ 원본 기록 │        │ 계보·diff·  │  diff  │ 결정론적 계산  │  metrics   │ 비판·가설·  │
│ (불변)   │───────────────────────────▶│ (Python)      │  compare   │ 제안·결정   │
└──────────┘  CSV   │ 검색·회상·  │        └───────────────┘            └─────────────┘
                    │ 실패 아카이브│◀── app/wiring.py
                    └─────────────┘
```

숫자는 L3 Python이 저장된 CSV에서 계산하고, L4는 그 결과를 근거 칩으로만 인용한다. AI 문장에 근거 없는 숫자가 있으면 규칙 모드 결과로 대체한다. 상세 계약은 [ARCHITECTURE.md](ARCHITECTURE.md).

### 데모에서 눌러 볼 순서

[lab 데모](https://lifst-coder.github.io/biopilot/?scenario=lab) — 잔류농약 30 + 유기산 12 실험, 결정 이력 14건.

1. **Notebook → #024** — 기준 #018 대비 추출 시간 10→5분, 흡착제 C18→GCB. 평균 회수율 약 62%, QC 불합격.
2. **Research AI → #024** — "현재 데이터로 확정 불가". **반영된 연구자 결정**: 6월에 인력 부족으로 기각된 2×2 대신 단일 변수 실험.
3. 프로젝트를 **유기산**으로 바꾸고 Research AI → **#OA06** — 잔류농약 프로젝트의 PSA 사용 이력과 그때의 결론.
4. **Records** — 작업자 차이(#029/#030), 실패 아카이브(#014→#015→#016, MgSO4 lot).
5. **Protocols** — SOP 버전별 QC 통과. "+ 붙여넣어 새 프로토콜" → "예시 원문 넣기" → "조건 추출".
6. **Overview** 검색에 `#OA02` — 잔류농약 #011 메모가 회상된다.

실험 코드(`#024`)를 누르면 그 실험으로 이동한다. 키보드 안내는 `?`.

### 로컬 실행과 검사

```bash
cd backend && ruff check . && ruff format --check . && mypy app && pytest && python -m app.scripts.export_openapi --check
cd frontend && npm run check:api && npm run typecheck && npm test && npm run build
cd frontend && E2E_PYTHON=../backend/.venv/bin/python npm run e2e
```

시드를 처음 상태로 되돌릴 때만 DB와 `eln_storage`를 지운다. 실제 기록이 쌓인 DB는 지우지 말고 Alembic revision을 추가한다.

배치 QC 검증 도구: [qc-validator/README.md](qc-validator/README.md) (`qc-validator/dist/index.html`을 브라우저로 연다).

### Built with an AI team

BioPilot은 한국인 솔로 창업자 **김태균 ([lifst-coder](https://github.com/lifst-coder))** 이 AI 팀과 함께 만들었다. 모듈별 세션이 병렬로 작업했고, 경계·계약·테스트 규칙은 [docs/internal/CLAUDE.md](docs/internal/CLAUDE.md)에 남아 있다. 사람은 제품 판단과 연구실 이야기를 맡고, AI 팀은 구현·측정·문서화를 맡았다.

### 더 읽을 것

- 구조와 계약: [ARCHITECTURE.md](ARCHITECTURE.md)
- 성능(1000 실험): [PERFORMANCE.md](PERFORMANCE.md) · 보안·견고성: [SECURITY_REVIEW.md](SECURITY_REVIEW.md)
- 시드 시나리오: [backend/app/seed/SCENARIO.md](backend/app/seed/SCENARIO.md)
- 내부 작업 문서: [docs/internal/](docs/internal/README.md)
- 라이선스: [MIT](LICENSE)

---

## English

### What it remembers

Analytical method development is a long chain of “change one condition and see.” Recovery numbers and CSV files survive. The reasons do not: why a condition changed, and why a researcher rejected an AI proposal. BioPilot stores accept / modify / reject decisions **with the reason**, then uses that reason in the next critique and the next experiment design.

![Research AI on #024: a June rejection is remembered, and a single-factor experiment is proposed instead](docs/images/02-critic-decision-feedback.png)

<sub>Four months later, the critic does not repeat a 2×2 factorial the researcher rejected for lack of staff. It quotes that reason and proposes a single-factor follow-up.</sub>

If you only have three minutes, open the demo and follow the guide bar ①→④  
(record → compare with the baseline → AI critique → a later proposal that uses the researcher’s decision).

Smaller scenario: [7 experiments, one project](https://lifst-coder.github.io/biopilot/?scenario=reference)

### Quick start

Requirements: Python 3.11, Node 22.

```bash
cd backend
uv venv -p 3.11 .venv && source .venv/bin/activate   # or: python3.11 -m venv .venv
pip install -e ".[dev]"
uvicorn app.main:app --reload            # empty DB: migrate → auto-seed → sync search index
```

```bash
cd frontend
npm ci
npm run dev                              # http://localhost:5173 (proxies /api to :8000)
```

Six-month lab seed:

```bash
cd backend && BIOPILOT_SEED_PROFILE=lab BIOPILOT_DATABASE_URL=sqlite:///./lab.db uvicorn app.main:app --reload
```

| Setting (`backend/.env` or environment) | Default | Meaning |
|---|---|---|
| `BIOPILOT_DATABASE_URL` | `sqlite:///./biopilot.db` | Database path |
| `BIOPILOT_SEED_PROFILE` | `reference` | Seed for an empty DB: `reference` \| `lab` |
| `ANTHROPIC_API_KEY` | (unset) | Enables Claude generation mode |
| `BIOPILOT_FORCE_RULES_MODE` | `false` | Stay in rules mode even if a key is set |

Backend-less demo locally: `cd frontend && npm run demo:export && npm run dev:demo`

### Status (honest)

- **The public demo runs in rule mode.** The GitHub Pages build is static and has no `ANTHROPIC_API_KEY`. Critiques, digests, and Q&A come from the deterministic rules engine. The UI schema is the same as Claude mode. To see Claude output, run the backend locally with a key.
- **The public demo is read-only.** Browsing, suggested questions, report download, and example protocol extraction work. Writes show a “demo · read-only” notice. To reject a proposal with a reason and re-run the critic, run locally.
- **There is no authentication.** That is intentional for a single-lab demo. A public deployment needs an auth proxy in front.
- **qc-validator** is a separate in-browser tool. It is not wired into this repo’s CI or Pages deploy yet.
- Known limits and the backlog live in [docs/internal/ISSUES.md](docs/internal/ISSUES.md).

### Screens

The screenshots above are the same product: Notebook, cross-project recall, Research Critic with decision feedback, Records failure archive, and Protocols lineage / bench run.

### Architecture

Numbers are computed in Python from stored CSVs. The partner layer may only cite those results as evidence chips. If a model sentence contains a number that is not in the evidence list, BioPilot falls back to the rules-mode result. Contracts: [ARCHITECTURE.md](ARCHITECTURE.md).

### Suggested demo path

[Open the lab demo](https://lifst-coder.github.io/biopilot/?scenario=lab) — 30 pesticide + 12 organic-acid experiments, 14 recorded decisions.

1. **Notebook → #024** — versus baseline #018: extraction 10→5 min, sorbent C18→GCB. Mean recovery about 62%, QC fail.
2. **Research AI → #024** — “cannot decide with current data.” **Decisions already applied**: a June rejection for lack of staff replaced a 2×2 with single-factor follow-ups.
3. Switch the project to **organic acids**, then Research AI → **#OA06** — PSA history from the pesticide project, including the earlier conclusion.
4. **Records** — operator difference (#029/#030) and the failure archive (#014→#015→#016, MgSO4 lot).
5. **Protocols** — QC pass rate by SOP version. Paste flow: “예시 원문 넣기” → “조건 추출”.
6. **Overview** search `#OA02` — recalls the pesticide-project note on #011.

Click any experiment code (`#024`) to open that record. Press `?` for keyboard shortcuts.

### Checks

```bash
cd backend && ruff check . && ruff format --check . && mypy app && pytest && python -m app.scripts.export_openapi --check
cd frontend && npm run check:api && npm run typecheck && npm test && npm run build
cd frontend && E2E_PYTHON=../backend/.venv/bin/python npm run e2e
```

Batch QC tool: [qc-validator/README.md](qc-validator/README.md) (open `qc-validator/dist/index.html` in a browser).

### Built with an AI team

BioPilot is built by Korean solo founder **김태균 ([lifst-coder](https://github.com/lifst-coder))** with an AI team. Module sessions worked in parallel; the boundary, contract, and test rules are in [docs/internal/CLAUDE.md](docs/internal/CLAUDE.md). The founder owns product judgment and the lab story. The AI team owns implementation, measurement, and documentation.

### Further reading

- Architecture: [ARCHITECTURE.md](ARCHITECTURE.md)
- Performance (1,000 experiments): [PERFORMANCE.md](PERFORMANCE.md) · Security review: [SECURITY_REVIEW.md](SECURITY_REVIEW.md)
- Seed scenario: [backend/app/seed/SCENARIO.md](backend/app/seed/SCENARIO.md)
- Internal working notes: [docs/internal/](docs/internal/README.md)
- License: [MIT](LICENSE)
