"""
审计小梆梆 - 提示词基础类
工程级提示词模板系统
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from pydantic import BaseModel
import json
import re


class PromptTemplate(ABC):
    """提示词模板基类"""

    # 模块版本号
    VERSION: str = "1.0.0"

    # 模块名称
    MODULE_NAME: str = "base"

    @property
    @abstractmethod
    def system_prompt(self) -> str:
        """系统提示词"""
        pass

    @property
    @abstractmethod
    def user_prompt_template(self) -> str:
        """用户提示词模板"""
        pass

    def format_user_prompt(self, **kwargs) -> str:
        """
        格式化用户提示词

        Args:
            **kwargs: 模板变量

        Returns:
            格式化后的用户提示词
        """
        template = self.user_prompt_template

        # 替换模板变量
        for key, value in kwargs.items():
            placeholder = "{" + key + "}"
            if placeholder in template:
                # 处理JSON序列化
                if isinstance(value, (dict, list)):
                    value = json.dumps(value, ensure_ascii=False, indent=2)
                elif value is None:
                    value = "无"
                template = template.replace(placeholder, str(value))

        # 检查是否还有未替换的变量
        remaining = re.findall(r'\{(\w+)\}', template)
        if remaining:
            # 将未提供的变量替换为"未提供"
            for var in remaining:
                template = template.replace("{" + var + "}", "未提供")

        return template

    def get_messages(self, **kwargs) -> List[Dict[str, str]]:
        """
        获取完整的消息列表

        Returns:
            [{"role": "system", "content": "..."}, {"role": "user", "content": "..."}]
        """
        return [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": self.format_user_prompt(**kwargs)}
        ]

    @staticmethod
    def parse_json_response(content: str) -> Dict[str, Any]:
        """
        解析AI返回的JSON响应

        处理各种格式：
        - 纯JSON
        - Markdown代码块包裹的JSON
        - 带有解释性文字的JSON

        Args:
            content: AI返回的原始内容

        Returns:
            解析后的字典
        """
        # 尝试提取JSON代码块
        json_patterns = [
            r'```json\s*([\s\S]*?)\s*```',  # ```json ... ```
            r'```\s*([\s\S]*?)\s*```',       # ``` ... ```
            r'\{[\s\S]*\}',                   # 直接匹配JSON对象
        ]

        for pattern in json_patterns:
            matches = re.findall(pattern, content, re.MULTILINE)
            for match in matches:
                try:
                    # 清理可能的前后空白和注释
                    cleaned = match.strip()
                    if cleaned.startswith('{') or cleaned.startswith('['):
                        return json.loads(cleaned)
                except json.JSONDecodeError:
                    continue

        # 最后尝试直接解析整个内容
        try:
            return json.loads(content.strip())
        except json.JSONDecodeError:
            return {"raw_content": content, "parse_error": True}

    def validate_response(self, response: Dict[str, Any]) -> bool:
        """
        验证响应是否符合预期格式

        子类可以覆盖此方法进行自定义验证

        Args:
            response: 解析后的响应字典

        Returns:
            是否有效
        """
        return not response.get("parse_error", False)


class AuditPromptMixin:
    """审计专业提示词混入类"""

    # 审计准则引用格式
    CAS_FORMAT = "《企业会计准则第{num}号——{name}》第{article}条"
    CSA_FORMAT = "《中国注册会计师审计准则第{num}号——{name}》第{article}条"

    # 风险等级定义
    RISK_LEVELS = {
        "critical": {
            "label": "致命",
            "description": "影响审计意见，必须立即整改",
            "color": "#dc2626"
        },
        "high": {
            "label": "高风险",
            "description": "可能导致重大错报，需重点关注",
            "color": "#ea580c"
        },
        "medium": {
            "label": "中风险",
            "description": "存在缺陷但不影响结论，建议改进",
            "color": "#ca8a04"
        },
        "low": {
            "label": "低风险",
            "description": "格式或表述问题，可接受",
            "color": "#16a34a"
        },
        "info": {
            "label": "信息",
            "description": "仅供参考的优化建议",
            "color": "#2563eb"
        }
    }

    # 审计认定类型
    ASSERTIONS = {
        "occurrence": "发生",
        "completeness": "完整性",
        "accuracy": "准确性",
        "cutoff": "截止",
        "classification": "分类",
        "presentation": "列报",
        "existence": "存在",
        "rights_obligations": "权利和义务",
        "valuation": "计价和分摊"
    }

    # 科目编码规律
    ACCOUNT_CODE_PATTERNS = {
        "1": "资产类",
        "2": "负债类",
        "3": "共同类",
        "4": "所有者权益类",
        "5": "成本类",
        "6": "损益类"
    }

    @staticmethod
    def format_cas_reference(num: int, name: str, article: int) -> str:
        """格式化企业会计准则引用"""
        return f"《企业会计准则第{num}号——{name}》第{article}条"

    @staticmethod
    def format_csa_reference(num: int, name: str, article: int) -> str:
        """格式化审计准则引用"""
        return f"《中国注册会计师审计准则第{num}号——{name}》第{article}条"
