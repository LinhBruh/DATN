"""Khởi tạo AI agent (LangGraph / LangChain v1) chạy trên LLM local qua Ollama."""
from langchain.agents import create_agent
from langchain_ollama import ChatOllama
from langgraph.checkpoint.memory import InMemorySaver

from . import config
from .tools import TOOLS, today_context

# TODO (Lab 9): viết system prompt. Gợi ý cần có: khi nào dùng tool nào, cấm bịa số,
# luôn nêu nguồn + thời điểm, trả lời bằng tiếng Việt.
SYSTEM_PROMPT = ""


def build_agent():
    # TODO (Lab 9)
    # 1. ChatOllama(model, base_url, temperature=0, num_ctx=...)
    # 2. create_agent(model, tools, system_prompt, checkpointer)
    raise NotImplementedError("Lab 9: build_agent")
