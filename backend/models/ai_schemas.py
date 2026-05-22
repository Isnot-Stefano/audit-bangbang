"""
审计小梆梆 - AI响应Schema
使用Pydantic定义结构化输出格式
"""
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any, Literal
from datetime import datetime
from enum import Enum


# ============ 通用枚举 ============

class RiskLevel(str, Enum):
    """风险等级"""
    CRITICAL = "Critical"
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"
    INFO = "Info"


class Severity(str, Enum):
    """严重程度"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class ConfidenceLevel(str, Enum):
    """置信度等级"""
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


# ============ ETL清洗模块Schema ============

class ColumnMapping(BaseModel):
    """列映射结果"""
    source_column: str = Field(..., description="原始列名")
    target_field: str = Field(..., description="标准字段名")
    data_type: str = Field(default="STRING", description="数据类型")
    confidence: float = Field(..., ge=0, le=1, description="置信度分数")
    reasoning: str = Field(..., description="映射依据")
    transformation: Optional[str] = Field(None, description="转换函数")
    sample_transformed: Optional[List[str]] = Field(None, description="转换后样本")


class UnmappedColumn(BaseModel):
    """无法映射的列"""
    column: str = Field(..., description="列名")
    possible_type: Optional[str] = Field(None, description="可能的类型")
    suggestion: str = Field(..., description="建议处理方式")


class DataQualityWarning(BaseModel):
    """数据质量警告"""
    column: str = Field(..., description="列名")
    issue_type: str = Field(..., description="问题类型")
    severity: Severity = Field(..., description="严重程度")
    description: str = Field(..., description="问题描述")
    affected_rows: Optional[int] = Field(None, description="影响行数")
    sample_issues: Optional[List[str]] = Field(None, description="问题样本")


class PreprocessingStep(BaseModel):
    """预处理步骤"""
    step: int = Field(..., description="步骤序号")
    action: str = Field(..., description="操作描述")
    reason: str = Field(..., description="原因说明")
    priority: Literal["required", "recommended", "optional"] = Field(..., description="优先级")


class ETLCleanerResponse(BaseModel):
    """ETL清洗模块响应"""
    schema_version: str = Field(default="2.0", description="Schema版本")
    analysis_timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    source_system_detected: str = Field(..., description="识别的源系统")
    source_system_confidence: float = Field(..., ge=0, le=1)

    column_mapping: List[ColumnMapping] = Field(..., description="列映射结果")
    unmapped_columns: List[UnmappedColumn] = Field(default=[], description="无法映射的列")

    special_handling: Optional[Dict[str, Any]] = Field(None, description="特殊处理")
    data_quality_warnings: List[DataQualityWarning] = Field(default=[], description="数据质量警告")
    preprocessing_recommendations: List[PreprocessingStep] = Field(default=[], description="预处理建议")

    overall_mapping_confidence: float = Field(..., ge=0, le=1, description="整体映射置信度")
    human_review_required: bool = Field(default=False, description="是否需要人工审核")
    review_items: Optional[List[str]] = Field(None, description="需审核项目")


# ============ 复核模块Schema ============

class FindingLocation(BaseModel):
    """问题位置"""
    sheet: Optional[str] = Field(None, description="Sheet名称")
    cell_range: Optional[str] = Field(None, description="单元格范围")
    row_description: Optional[str] = Field(None, description="行描述")


class FindingIssue(BaseModel):
    """问题详情"""
    title: str = Field(..., description="问题标题")
    description: str = Field(..., description="问题描述")
    expected_value: Optional[str] = Field(None, description="预期值")
    actual_value: Optional[str] = Field(None, description="实际值")
    difference: Optional[str] = Field(None, description="差异")
    difference_percentage: Optional[str] = Field(None, description="差异百分比")


class FindingImpact(BaseModel):
    """问题影响"""
    financial_impact: Optional[str] = Field(None, description="财务影响")
    affected_accounts: Optional[List[str]] = Field(None, description="影响科目")
    audit_opinion_impact: Optional[str] = Field(None, description="对审计意见的影响")


class FindingRegulation(BaseModel):
    """准则引用"""
    primary_reference: str = Field(..., description="主要准则引用")
    secondary_references: Optional[List[str]] = Field(None, description="其他引用")
    quote: Optional[str] = Field(None, description="原文引用")


class FindingRecommendation(BaseModel):
    """整改建议"""
    action: str = Field(..., description="整改建议")
    responsible_party: Optional[str] = Field(None, description="责任人")
    deadline: Optional[str] = Field(None, description="建议期限")
    verification_method: Optional[str] = Field(None, description="验证方法")


class ReviewFinding(BaseModel):
    """复核发现"""
    finding_id: str = Field(..., description="发现编号")
    severity: RiskLevel = Field(..., description="严重程度")
    category: str = Field(..., description="类别")
    subcategory: Optional[str] = Field(None, description="子类别")

    location: FindingLocation = Field(..., description="位置")
    issue: FindingIssue = Field(..., description="问题")
    impact: FindingImpact = Field(..., description="影响")
    regulation: FindingRegulation = Field(..., description="准则依据")
    recommendation: FindingRecommendation = Field(..., description="建议")

    evidence_required: Optional[List[str]] = Field(None, description="需补充证据")
    follow_up_procedures: Optional[List[str]] = Field(None, description="后续程序")


class RiskAssessment(BaseModel):
    """风险评估"""
    overall_risk_score: int = Field(..., ge=0, le=100, description="整体风险分数")
    risk_level: RiskLevel = Field(..., description="风险等级")
    material_misstatement_risk: ConfidenceLevel = Field(..., description="重大错报风险")
    fraud_risk_indicators: int = Field(..., ge=0, le=5, description="舞弊风险指标")


class ExecutiveSummary(BaseModel):
    """执行摘要"""
    total_findings: int = Field(..., description="发现总数")
    critical_count: int = Field(default=0)
    high_count: int = Field(default=0)
    medium_count: int = Field(default=0)
    low_count: int = Field(default=0)
    info_count: int = Field(default=0)
    one_line_summary: str = Field(..., description="一句话总结")
    key_concerns: List[str] = Field(default=[], description="主要关注点")
    immediate_actions_required: List[str] = Field(default=[], description="需立即行动")


class WorkpaperReviewResponse(BaseModel):
    """底稿复核响应"""
    review_metadata: Dict[str, Any] = Field(..., description="复核元数据")
    risk_assessment: RiskAssessment = Field(..., description="风险评估")
    executive_summary: ExecutiveSummary = Field(..., description="执行摘要")
    findings: List[ReviewFinding] = Field(default=[], description="发现列表")
    passed_checks: Optional[List[Dict[str, str]]] = Field(None, description="通过的检查")
    review_limitations: Optional[List[str]] = Field(None, description="复核局限")
    audit_trail: Optional[Dict[str, Any]] = Field(None, description="审计轨迹")


# ============ 底稿生成模块Schema ============

class MemoObjective(BaseModel):
    """测试目标"""
    title: str = Field(default="一、测试目标")
    assertion_tested: List[str] = Field(..., description="测试认定")
    content: str = Field(..., description="目标内容")


class MemoScope(BaseModel):
    """测试范围"""
    title: str = Field(default="二、测试范围")
    population: Dict[str, Any] = Field(..., description="总体信息")
    sample: Dict[str, Any] = Field(..., description="样本信息")


class MemoProcedures(BaseModel):
    """测试程序"""
    title: str = Field(default="三、测试程序")
    steps: List[str] = Field(..., description="程序步骤")


class MemoResults(BaseModel):
    """测试结果"""
    title: str = Field(default="四、测试结果")
    summary: Dict[str, Any] = Field(..., description="结果汇总")
    details: str = Field(..., description="详细结果")


class ExceptionItem(BaseModel):
    """例外事项"""
    item_no: int = Field(..., description="序号")
    description: str = Field(..., description="描述")
    amount: Optional[str] = Field(None, description="金额")
    cause: Optional[str] = Field(None, description="原因")
    alternative_procedure: Optional[str] = Field(None, description="替代程序")
    result: Optional[str] = Field(None, description="结果")
    disposition: Optional[str] = Field(None, description="处理意见")


class MemoExceptions(BaseModel):
    """例外事项处理"""
    title: str = Field(default="五、例外事项及处理")
    items: List[ExceptionItem] = Field(default=[], description="例外事项")


class MemoConclusion(BaseModel):
    """审计结论"""
    title: str = Field(default="六、审计结论")
    content: str = Field(..., description="结论内容")
    opinion: Literal["满意", "基本满意", "不满意"] = Field(..., description="意见")
    further_action: Optional[str] = Field(None, description="后续行动")


class MemoContent(BaseModel):
    """底稿内容结构"""
    objective: MemoObjective
    scope: MemoScope
    procedures: MemoProcedures
    results: MemoResults
    exceptions: MemoExceptions
    conclusion: MemoConclusion
    preparer_note: Optional[Dict[str, str]] = Field(None, description="编制说明")


class WorkpaperGeneratorResponse(BaseModel):
    """底稿生成响应"""
    memo_metadata: Dict[str, Any] = Field(..., description="底稿元数据")
    structured_content: MemoContent = Field(..., description="结构化内容")
    formatted_memo: str = Field(..., description="格式化文本")
    quality_checklist: Dict[str, bool] = Field(..., description="质量检查清单")
    related_references: Optional[List[Dict[str, str]]] = Field(None, description="相关引用")


# ============ 咨询模块Schema ============

class RegulationBasis(BaseModel):
    """准则依据"""
    regulation_name: str = Field(..., description="准则名称")
    article: str = Field(..., description="条款号")
    quote: Optional[str] = Field(None, description="原文引用")
    relevance: Optional[str] = Field(None, description="关联说明")


class JournalEntry(BaseModel):
    """会计分录"""
    description: str = Field(..., description="分录说明")
    debit: List[Dict[str, str]] = Field(..., description="借方")
    credit: List[Dict[str, str]] = Field(..., description="贷方")


class JournalEntrySection(BaseModel):
    """分录部分"""
    title: str = Field(default="【会计分录示例】")
    applicable: bool = Field(default=False)
    entries: Optional[List[JournalEntry]] = Field(None)
    measurement_basis: Optional[str] = Field(None, description="计量基础")


class AuditConsiderations(BaseModel):
    """审计关注"""
    title: str = Field(default="【审计关注】")
    risk_points: List[str] = Field(default=[], description="风险点")
    recommended_procedures: List[str] = Field(default=[], description="建议程序")
    fraud_indicators: List[str] = Field(default=[], description="舞弊迹象")


class DetailedResponse(BaseModel):
    """详细回答"""
    conclusion: Dict[str, str] = Field(..., description="结论")
    regulation_basis: Dict[str, Any] = Field(..., description="准则依据")
    analysis: Dict[str, str] = Field(..., description="详细分析")
    journal_entry: Optional[JournalEntrySection] = Field(None, description="会计分录")
    audit_considerations: AuditConsiderations = Field(..., description="审计关注")
    practical_cases: Optional[Dict[str, Any]] = Field(None, description="实务案例")
    further_reading: Dict[str, List[str]] = Field(..., description="延伸阅读")


class AuditConsultantResponse(BaseModel):
    """咨询模块响应"""
    consultation_metadata: Dict[str, Any] = Field(..., description="咨询元数据")
    quick_answer: Dict[str, Any] = Field(..., description="快速回答")
    detailed_response: DetailedResponse = Field(..., description="详细回答")
    formatted_response: str = Field(..., description="格式化回答")
    disclaimers: List[str] = Field(default=[], description="免责声明")
    follow_up_questions: Optional[List[str]] = Field(None, description="后续问题")


# ============ 简化响应Schema（兼容旧接口）============

class SimpleETLResponse(BaseModel):
    """简化ETL响应"""
    mapping: Dict[str, str] = Field(..., description="列名映射")
    confidence: float = Field(default=0.8, ge=0, le=1)


class SimpleReviewResponse(BaseModel):
    """简化复核响应"""
    findings: List[Dict[str, Any]] = Field(default=[])
    summary: str = Field(...)
    risk_level: str = Field(default="medium")


class SimpleConsultResponse(BaseModel):
    """简化咨询响应"""
    answer: str = Field(...)
    references: Optional[List[str]] = Field(None)
