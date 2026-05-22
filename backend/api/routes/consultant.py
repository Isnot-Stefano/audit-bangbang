"""
咨询API路由 - 审计百宝箱
"""
from fastapi import APIRouter, HTTPException
from typing import Optional

from services.ai_service import ai_service
from models.schemas import ConsultRequest, ConsultResponse

router = APIRouter(prefix="/consultant", tags=["审计咨询"])


@router.post("/ask", response_model=ConsultResponse)
async def ask_question(request: ConsultRequest):
    """
    审计准则咨询

    基于中国注册会计师审计准则和企业会计准则回答问题
    """
    try:
        answer = await ai_service.consult(
            question=request.question,
            context=request.context
        )

        return ConsultResponse(answer=answer)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"咨询失败: {str(e)}")


@router.get("/topics")
async def get_common_topics():
    """
    获取常见咨询主题
    """
    return {
        "topics": [
            {
                "category": "审计准则",
                "items": [
                    "审计抽样的要求是什么？",
                    "如何确定重要性水平？",
                    "关联方交易的审计程序有哪些？",
                    "函证的替代程序有哪些？",
                    "持续经营审计需要关注什么？"
                ]
            },
            {
                "category": "会计准则",
                "items": [
                    "收入确认的五步法是什么？",
                    "资产减值的判断标准是什么？",
                    "金融工具如何分类？",
                    "租赁准则的核心变化是什么？",
                    "存货跌价准备如何计提？"
                ]
            },
            {
                "category": "实务问题",
                "items": [
                    "如何撰写审计说明？",
                    "常见的审计调整分录有哪些？",
                    "银行函证的注意事项？",
                    "往来款确认函的替代程序？",
                    "年报审计的时间节点？"
                ]
            }
        ]
    }


@router.post("/generate-memo")
async def generate_audit_memo(
        topic: str,
        context: Optional[str] = None,
        memo_type: str = "说明"
):
    """
    生成审计说明文案

    memo_type:
    - 说明: 一般性审计说明
    - 备忘录: 审计备忘录
    - 复核意见: 复核意见说明
    """
    prompt = f"""请帮我撰写一份关于"{topic}"的审计{memo_type}。

要求：
1. 语言专业、严谨
2. 结构清晰，分点论述
3. 引用相关准则（如适用）
4. 字数控制在300-500字

{"背景信息：" + context if context else ""}
"""

    try:
        answer = await ai_service.consult(question=prompt)
        return {"memo": answer, "type": memo_type}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成失败: {str(e)}")
