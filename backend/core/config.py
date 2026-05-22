"""
审计小梆梆 - 核心配置
支持多种AI提供商的可配置设置
"""
from pydantic_settings import BaseSettings
from typing import Optional, Literal
from functools import lru_cache


class Settings(BaseSettings):
    """应用配置"""

    # 应用基础配置
    app_name: str = "审计小梆梆"
    app_version: str = "1.0.0"
    debug: bool = True

    # AI 提供商配置
    ai_provider: Literal["openai", "deepseek", "anthropic", "custom"] = "anthropic"

    # OpenAI 配置
    openai_api_key: Optional[str] = None
    openai_api_base: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-4-turbo-preview"

    # DeepSeek 配置
    deepseek_api_key: Optional[str] = None
    deepseek_api_base: str = "https://api.deepseek.com/v1"
    deepseek_model: str = "deepseek-chat"

    # Anthropic 配置
    anthropic_api_key: Optional[str] = None
    anthropic_api_base: str = "https://api.anthropic.com"
    anthropic_model: str = "claude-sonnet-4-5-20250929"

    # 自定义/私有化模型配置
    custom_api_key: Optional[str] = None
    custom_api_base: Optional[str] = None
    custom_model: Optional[str] = None

    # 数据库配置
    database_url: str = "sqlite:///./audit_bangbang.db"

    # 向量数据库配置
    chroma_persist_directory: str = "./chroma_db"

    # 文件上传配置
    max_upload_size: int = 50 * 1024 * 1024  # 50MB
    allowed_extensions: list = [".xlsx", ".xls", ".csv"]

    # 临时文件目录
    temp_directory: str = "./temp"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    def get_active_llm_config(self) -> dict:
        """获取当前激活的LLM配置"""
        if self.ai_provider == "openai":
            return {
                "provider": "openai",
                "api_key": self.openai_api_key,
                "api_base": self.openai_api_base,
                "model": self.openai_model
            }
        elif self.ai_provider == "deepseek":
            return {
                "provider": "deepseek",
                "api_key": self.deepseek_api_key,
                "api_base": self.deepseek_api_base,
                "model": self.deepseek_model
            }
        elif self.ai_provider == "anthropic":
            return {
                "provider": "anthropic",
                "api_key": self.anthropic_api_key,
                "api_base": self.anthropic_api_base,
                "model": self.anthropic_model
            }
        else:  # custom
            return {
                "provider": "custom",
                "api_key": self.custom_api_key,
                "api_base": self.custom_api_base,
                "model": self.custom_model
            }


@lru_cache()
def get_settings() -> Settings:
    """获取缓存的设置实例"""
    settings = Settings()
    # 调试输出
    print(f"[*] AI Provider: {settings.ai_provider}")
    print(f"[*] API Base: {settings.anthropic_api_base if settings.ai_provider == 'anthropic' else settings.openai_api_base}")
    return settings
