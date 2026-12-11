"""Giao diện chatbot (Chainlit) gọi Agent API."""
import os

import chainlit as cl
import httpx

AGENT_URL = os.getenv("AGENT_URL", "http://localhost:8000")
TOOL_LABEL = {
    "get_current_air_quality": "dữ liệu realtime",
    "query_air_metrics": "semantic layer",
    "get_air_forecast": "dự báo",
    "search_guidelines": "tài liệu (RAG)",
}


@cl.on_chat_start
async def start():
    await cl.Message(
        content="Xin chào! Mình là trợ lý chất lượng không khí. Ví dụ, bạn có thể hỏi:\n"
        "- *Bây giờ không khí ở Cầu Giấy thế nào?*\n"
        "- *Tháng trước Hà Nội có bao nhiêu ngày PM2.5 vượt QCVN?*\n"
        "- *Chiều nay ở Quận 1 có nên cho trẻ ra ngoài chơi không?*"
    ).send()


@cl.on_message
async def on_message(msg: cl.Message):
    async with httpx.AsyncClient(timeout=300) as client:
        r = await client.post(f"{AGENT_URL}/chat", json={"message": msg.content, "thread_id": cl.context.session.id})
    if r.status_code != 200:
        await cl.Message(content=f"Lỗi từ Agent API ({r.status_code}).").send()
        return
    data = r.json()
    used = ", ".join(dict.fromkeys(TOOL_LABEL.get(t, t) for t in data["tools_used"])) or "không dùng công cụ"
    await cl.Message(content=f"{data['answer']}\n\n---\n*Nguồn: {used} · {data['model']} · {data['latency_s']}s*").send()
