# JW 에이전트

브라우저에서 채팅하듯 쓰는 만능 AI 에이전트입니다. 한 에이전트가 네 가지 일을 합니다.

| 기능 | 예시 |
|---|---|
| 💬 대화형 도우미 | "양자컴퓨터를 중학생도 알게 설명해줘" |
| ⚙️ 업무 자동화 | "이 내용을 표로 정리해서 엑셀 파일로 만들어줘" |
| 🔎 정보 조사·요약 | "요즘 AI 에이전트 트렌드를 출처와 함께 요약해줘" |
| 👩‍💻 코딩 도우미 | "소수를 구하는 파이썬 코드를 만들고 실행해줘" |

## 어떻게 동작하나요?

- **두뇌**: Claude Opus 5.5 모델
- **작업 공간**: [Claude Managed Agents](https://platform.claude.com/docs/en/managed-agents/overview)
  Anthropic이 대화마다 전용 컨테이너(작은 컴퓨터)를 띄워 줍니다. 에이전트는 그 안에서
  명령 실행, 파일 읽기·쓰기, 웹 검색, 웹 페이지 읽기를 직접 합니다.
- **화면**: 이 저장소의 `server.py`(FastAPI)와 `static/index.html`(채팅 화면)

```
브라우저 (static/index.html)
   │  메시지 보내기 / 실시간 응답 받기
   ▼
server.py  ──▶  Anthropic Managed Agents (에이전트 + 작업 컨테이너)
```

에이전트가 만든 파일은 답변 아래에 **📎 만든 파일** 링크로 나타나서 바로 내려받을 수 있어요.
판단이 애매한 작업은 실행 전에 화면에 **허락 / 거절** 버튼이 뜹니다.

## 시작하기

### 1. 준비물

- Python 3.10 이상
- Anthropic API 키: https://platform.claude.com/settings/keys 에서 발급

### 2. 설치

```bash
git clone https://github.com/alphalotus0514-rgb/jw-project.git
cd jw-project
pip install -r requirements.txt
```

### 3. API 키 등록

macOS / Linux:
```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

Windows (PowerShell):
```powershell
$env:ANTHROPIC_API_KEY="sk-ant-..."
```

### 4. 에이전트 만들기 (처음 한 번만)

웹 조사 기능까지 쓰려면 `--open-web` 을 붙이세요.

```bash
python setup_agent.py --open-web
```

> `--open-web` 은 에이전트의 작업 컨테이너가 인터넷 어디든 접속할 수 있게 합니다.
> 웹 조사에는 필요하지만, 그만큼 비밀번호·개인 파일 같은 민감한 정보는 에이전트에게 주지 마세요.
> 빼고 실행하면 인터넷이 막혀서 웹 검색 결과가 나오지 않습니다.

만들어진 ID는 `agent_config.json` 에 저장됩니다. 지시문(`SYSTEM_PROMPT`)을 고친 뒤 다시 실행하면
새 에이전트를 만들지 않고 기존 에이전트를 업데이트합니다.

### 5. 실행

```bash
uvicorn server:app --reload
```

브라우저에서 http://localhost:8000 을 여세요.

## 비용 안내

- 모델 사용료: 입력 100만 토큰당 $4, 출력 100만 토큰당 $20 (Claude Opus 5.5)
- Managed Agents는 베타 기능이며, 토큰 비용과 별도로 **작업 컨테이너가 돌아간 시간**만큼 요금이 붙습니다.
- 대화 기록(세션)은 직접 지우기 전까지 Anthropic 쪽에 보관됩니다.
  [콘솔](https://platform.claude.com)의 Managed Agents → Sessions 에서 대화 내용과 비용을 확인할 수 있어요.

## 파일 구성

| 파일 | 하는 일 |
|---|---|
| `setup_agent.py` | 에이전트와 작업 환경을 만들거나 업데이트 (처음 한 번) |
| `server.py` | 웹 서버. 브라우저와 에이전트 사이에서 메시지를 전달 |
| `static/index.html` | 채팅 화면 |
| `agent_config.json` | 내 에이전트 ID (자동 생성, git에 올라가지 않음) |

## 고쳐 보기

- **에이전트 성격·규칙 바꾸기**: `setup_agent.py` 의 `SYSTEM_PROMPT` 를 고치고 `python setup_agent.py` 다시 실행
- **모든 도구 실행 전에 허락받기**: `setup_agent.py` 의 `"permission_policy": {"type": "auto"}` 를 `{"type": "always_ask"}` 로 변경
