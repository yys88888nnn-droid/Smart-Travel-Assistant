from dotenv import load_dotenv
from hello_agents import HelloAgentsLLM

load_dotenv()

_llm_instance: HelloAgentsLLM | None = None


def get_llm() -> HelloAgentsLLM:
    """获取全局唯一的 LLM 客户端（单例模式）"""
    global _llm_instance
    if _llm_instance is None:
        _llm_instance = HelloAgentsLLM()
        print(f"✅ LLM 初始化成功 | 提供商: {_llm_instance.provider} | 模型: {_llm_instance.model}")
    return _llm_instance