"""
Pydantic 数据模型
"""
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from enum import Enum


class AIProvider(str, Enum):
    """AI提供商枚举"""
    OPENAI = "openai"
    DEEPSEEK = "deepseek"
    CUSTOM = "custom"


class RiskLevel(str, Enum):
    """风险等级"""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class FindingSeverity(str, Enum):
    """问题严重程度"""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


# ============ 请求模型 ============

class CleanDataRequest(BaseModel):
    """数据清洗请求"""
    column_mapping: Dict[str, str] = Field(..., description="列映射关系")


class ConsultRequest(BaseModel):
    """咨询请求"""
    question: str = Field(..., description="咨询问题")
    context: Optional[str] = Field(None, description="上下文信息")


class AIConfigRequest(BaseModel):
    """AI配置请求"""
    provider: AIProvider = Field(..., description="AI提供商")
    api_key: str = Field(..., description="API密钥")
    api_base: Optional[str] = Field(None, description="API基础URL")
    model: Optional[str] = Field(None, description="模型名称")


class FillTemplateRequest(BaseModel):
    """填充模板请求"""
    data: List[Dict[str, Any]] = Field(..., description="要填充的数据")
    start_row: int = Field(2, description="数据起始行")
    column_config: Optional[Dict[str, str]] = Field(None, description="列配置")


# ============ 响应模型 ============

class ColumnInfo(BaseModel):
    """列信息"""
    name: str
    dtype: str
    sample_values: List[Any]


class ExcelReadResponse(BaseModel):
    """Excel读取响应"""
    columns: List[str]
    sheet_names: List[str]
    row_count: int
    sample_data: List[Dict[str, Any]]


class ColumnMappingResponse(BaseModel):
    """列映射响应"""
    mapping: Dict[str, str]
    confidence: float = Field(default=0.9)


class CleanedDataResponse(BaseModel):
    """清洗后数据响应"""
    data: List[Dict[str, Any]]
    row_count: int
    columns: List[str]


class ReviewFinding(BaseModel):
    """复核发现"""
    severity: FindingSeverity
    type: str
    location: str
    issue: str
    suggestion: str


class ReviewResponse(BaseModel):
    """复核响应"""
    findings: List[ReviewFinding]
    summary: str
    risk_level: RiskLevel


class ConsultResponse(BaseModel):
    """咨询响应"""
    answer: str
    references: Optional[List[str]] = None


class AgingBucket(BaseModel):
    """账龄分组"""
    count: int
    amount: float


class AgingAnalysisResponse(BaseModel):
    """账龄分析响应"""
    buckets: Dict[str, AgingBucket]
    total_count: int
    total_amount: float


class HealthResponse(BaseModel):
    """健康检查响应"""
    status: str
    version: str
    ai_provider: str
