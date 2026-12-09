from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # 应用基础配置
    app_name: str = "AI智能旅行规划师"
    app_version: str = "2.0.0"
    host: str = "0.0.0.0"
    port: int = 8000
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    # LLM 配置
    llm_model_id: str = "deepseek-chat"
    llm_api_key: str = ""
    llm_base_url: str = "https://api.deepseek.com"
    llm_timeout: int = 60

    # 高德地图 Web 服务 Key
    amap_api_key: str = ""

    # [创新4] SQLite 数据库路径
    db_path: str = "data/trips.db"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"

    def get_cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache()  # Python 内置装饰器：自动实现单例缓存！
def get_settings() -> Settings:
    return Settings()