"""API cho chatbot: POST /chat"""
import re
import time
import uuid

from fastapi import FastAPI
from langchain_core.messages import HumanMessage, ToolMessage
from pydantic import BaseModel

from . import config
from .graph import build_agent

app = FastAPI(title="AirQ Agent API")
agent = build_agent()


class ChatIn(BaseModel):
    message: str
    thread_id: str | None = None


class ChatOut(BaseModel):
    answer: str
    tools_used: list[str]
    latency_s: float
    model: str
    thread_id: str


@app.get("/health")
def health():
    return {"status": "ok", "model": config.LLM_MODEL}


@app.post("/chat", response_model=ChatOut)
def chat(body: ChatIn):
    thread_id = body.thread_id or str(uuid.uuid4())
    t0 = time.perf_counter()
    result = agent.invoke(
        {"messages": [{"role": "user", "content": body.message}]},
        config={"configurable": {"thread_id": thread_id}},
    )
    msgs = result["messages"]
    last_human = max(i for i, m in enumerate(msgs) if isinstance(m, HumanMessage))
    tools_used = [m.name for m in msgs[last_human:] if isinstance(m, ToolMessage)]
    answer = re.sub(r"<think>.*?</think>", "", msgs[-1].content, flags=re.S).strip()  # Qwen3 thinking
    return ChatOut(answer=answer, tools_used=tools_used, latency_s=round(time.perf_counter() - t0, 2),
                   model=config.LLM_MODEL, thread_id=thread_id)
