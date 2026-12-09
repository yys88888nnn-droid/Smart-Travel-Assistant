import asyncio
from app.agents.planner import get_planner
from app.models.schemas import TripRequest


async def test():
    req = TripRequest(
        city="杭州",
        start_date="2026-05-01",
        end_date="2026-05-02",
        travel_days=2,
        preferences=["自然风光"],
    )
    async for ev in get_planner().plan_trip_stream(req):
        if ev["type"] == "progress":
            print(f"[{ev['percent']}%] {ev['message']}")
        else:
            print("🎉 生成成功！已入库行程 ID =", ev["data"]["id"])


if __name__ == "__main__":
    asyncio.run(test())