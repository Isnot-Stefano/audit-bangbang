"""
AI 服务层 - 支持多提供商切换 (OpenAI, DeepSeek, Anthropic)
使用工程级提示词系统
"""
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from typing import Optional, List, Dict, Any, Union
from core.config import get_settings
from prompts import (
    etl_cleaner_prompt,
    workpaper_reviewer_prompt,
    workpaper_generator_prompt,
    audit_consultant_prompt,
)
from prompts.base import PromptTemplate
import json


class AIService:
    """可配置的AI服务 - 使用工程级提示词"""

    def __init__(self):
        self.settings = get_settings()
        self._llm = None

    def _get_llm(self) -> Union[ChatOpenAI, ChatAnthropic]:
        """获取或创建LLM实例"""
        if self._llm is None:
            config = self.settings.get_active_llm_config()
            provider = config.get("provider", "openai")

            if provider == "anthropic":
                self._llm = ChatAnthropic(
                    anthropic_api_key=config["api_key"],
                    anthropic_api_url=config["api_base"],
                    model=config["model"],
                    temperature=0.1,
                    max_tokens=8192  # 增大以支持复杂输出
                )
            else:
                # OpenAI, DeepSeek, Custom 都使用 OpenAI 兼容接口
                self._llm = ChatOpenAI(
                    api_key=config["api_key"],
                    base_url=config["api_base"],
                    model=config["model"],
                    temperature=0.1
                )
        return self._llm

    async def _invoke_with_prompt(
        self,
        prompt_template: PromptTemplate,
        **kwargs
    ) -> Dict[str, Any]:
        """
        使用提示词模板调用LLM

        Args:
            prompt_template: 提示词模板实例
            **kwargs: 模板变量

        Returns:
            解析后的JSON响应
        """
        llm = self._get_llm()

        messages = [
            SystemMessage(content=prompt_template.system_prompt),
            HumanMessage(content=prompt_template.format_user_prompt(**kwargs))
        ]

        response = await llm.ainvoke(messages)
        return prompt_template.parse_json_response(response.content)

    # ============ 极速净水机 (ETL Cleaner) ============

    async def analyze_columns(
        self,
        columns: List[str],
        sample_data: List[Dict],
        total_rows: int = 0,
        null_ratios: Optional[Dict[str, float]] = None,
        numeric_ranges: Optional[Dict[str, Dict]] = None,
        source_system_hint: str = "未知"
    ) -> Dict[str, Any]:
        """
        智能分析Excel列名，映射到标准审计数据模型

        使用M.T.P.C四维分析法进行列名识别与映射

        Args:
            columns: 列名列表
            sample_data: 样本数据（前5行）
            total_rows: 总行数
            null_ratios: 各列空值比例
            numeric_ranges: 数值列范围
            source_system_hint: 源系统提示

        Returns:
            结构化映射结果
        """
        result = await self._invoke_with_prompt(
            etl_cleaner_prompt,
            columns_json=columns,
            sample_data_json=sample_data[:5],
            total_rows=total_rows or len(sample_data),
            null_ratios=null_ratios or {},
            numeric_ranges=numeric_ranges or {},
            source_system_hint=source_system_hint
        )

        # 如果解析失败，返回简化格式以保持兼容
        if result.get("parse_error"):
            return self._fallback_column_mapping(columns, sample_data)

        # 转换为简化格式（兼容旧接口）
        if "column_mapping" in result:
            simple_mapping = {}
            for item in result["column_mapping"]:
                if isinstance(item, dict):
                    simple_mapping[item.get("source_column", "")] = item.get("target_field", "unknown")
            result["mapping"] = simple_mapping

        return result

    def _fallback_column_mapping(
        self,
        columns: List[str],
        sample_data: List[Dict]
    ) -> Dict[str, str]:
        """
        降级的列映射逻辑（当AI解析失败时使用）
        """
        mapping = {}
        keywords = {
            "date": ["日期", "date", "时间", "dt"],
            "voucher_no": ["凭证", "voucher", "jnl", "doc"],
            "description": ["摘要", "desc", "memo", "说明", "备注"],
            "debit": ["借方", "debit", "dr"],
            "credit": ["贷方", "credit", "cr"],
            "balance": ["余额", "balance", "bal"],
            "account_code": ["科目代码", "科目编码", "account code", "acct"],
            "account_name": ["科目名称", "科目", "account name"],
        }

        for col in columns:
            col_lower = col.lower()
            mapped = "unknown"
            for field, kws in keywords.items():
                if any(kw in col_lower for kw in kws):
                    mapped = field
                    break
            mapping[col] = mapped

        return {"mapping": mapping, "fallback": True}

    # ============ AI复核官 (Workpaper Reviewer) ============

    async def review_workpaper(
        self,
        content: str,
        workpaper_name: str = "未命名底稿",
        workpaper_ref: str = "WP-001",
        report_period: str = "2024年度",
        report_date: str = "2024-12-31",
        preparer: str = "编制人",
        prepare_date: str = "",
        account_subject: str = "未指定",
        client_name: str = "被审计单位",
        industry: str = "未指定",
        materiality_level: str = "未设定",
        performance_materiality: str = "未设定",
        opening_balance: str = "无",
        prior_period_data: str = "无",
        related_workpapers: str = "无"
    ) -> Dict[str, Any]:
        """
        AI复核底稿 - 执行M.T.C.C四层交叉检验

        检查项目：
        1. Tier 1: 算术完整性（勾稽关系）
        2. Tier 2: 公式与硬编码检测
        3. Tier 3: 准则合规性
        4. Tier 4: 舞弊迹象识别

        Returns:
            结构化复核报告
        """
        result = await self._invoke_with_prompt(
            workpaper_reviewer_prompt,
            workpaper_name=workpaper_name,
            workpaper_ref=workpaper_ref,
            report_period=report_period,
            report_date=report_date,
            preparer=preparer,
            prepare_date=prepare_date,
            account_subject=account_subject,
            client_name=client_name,
            industry=industry,
            materiality_level=materiality_level,
            performance_materiality=performance_materiality,
            workpaper_content=content,
            opening_balance=opening_balance,
            prior_period_data=prior_period_data,
            related_workpapers=related_workpapers
        )

        # 解析失败时返回兼容格式
        if result.get("parse_error"):
            return {
                "findings": [],
                "summary": result.get("raw_content", "复核完成，但无法解析结构化结果"),
                "risk_level": "unknown"
            }

        # 转换为简化格式（兼容旧接口）
        if "executive_summary" in result:
            result["summary"] = result["executive_summary"].get("one_line_summary", "复核完成")
        if "risk_assessment" in result:
            result["risk_level"] = result["risk_assessment"].get("risk_level", "Medium").lower()

        return result

    # ============ 自动生产线 (Workpaper Generator) ============

    async def generate_workpaper_memo(
        self,
        memo_type: str = "细节测试说明",
        account_name: str = "",
        account_code: str = "",
        ending_balance: str = "",
        opening_balance: str = "",
        period_change: str = "",
        test_objective: str = "",
        assertions: str = "",
        population_size: str = "",
        population_amount: str = "",
        sample_size: str = "",
        sample_amount: str = "",
        sampling_method: str = "",
        coverage_rate: str = "",
        procedures: str = "",
        test_results: str = "",
        exceptions: str = "",
        alternative_procedures: str = "",
        analytical_data: str = "",
        additional_info: str = ""
    ) -> Dict[str, Any]:
        """
        自动生成审计底稿说明

        支持类型：
        - 细节测试说明
        - 分析性程序说明
        - 控制测试说明
        - 函证说明
        - 盘点说明
        - 总结说明

        Returns:
            结构化底稿内容 + 格式化文本
        """
        result = await self._invoke_with_prompt(
            workpaper_generator_prompt,
            memo_type=memo_type,
            account_name=account_name,
            account_code=account_code,
            ending_balance=ending_balance,
            opening_balance=opening_balance,
            period_change=period_change,
            test_objective=test_objective,
            assertions=assertions,
            population_size=population_size,
            population_amount=population_amount,
            sample_size=sample_size,
            sample_amount=sample_amount,
            sampling_method=sampling_method,
            coverage_rate=coverage_rate,
            procedures=procedures,
            test_results=test_results,
            exceptions=exceptions,
            alternative_procedures=alternative_procedures,
            analytical_data=analytical_data,
            additional_info=additional_info
        )

        if result.get("parse_error"):
            return {
                "formatted_memo": result.get("raw_content", ""),
                "error": "无法解析结构化结果"
            }

        return result

    # ============ 审计百宝箱 (Audit Consultant) ============

    async def consult(
        self,
        question: str,
        context: Optional[str] = None,
        industry: Optional[str] = None,
        scenario: Optional[str] = None,
        considered_options: Optional[str] = None
    ) -> str:
        """
        审计准则咨询 - 模拟会计技术部(DPP)专家

        提供结构化专业解答：
        - 简明结论
        - 准则依据
        - 详细分析
        - 会计分录示例
        - 审计关注点
        - 实务案例

        Args:
            question: 咨询问题
            context: 问题背景
            industry: 行业背景
            scenario: 具体场景
            considered_options: 已考虑的方案

        Returns:
            格式化的专业回答
        """
        result = await self._invoke_with_prompt(
            audit_consultant_prompt,
            question=question,
            context=context or "无",
            industry=industry or "未指定",
            scenario=scenario or "无",
            considered_options=considered_options or "无"
        )

        # 如果成功解析，返回格式化回答
        if not result.get("parse_error") and "formatted_response" in result:
            return result["formatted_response"]

        # 否则返回原始内容
        return result.get("raw_content", str(result))

    async def consult_structured(
        self,
        question: str,
        context: Optional[str] = None,
        industry: Optional[str] = None,
        scenario: Optional[str] = None,
        considered_options: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        审计准则咨询 - 返回结构化数据

        Returns:
            完整的结构化响应（包含所有字段）
        """
        return await self._invoke_with_prompt(
            audit_consultant_prompt,
            question=question,
            context=context or "无",
            industry=industry or "未指定",
            scenario=scenario or "无",
            considered_options=considered_options or "无"
        )


# 全局实例
ai_service = AIService()
