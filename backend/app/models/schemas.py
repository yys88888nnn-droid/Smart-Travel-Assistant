from typing import List, Optional
from pydantic import BaseModel, Field


class Location(BaseModel):
    longitude: float = Field(..., description="经度")
    latitude: float = Field(..., description="纬度")


class Attraction(BaseModel):
    name: str
    address: str
    location: Location
    visit_duration: int = Field(default=120, description="建议游览时长(分钟)")
    description: str = ""
    category: str = "景点"
    ticket_price: int = 0
    image_url: Optional[str] = None  # [创新3] 预留高德实景图字段


class Meal(BaseModel):
    type: str  # breakfast / lunch / dinner
    name: str
    description: str = ""
    estimated_cost: int = 0


class Hotel(BaseModel):
    name: str
    address: str = ""
    location: Optional[Location] = None
    price_range: str = ""
    rating: str = ""
    distance: str = ""
    type: str = ""
    estimated_cost: int = 0


class WeatherInfo(BaseModel):
    date: str
    day_weather: str
    night_weather: str
    day_temp: int
    night_temp: int
    wind_direction: str = ""
    wind_power: str = ""


class Budget(BaseModel):
    total_attractions: int = 0
    total_hotels: int = 0
    total_meals: int = 0
    total_transportation: int = 0
    total: int = 0


class DayPlan(BaseModel):
    date: str
    day_index: int
    description: str
    transportation: str
    accommodation: str
    hotel: Optional[Hotel] = None
    attractions: List[Attraction] = []
    meals: List[Meal] = []


class TripPlan(BaseModel):
    id: Optional[int] = None  # [创新4] 存入 SQLite 后的主键 ID
    city: str
    start_date: str
    end_date: str
    days: List[DayPlan]
    weather_info: List[WeatherInfo] = []
    overall_suggestions: str = ""
    budget: Optional[Budget] = None


# ============ 请求与响应模型 ============

class TripRequest(BaseModel):
    city: str = Field(..., min_length=1, description="目的地城市")
    start_date: str = Field(..., description="开始日期 YYYY-MM-DD")
    end_date: str = Field(..., description="结束日期 YYYY-MM-DD")
    travel_days: int = Field(..., ge=1, le=15, description="旅行天数")
    transportation: str = "公共交通"
    accommodation: str = "舒适型酒店"
    preferences: List[str] = []
    free_text_input: str = ""


class RefineTripRequest(BaseModel):
    """[创新2] 对话式行程微调请求"""
    trip_id: Optional[int] = Field(default=None, description="数据库中的行程ID")
    current_plan: TripPlan = Field(..., description="当前的旅行计划")
    instruction: str = Field(..., min_length=1, description="用户的修改指令")


class TripRecordSummary(BaseModel):
    """[创新4] 历史行程列表摘要"""
    id: int
    title: str
    city: str
    start_date: str
    end_date: str
    travel_days: int
    created_at: str