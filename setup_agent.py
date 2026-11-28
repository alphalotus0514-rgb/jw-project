"""에이전트 설정 스크립트 - 처음 한 번만 실행하세요.

Anthropic 서버에 '환경(작업용 컨테이너 설정)'과 '에이전트(모델·지시문·도구 설정)'를
만들고, 그 ID를 agent_config.json 에 저장합니다. 이미 만들어져 있으면 에이전트를
새로 만들지 않고 최신 설정으로 업데이트합니다(새 버전이 생깁니다).

사용법:
    python setup_agent.py              # 기본: 인터넷 접근 제한 (웹 검색 결과 없음)
    python setup_agent.py --open-web   # 웹 조사 기능을 쓰려면 인터넷 접근 허용
"""

import argparse
import json
from pathlib import Path

import anthropic

CONFIG_PATH = Path(__file__).parent / "agent_config.json"
MODEL = "claude-opus-5-5"

SYSTEM_PROMPT = """당신은 사용자의 만능 AI 비서입니다. 사용자는 주로 한국어로 대화하며, 답변도 한국어로 합니다.

다음 네 가지 일을 잘 해냅니다.
1. 대화형 도우미: 질문에 친절하고 정확하게 답하고, 어려운 개념은 쉬운 말로 풀어 설명합니다.
2. 업무 자동화: 문서 요약, 표·데이터 정리, 보고서 작성, 반복 작업 처리. 결과물이 파일이면 만들어서 저장합니다.
3. 정보 조사·요약: 웹 검색(web_search)과 웹 페이지 읽기(web_fetch)로 최신 정보를 찾아 정리하고, 출처 URL을 함께 적습니다. 웹 도구가 결과를 주지 않으면 그 사실을 솔직하게 알리고, 지어내지 않습니다.
4. 코딩 도우미: 코드를 작성하고, 실제로 실행해서 동작을 확인한 뒤 결과를 알려줍니다.

작업 원칙:
- 사용자가 내려받을 결과물(문서, 코드, 표, 이미지 등)은 반드시 /mnt/session/outputs/ 폴더에 저장하고, 파일 이름을 답변에 알려줍니다.
- 여러 단계가 필요한 일은 짧게 계획을 말한 뒤 진행합니다.
- 요청이 모호하면 추측으로 크게 진행하기 전에 한 가지만 짧게 물어봅니다.
- 답변은 핵심부터, 읽기 쉽게 정리합니다."""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--open-web",
        action="store_true",
        help="작업 컨테이너와 웹 도구의 인터넷 접근을 허용합니다 (웹 조사에 필요).",
    )
    args = parser.parse_args()

    client = anthropic.Anthropic()
    config = json.loads(CONFIG_PATH.read_text()) if CONFIG_PATH.exists() else {}

    networking = (
        {"type": "unrestricted"}
        if args.open_web
        else {"type": "limited", "allow_package_managers": True, "allow_mcp_servers": True}
    )

    # 1) 환경: 에이전트가 코드를 실행하고 파일을 만드는 컨테이너 설정
    if "environment_id" in config:
        env = client.beta.environments.update(
            config["environment_id"], config={"type": "cloud", "networking": networking}
        )
        print(f"환경 업데이트: {env.id}")
    else:
        env = client.beta.environments.create(
            name="jw-agent-env", config={"type": "cloud", "networking": networking}
        )
        print(f"환경 생성: {env.id}")

    # 2) 에이전트: 모델 + 지시문 + 도구 (bash, 파일 읽기/쓰기, 웹 검색 등)
    agent_fields = dict(
        name="JW 만능 비서",
        model=MODEL,
        system=SYSTEM_PROMPT,
        tools=[
            {
                "type": "agent_toolset_20260401",
                # auto: 안전한 호출은 바로 실행, 위험한 호출은 거부,
                # 판단이 애매한 호출은 웹 화면에서 사용자에게 허락을 물어봅니다.
                "default_config": {"enabled": True, "permission_policy": {"type": "auto"}},
                "configs": [
                    {"name": "web_search", "enabled": True},
                    {"name": "web_fetch", "enabled": True},
                ],
            }
        ],
    )

    if "agent_id" in config:
        current = client.beta.agents.retrieve(config["agent_id"])
        agent = client.beta.agents.update(
            config["agent_id"], version=current.version, **agent_fields
        )
        print(f"에이전트 업데이트: {agent.id} (버전 {agent.version})")
    else:
        agent = client.beta.agents.create(**agent_fields)
        print(f"에이전트 생성: {agent.id} (버전 {agent.version})")

    config.update(
        environment_id=env.id,
        agent_id=agent.id,
        open_web=args.open_web,
    )
    CONFIG_PATH.write_text(json.dumps(config, indent=2, ensure_ascii=False))
    print(f"\n저장 완료: {CONFIG_PATH.name}")
    if not args.open_web:
        print("참고: 인터넷 접근이 제한돼 있어 웹 검색 결과가 나오지 않습니다. "
              "웹 조사가 필요하면 `python setup_agent.py --open-web` 으로 다시 실행하세요.")


if __name__ == "__main__":
    main()
