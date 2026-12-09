### 文件 2：`backend/app/agents/planner.py`（并发编排 + SSE 流 + 对话微调）

import asyncio
import json
from typing import AsyncGenerator, Dict, Any
from hello_agents import SimpleAgent
from ..models.schemas import TripRequest, TripPlan, RefineTripRequest
from ..services.llm_service import get_llm
from ..services.amap_service import get_amap_mcp_tool
from ..services import trip_repo
from .prompts import (
    ATTRACTION_AGENT_PROMPT,
    WEATHER_AGENT_PROMPT,
    HOTEL_AGENT_PROMPT,
    PLANNER_AGENT_PROMPT,
    REFINER_AGENT_PROMPT,
)


class MultiAgentTripPlanner:
    """升级版多智能体旅行规划引擎（并发采集 + SSE进度 + 对话微调）"""

    def __init__(self):
        self.llm = get_llm()
        self.amap_tool = get_amap_mcp_tool()

    def _create_agent(self, name: str, prompt: str, use_map: bool = False) -> SimpleAgent:
        """每次任务创建轻量 Agent 实例，共享底层 LLM/MCP，彻底隔离历史上下文"""
        agent = SimpleAgent(name=name, llm=self.llm, system_prompt=prompt)
        if use_map:
            agent.add_tool(self.amap_tool)
        return agent

    def _extract_json(self, text: str) -> dict:
        """从大模型回复中稳健提取 JSON"""
        if "```json" in text:
            json_str = text.split("```json", 1)[1].split("```", 1)[0].strip()
        elif "```" in text:
            json_str = text.split("```", 1)[1].split("```", 1)[0].strip()
        elif "{" in text and "}" in text:
            json_str = text[text.find("{"): text.rfind("}") + 1]
        else:
            raise ValueError("LLM 返回内容中未找到有效 JSON")
        return json.loads(json_str)

    async def plan_trip_stream(self, request: TripRequest) -> AsyncGenerator[Dict[str, Any], None]:
        """[创新1] 并发采集 + 实时推送 SSE 进度流"""
        yield {"type": "progress", "percent": 10, "step": "init", "message": f"🚀 启动多智能体协作，正在并行采集【{request.city}】数据..."}

        # 构造 3 个采集任务
        pref_str = "、".join(request.preferences) if request.preferences else "热门景点"
        attraction_query = f"请搜索{request.city}的{pref_str}相关景点"
        weather_query = f"请查询{request.city}的天气预报"
        hotel_query = f"请搜索{request.city}的{request.accommodation}"

        async def run_task(key: str, label: str, name: str, prompt: str, query: str):
            agent = self._create_agent(name, prompt, use_map=True)
            result = await asyncio.to_thread(agent.run, query)
            return key, label, result

        # 并发启动 3 个采集 Agent！
        tasks = [
            asyncio.create_task(run_task("attraction", "景点搜索", "景点专家", ATTRACTION_AGENT_PROMPT, attraction_query)),
            asyncio.create_task(run_task("weather", "天气查询", "天气专家", WEATHER_AGENT_PROMPT, weather_query)),
            asyncio.create_task(run_task("hotel", "酒店推荐", "酒店专家", HOTEL_AGENT_PROMPT, hotel_query)),
        ]

        collected = {}
        completed_count = 0
        for coro in asyncio.as_completed(tasks):
            key, label, res = await coro
            collected[key] = res
            completed_count += 1
            percent = 10 + completed_count * 20  # 30% -> 50% -> 70%
            yield {"type": "progress", "percent": percent, "step": key, "message": f"✅ {label}专家已完成资料采集 ({completed_count}/3)"}

        # 步骤 4：行程规划专家汇总生成 JSON
        yield {"type": "progress", "percent": 80, "step": "planning", "message": "🧠 行程规划专家正在综合编排每日路线与预算..."}

        planner_prompt = f"""
请为以下需求生成 {request.travel_days} 天旅行计划：
- 城市：{request.city}
- 日期：{request.start_date} 至 {request.end_date}
- 交通偏好：{request.transportation}
- 住宿偏好：{request.accommodation}
- 旅行风格：{pref_str}
- 补充要求：{request.free_text_input or '无'}

【参考景点资料】
{collected.get('attraction', '')}

【参考天气资料】
{collected.get('weather', '')}

【参考酒店资料】
{collected.get('hotel', '')}
"""
        planner_agent = self._create_agent("行程规划专家", PLANNER_AGENT_PROMPT, use_map=False)
        raw_plan = await asyncio.to_thread(planner_agent.run, planner_prompt)

        plan_dict = self._extract_json(raw_plan)
        trip_plan = TripPlan(**plan_dict)

        # [创新4] 自动持久化到 SQLite
        trip_id = trip_repo.save_trip(trip_plan)
        trip_plan.id = trip_id

        yield {"type": "progress", "percent": 100, "step": "done", "message": "🎉 行程规划完成并已自动保存！"}
        yield {"type": "result", "data": trip_plan.model_dump()}

    async def refine_trip(self, request: RefineTripRequest) -> TripPlan:
        """[创新2] 对话式行程微调"""
        refiner_query = f"""
【当前旅行计划 JSON】
{request.current_plan.model_dump_json(indent=2)}

【用户修改指令】
{request.instruction}
"""
        refiner_agent = self._create_agent("行程微调专家", REFINER_AGENT_PROMPT, use_map=False)
        raw_updated = await asyncio.to_thread(refiner_agent.run, refiner_query)

        updated_dict = self._extract_json(raw_updated)
        updated_plan = TripPlan(**updated_dict)

        # 如果关联了数据库记录，同步更新 SQLite
        if request.trip_id:
            trip_repo.update_trip(request.trip_id, updated_plan)
            updated_plan.id = request.trip_id

        return updated_plan


_planner_instance: MultiAgentTripPlanner | None = None


def get_planner() -> MultiAgentTripPlanner:
    global _planner_instance
    if _planner_instance is None:
        _planner_instance = MultiAgentTripPlanner()
    return _planner_instance