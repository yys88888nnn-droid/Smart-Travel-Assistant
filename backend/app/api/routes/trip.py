import json
from fastapi import APIRouter, HTTPException
from sse_starlette.sse import EventSourceResponse
from ...models.schemas import TripRequest, RefineTripRequest
from ...agents.planner import get_planner
from ...services import trip_repo

router = APIRouter(prefix="/trip", tags=["旅行规划"])


@router.post("/plan/stream", summary="流式生成旅行计划(SSE)")
async def plan_trip_stream(request: TripRequest):
    async def event_generator():
        try:
            planner = get_planner()
            async for event in planner.plan_trip_stream(request):
                yield {"data": json.dumps(event, ensure_ascii=False)}
        except Exception as e:
            yield {
                "data": json.dumps(
                    {"type": "error", "message": f"生成旅行计划失败: {str(e)}"},
                    ensure_ascii=False,
                )
            }

    return EventSourceResponse(event_generator())


@router.post("/refine", summary="对话式微调旅行计划")
async def refine_trip(request: RefineTripRequest):
    try:
        planner = get_planner()
        updated_plan = await planner.refine_trip(request)
        return {"success": True, "message": "行程微调成功", "data": updated_plan}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"行程微调失败: {str(e)}")


@router.get("/history", summary="获取历史旅行计划列表")
async def get_trip_history():
    records = trip_repo.list_trips()
    return {"success": True, "data": records}


@router.get("/{trip_id}", summary="获取指定历史行程详情")
async def get_trip_detail(trip_id: int):
    plan = trip_repo.get_trip_by_id(trip_id)
    if not plan:
        raise HTTPException(status_code=404, detail="未找到该旅行计划")
    return {"success": True, "data": plan}


@router.delete("/{trip_id}", summary="删除指定历史行程")
async def delete_trip(trip_id: int):
    deleted = trip_repo.delete_trip(trip_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="未找到该旅行计划")
    return {"success": True, "message": "删除成功"}