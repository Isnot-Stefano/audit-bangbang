"""
审计小梆梆 - 提示词注册中心
统一管理所有AI模块的提示词
"""
from typing import Dict, Type
from .base import PromptTemplate
from .etl_cleaner import ETLCleanerPrompt, etl_cleaner_prompt
from .workpaper_reviewer import WorkpaperReviewerPrompt, workpaper_reviewer_prompt
from .workpaper_generator import WorkpaperGeneratorPrompt, workpaper_generator_prompt
from .audit_consultant import AuditConsultantPrompt, audit_consultant_prompt


# 提示词版本信息
PROMPT_REGISTRY_VERSION = "2.0.0"

# 提示词注册表
PROMPT_REGISTRY: Dict[str, PromptTemplate] = {
    "etl_cleaner": etl_cleaner_prompt,
    "workpaper_reviewer": workpaper_reviewer_prompt,
    "workpaper_generator": workpaper_generator_prompt,
    "audit_consultant": audit_consultant_prompt,
}

# 提示词类注册表
PROMPT_CLASS_REGISTRY: Dict[str, Type[PromptTemplate]] = {
    "etl_cleaner": ETLCleanerPrompt,
    "workpaper_reviewer": WorkpaperReviewerPrompt,
    "workpaper_generator": WorkpaperGeneratorPrompt,
    "audit_consultant": AuditConsultantPrompt,
}


def get_prompt(module_name: str) -> PromptTemplate:
    """
    获取指定模块的提示词实例

    Args:
        module_name: 模块名称
            - etl_cleaner: 极速净水机
            - workpaper_reviewer: AI复核官
            - workpaper_generator: 自动生产线
            - audit_consultant: 审计百宝箱

    Returns:
        PromptTemplate 实例

    Raises:
        ValueError: 模块名称不存在
    """
    if module_name not in PROMPT_REGISTRY:
        available = ", ".join(PROMPT_REGISTRY.keys())
        raise ValueError(f"未知的提示词模块: {module_name}. 可用模块: {available}")

    return PROMPT_REGISTRY[module_name]


def get_all_prompts() -> Dict[str, PromptTemplate]:
    """获取所有提示词实例"""
    return PROMPT_REGISTRY.copy()


def get_prompt_versions() -> Dict[str, str]:
    """获取所有提示词版本信息"""
    return {
        name: prompt.VERSION
        for name, prompt in PROMPT_REGISTRY.items()
    }


# 便捷导出
__all__ = [
    # 版本
    "PROMPT_REGISTRY_VERSION",

    # 注册表
    "PROMPT_REGISTRY",
    "PROMPT_CLASS_REGISTRY",

    # 函数
    "get_prompt",
    "get_all_prompts",
    "get_prompt_versions",

    # 提示词类
    "ETLCleanerPrompt",
    "WorkpaperReviewerPrompt",
    "WorkpaperGeneratorPrompt",
    "AuditConsultantPrompt",

    # 提示词实例
    "etl_cleaner_prompt",
    "workpaper_reviewer_prompt",
    "workpaper_generator_prompt",
    "audit_consultant_prompt",
]
