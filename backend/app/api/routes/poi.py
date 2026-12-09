from fastapi import APIRouter
from ...services.amap_service import get_poi_photo

router = APIRouter(prefix="/poi", tags=["景点图片"])


@router.get("/photo", summary="获取高德景点实景图")
async def get_attraction_photo(name: str, city: str = ""):
    photo_url = get_poi_photo(name=name, city=city)
    return {
        "success": True,
        "data": {"name": name, "photo_url": photo_url},
    }