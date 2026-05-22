"""
底稿生成API路由 - 自动生产线
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from fastapi.responses import StreamingResponse
from typing import Optional
import json
from io import BytesIO

from services.excel_service import excel_service

router = APIRouter(prefix="/workpaper", tags=["底稿生成"])


@router.post("/fill-template")
async def fill_template(
        template: UploadFile = File(..., description="底稿模板文件"),
        data: str = Form(..., description="要填充的数据(JSON)"),
        start_row: int = Form(2, description="数据起始行"),
        column_config: Optional[str] = Form(None, description="列配置(JSON)")
):
    """
    填充底稿模板

    将清洗后的数据填入Excel模板，保持原有格式和公式
    """
    # 解析数据
    try:
        data_list = json.loads(data)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="数据JSON格式错误")

    # 解析列配置
    col_config = None
    if column_config:
        try:
            col_config = json.loads(column_config)
        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail="列配置JSON格式错误")

    try:
        # 保存模板到临时文件
        import tempfile
        import os

        with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp:
            contents = await template.read()
            tmp.write(contents)
            tmp_path = tmp.name

        try:
            # 填充模板
            output = excel_service.fill_template(
                template_path=tmp_path,
                data=data_list,
                start_row=start_row,
                column_config=col_config
            )

            # 返回文件
            return StreamingResponse(
                output,
                media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                headers={
                    "Content-Disposition": f"attachment; filename=workpaper_filled.xlsx"
                }
            )

        finally:
            # 清理临时文件
            os.unlink(tmp_path)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"模板填充失败: {str(e)}")


@router.get("/templates")
async def list_templates():
    """
    列出可用的底稿模板
    """
    import os
    from pathlib import Path

    templates_dir = Path("../templates")

    if not templates_dir.exists():
        return {"templates": []}

    templates = []
    for file in templates_dir.glob("*.xlsx"):
        templates.append({
            "name": file.stem,
            "filename": file.name,
            "size": file.stat().st_size
        })

    return {"templates": templates}


@router.post("/upload-template")
async def upload_template(
        file: UploadFile = File(...),
        name: Optional[str] = None
):
    """
    上传自定义底稿模板
    """
    import os
    from pathlib import Path

    templates_dir = Path("../templates")
    templates_dir.mkdir(exist_ok=True)

    filename = name or file.filename
    if not filename.endswith(".xlsx"):
        filename += ".xlsx"

    file_path = templates_dir / filename

    try:
        contents = await file.read()
        with open(file_path, "wb") as f:
            f.write(contents)

        return {
            "message": "模板上传成功",
            "filename": filename
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"模板上传失败: {str(e)}")
