"""에이전트 웹 서버.

실행:  uvicorn server:app --reload   →  브라우저에서 http://localhost:8000
(먼저 python setup_agent.py 를 한 번 실행해 agent_config.json 을 만들어야 합니다.)
"""

import json
from pathlib import Path
from urllib.parse import quote

import anthropic
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, Response, StreamingResponse
from pydantic import BaseModel

BASE = Path(__file__).parent
CONFIG_PATH = BASE / "agent_config.json"

if not CONFIG_PATH.exists():
    raise SystemExit("agent_config.json 이 없습니다. 먼저 `python setup_agent.py` 를 실행하세요.")
CONFIG = json.loads(CONFIG_PATH.read_text())

client = anthropic.Anthropic()
app = FastAPI(title="JW 에이전트")

# 화면에 보여줄 도구 이름
TOOL_LABELS = {
    "bash": "명령 실행",
    "read": "파일 읽기",
    "write": "파일 쓰기",
    "edit": "파일 수정",
    "glob": "파일 찾기",
    "grep": "내용 검색",
    "web_search": "웹 검색",
    "web_fetch": "웹 페이지 읽기",
}


class ChatRequest(BaseModel):
    session_id: str
    text: str


class ConfirmRequest(BaseModel):
    session_id: str
    tool_use_id: str
    allow: bool


def sse(data: dict) -> str:
    return f"data: {json.dumps(data, ensure_ascii=False)}\n\n"


def summarize_tool_input(name: str, tool_input: dict) -> str:
    for key in ("command", "query", "url", "file_path", "path", "pattern"):
        if key in tool_input:
            return str(tool_input[key])[:300]
    return json.dumps(tool_input, ensure_ascii=False)[:300]


@app.get("/")
def index():
    return FileResponse(BASE / "static" / "index.html")


@app.post("/api/sessions")
def create_session():
    """새 대화 = 새 세션(전용 작업 컨테이너가 붙습니다)."""
    session = client.beta.sessions.create(
        agent=CONFIG["agent_id"],
        environment_id=CONFIG["environment_id"],
        title="웹 채팅",
    )
    return {"session_id": session.id}


@app.post("/api/chat")
def chat(req: ChatRequest):
    """메시지를 보내고, 에이전트가 하는 일을 실시간(SSE)으로 브라우저에 전달합니다."""

    def events():
        try:
            # 스트림을 먼저 연 뒤 메시지를 보내야 초반 이벤트를 놓치지 않습니다.
            with client.beta.sessions.events.stream(session_id=req.session_id) as stream:
                client.beta.sessions.events.send(
                    session_id=req.session_id,
                    events=[{"type": "user.message",
                             "content": [{"type": "text", "text": req.text}]}],
                )
                for event in stream:
                    t = event.type
                    if t == "agent.message":
                        text = "".join(b.text for b in event.content if b.type == "text")
                        if text:
                            yield sse({"kind": "message", "text": text})
                    elif t == "agent.thinking":
                        yield sse({"kind": "thinking"})
                    elif t in ("agent.tool_use", "agent.mcp_tool_use"):
                        tool_input = getattr(event, "input", None) or {}
                        yield sse({
                            "kind": "tool",
                            "id": event.id,
                            "name": TOOL_LABELS.get(event.name, event.name),
                            "detail": summarize_tool_input(event.name, tool_input),
                            # "ask" 이면 사용자의 허락이 필요합니다
                            "needs_approval": getattr(event, "evaluated_permission", None) == "ask",
                        })
                    elif t == "session.error":
                        err = getattr(event, "error", None)
                        yield sse({"kind": "error",
                                   "text": getattr(err, "message", None) or str(err or "오류")})
                    elif t == "session.status_idle":
                        # requires_action = 허락 대기 중 → 스트림 유지
                        if event.stop_reason.type != "requires_action":
                            break
                    elif t == "session.status_terminated":
                        yield sse({"kind": "error", "text": "세션이 종료됐어요. 새 대화를 시작해 주세요."})
                        break
        except anthropic.APIStatusError as e:
            yield sse({"kind": "error", "text": f"API 오류 ({e.status_code}): {e.message}"})
        except anthropic.APIConnectionError:
            yield sse({"kind": "error", "text": "Anthropic 서버에 연결하지 못했어요."})
        yield sse({"kind": "done"})

    return StreamingResponse(events(), media_type="text/event-stream")


@app.post("/api/confirm")
def confirm(req: ConfirmRequest):
    """에이전트가 허락을 구한 작업을 승인/거절합니다."""
    client.beta.sessions.events.send(
        session_id=req.session_id,
        events=[{"type": "user.tool_confirmation",
                 "tool_use_id": req.tool_use_id,
                 "result": "allow" if req.allow else "deny"}],
    )
    return {"ok": True}


@app.post("/api/sessions/{session_id}/stop")
def stop(session_id: str):
    client.beta.sessions.events.send(
        session_id=session_id, events=[{"type": "user.interrupt"}]
    )
    return {"ok": True}


@app.get("/api/sessions/{session_id}/files")
def list_files(session_id: str):
    """에이전트가 /mnt/session/outputs/ 에 만든 파일 목록."""
    files = client.beta.files.list(scope_id=session_id, betas=["managed-agents-2026-04-01"])
    return [{"id": f.id, "name": f.filename, "size": f.size_bytes} for f in files.data]


@app.get("/api/files/{file_id}")
def download_file(file_id: str):
    try:
        meta = client.beta.files.retrieve_metadata(file_id)
    except anthropic.NotFoundError:
        raise HTTPException(404, "파일을 찾을 수 없어요.")
    data = client.beta.files.download(file_id).read()
    return Response(
        content=data,
        media_type=meta.mime_type or "application/octet-stream",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(meta.filename)}"},
    )
