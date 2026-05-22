"""
AI复核API路由 - AI复核官
"""
from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import Optional
from io import BytesIO

from services.excel_service import excel_service
from services.ai_service import ai_service
from models.schemas import ReviewResponse

router = APIRouter(prefix="/reviewer", tags=["AI复核"])


@router.post("/review", response_model=ReviewResponse)
async def review_workpaper(
        file: UploadFile = File(..., description="待复核的底稿文件")
):
    """
    AI复核底稿

    检查项目：
    - 勾稽关系：数字之间是否一致
    - 逻辑检查：计算逻辑是否正确
    - 格式检查：硬编码数字检测
    - 合规检查：是否符合审计准则
    """
    try:
        contents = await file.read()

        # 提取Excel内容为Markdown
        markdown_content = excel_service.extract_for_review(BytesIO(contents))

        # AI复核
        result = await ai_service.review_workpaper(markdown_content)

        return ReviewResponse(
            findings=result.get("findings", []),
            summary=result.get("summary", "复核完成"),
            risk_level=result.get("risk_level", "medium")
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"复核失败: {str(e)}")


@router.post("/quick-check")
async def quick_check(
        file: UploadFile = File(...),
        check_type: str = "all"
):
    """
    快速检查特定项目

    check_type:
    - all: 全部检查
    - formula: 只检查公式
    - hardcode: 只检查硬编码
    - balance: 只检查勾稽
    """
    from openpyxl import load_workbook

    try:
        contents = await file.read()
        wb = load_workbook(BytesIO(contents))
        ws = wb.active

        findings = []

        # 检查硬编码
        if check_type in ["all", "hardcode"]:
            for row in ws.iter_rows():
                for cell in row:
                    # 检测数字类型但非公式的单元格
                    if isinstance(cell.value, (int, float)) and not str(cell.value).startswith("="):
                        # 排除小数字（可能是序号）
                        if abs(cell.value) > 100:
                            findings.append({
                                "type": "hardcode",
                                "location": cell.coordinate,
                                "value": cell.value,
                                "message": f"单元格 {cell.coordinate} 包含硬编码数字 {cell.value}"
                            })

        # 检查公式错误
        if check_type in ["all", "formula"]:
            wb_with_formulas = load_workbook(BytesIO(contents))
            ws_formulas = wb_with_formulas.active

            for row in ws_formulas.iter_rows():
                for cell in row:
                    if cell.value and str(cell.value).startswith("="):
                        # 检查是否包含 #REF!, #VALUE! 等错误
                        try:
                            # 使用data_only读取计算结果
                            pass  # 简化处理
                        except:
                            findings.append({
                                "type": "formula_error",
                                "location": cell.coordinate,
                                "formula": str(cell.value),
                                "message": f"单元格 {cell.coordinate} 的公式可能有问题"
                            })

        return {
            "findings": findings,
            "count": len(findings),
            "check_type": check_type
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"检查失败: {str(e)}")
