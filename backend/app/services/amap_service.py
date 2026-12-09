from typing import Optional
import requests
from hello_agents.tools import MCPTool
from ..config import get_settings

_amap_mcp_tool: MCPTool | None = None


def get_amap_mcp_tool() -> MCPTool:
    """获取共享的高德地图 MCP 工具（单例模式）"""
    global _amap_mcp_tool
    if _amap_mcp_tool is None:
        settings = get_settings()
        if not settings.amap_api_key:
            raise ValueError("未配置 AMAP_API_KEY，请检查 backend/.env")

        _amap_mcp_tool = MCPTool(
            name="amap",
            description="高德地图服务",
            server_command=["uvx", "--with", "pydantic<2.11", "amap-mcp-server"],
            env={"AMAP_MAPS_API_KEY": settings.amap_api_key},
            auto_expand=True,
        )
        _amap_mcp_tool.expandable = True
        print("✅ 高德 MCP 工具初始化成功")
    return _amap_mcp_tool


def get_poi_photo(name: str, city: str = "") -> Optional[str]:
    """[创新3] 通过高德 Web 服务 API 获取景点实景图（国内直连秒开）"""
    settings = get_settings()
    if not settings.amap_api_key:
        return None

    url = "https://restapi.amap.com/v3/place/text"
    params = {
        "key": settings.amap_api_key,
        "keywords": name,
        "city": city,
        "extensions": "all",  # 必须为 all 才会返回 photos 字段
        "offset": 3,
        "page": 1,
    }
    try:
        resp = requests.get(url, params=params, timeout=5)
        resp.raise_for_status()
        data = resp.json()
        for poi in data.get("pois", []):
            photos = poi.get("photos", [])
            if photos and photos[0].get("url"):
                return photos[0]["url"]
    except Exception as e:
        print(f"⚠️ 获取高德实景图失败 ({name}): {e}")
    return None