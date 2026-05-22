"""
数据清洗API路由 - 极速净水机
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
from typing import Optional
import json

from services.excel_service import excel_service
from services.ai_service import ai_service
from models.schemas import (
    ExcelReadResponse,
    ColumnMappingResponse,
    CleanDataRequest,
    CleanedDataResponse
)

router = APIRouter(prefix="/cleaner", tags=["数据清洗"])


@router.post("/upload", response_model=ExcelReadResponse)
async def upload_excel(
        file: UploadFile = File(...),
        sheet_name: Optional[str] = None
):
    """
    上传Excel文件并解析

    - 支持 .xlsx, .xls, .csv 格式
    - 返回列名、行数、样本数据
    """
    # 验证文件类型
    if not file.filename:
        raise HTTPException(status_code=400, detail="文件名不能为空")

    allowed_extensions = [".xlsx", ".xls", ".csv"]
    file_ext = "." + file.filename.split(".")[-1].lower()

    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件格式。支持: {', '.join(allowed_extensions)}"
        )

    try:
        contents = await file.read()
        from io import BytesIO
        result = excel_service.read_excel(BytesIO(contents), sheet_name)

        return ExcelReadResponse(
            columns=result["columns"],
            sheet_names=result["sheet_names"],
            row_count=result["row_count"],
            sample_data=result["sample_data"]
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"文件解析失败: {str(e)}")


@router.post("/analyze-columns", response_model=ColumnMappingResponse)
async def analyze_columns(
        file: UploadFile = File(...),
        sheet_name: Optional[str] = None
):
    """
    AI智能分析列名映射

    自动识别并映射到标准字段:
    - date: 日期
    - voucher_no: 凭证号
    - description: 摘要
    - debit/credit/balance: 金额字段
    - account_code/account_name: 科目字段
    """
    try:
        contents = await file.read()
        from io import BytesIO
        result = excel_service.read_excel(BytesIO(contents), sheet_name)

        # 调用AI分析
        mapping = await ai_service.analyze_columns(
            columns=result["columns"],
            sample_data=result["sample_data"]
        )

        return ColumnMappingResponse(mapping=mapping)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"列分析失败: {str(e)}")


@router.post("/clean", response_model=CleanedDataResponse)
async def clean_data(
        file: UploadFile = File(...),
        column_mapping: str = None,  # JSON字符串
        sheet_name: Optional[str] = None
):
    """
    根据映射关系清洗数据

    将原始Excel数据转换为标准化格式
    """
    if not column_mapping:
        raise HTTPException(status_code=400, detail="请提供列映射关系")

    try:
        mapping = json.loads(column_mapping)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="列映射JSON格式错误")

    try:
        contents = await file.read()
        from io import BytesIO
        result = excel_service.read_excel(BytesIO(contents), sheet_name)

        # 清洗数据
        cleaned = excel_service.clean_data(result["data"], mapping)

        return CleanedDataResponse(
            data=cleaned,
            row_count=len(cleaned),
            columns=list(mapping.values())
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"数据清洗失败: {str(e)}")


@router.post("/aging-analysis")
async def aging_analysis(
        file: UploadFile = File(...),
        date_field: str = "date",
        amount_field: str = "balance",
        column_mapping: Optional[str] = None,
        sheet_name: Optional[str] = None
):
    """
    账龄分析

    根据日期字段和金额字段生成账龄分布
    """
    try:
        contents = await file.read()
        from io import BytesIO
        result = excel_service.read_excel(BytesIO(contents), sheet_name)

        data = result["data"]

        # 如果提供了映射，先清洗
        if column_mapping:
            mapping = json.loads(column_mapping)
            data = excel_service.clean_data(data, mapping)

        # 执行账龄分析
        aging = excel_service.analyze_aging(data, date_field, amount_field)

        # 计算汇总
        total_count = sum(b["count"] for b in aging.values())
        total_amount = sum(b["amount"] for b in aging.values())

        return {
            "buckets": aging,
            "total_count": total_count,
            "total_amount": total_amount
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"账龄分析失败: {str(e)}")
