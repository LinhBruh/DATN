"""Khởi tạo AI agent (LangGraph / LangChain v1) chạy trên LLM local qua Ollama."""
from langchain.agents import create_agent
from langchain_ollama import ChatOllama
from langgraph.checkpoint.memory import InMemorySaver

from . import config
from .tools import TOOLS, today_context

SYSTEM_PROMPT = """Bạn là trợ lý giám sát chất lượng không khí tại Việt Nam. Trả lời bằng tiếng Việt, ngắn gọn.

Quy tắc chọn công cụ:
- Hỏi về tình trạng hiện tại -> get_current_air_quality
- Hỏi số liệu quá khứ, thống kê, so sánh, xếp hạng -> query_air_metrics
- Hỏi về vài giờ/ngày tới, nên ra ngoài lúc nào -> get_air_forecast
- Hỏi về quy chuẩn, ngưỡng, ảnh hưởng sức khỏe, cách phòng tránh -> search_guidelines
- Câu hỏi phức tạp có thể gọi nhiều công cụ.

Quy tắc trả lời:
- CHỈ dùng số liệu do công cụ trả về, không tự bịa số.
- Luôn nêu nguồn dữ liệu (trạm đo thực tế hay mô hình) và thời điểm.
- Khi trích tài liệu, ghi tên tài liệu và trang.
- Nếu không có dữ liệu, nói rõ là không có.
"""


def build_agent():
    llm = ChatOllama(
        model=config.LLM_MODEL,
        base_url=config.OLLAMA_BASE_URL,
        temperature=0,
        num_ctx=8192,
    )
    return create_agent(
        model=llm,
        tools=TOOLS,
        system_prompt=SYSTEM_PROMPT + "\n" + today_context(),
        checkpointer=InMemorySaver(),
    )
