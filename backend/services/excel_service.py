"""
Excel 处理服务 - 极速净水机核心
"""
import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from typing import Dict, List, Any, Optional, BinaryIO
from io import BytesIO
import json
from pathlib import Path


class ExcelService:
    """Excel处理服务"""

    # 标准化字段定义
    STANDARD_SCHEMA = {
        "date": "日期",
        "voucher_no": "凭证号",
        "description": "摘要",
        "debit": "借方金额",
        "credit": "贷方金额",
        "balance": "余额",
        "account_code": "科目代码",
        "account_name": "科目名称"
    }

    def read_excel(self, file: BinaryIO, sheet_name: Optional[str] = None) -> Dict[str, Any]:
        """
        读取Excel文件，返回数据和元信息

        Returns:
            {
                "columns": [...],
                "data": [...],
                "sheet_names": [...],
                "row_count": int,
                "sample_data": [...]  # 前10行样本
            }
        """
        # 读取所有sheet名称
        xl_file = pd.ExcelFile(file)
        sheet_names = xl_file.sheet_names

        # 读取指定sheet或第一个sheet
        target_sheet = sheet_name or sheet_names[0]
        df = pd.read_excel(file, sheet_name=target_sheet)

        # 清理列名（去除空格）
        df.columns = df.columns.str.strip() if hasattr(df.columns, 'str') else df.columns

        # 转换数据
        data = df.to_dict(orient='records')

        # 处理NaN值
        for row in data:
            for key, value in row.items():
                if pd.isna(value):
                    row[key] = None

        return {
            "columns": list(df.columns),
            "data": data,
            "sheet_names": sheet_names,
            "row_count": len(df),
            "sample_data": data[:10]
        }

    def clean_data(self, data: List[Dict], column_mapping: Dict[str, str]) -> List[Dict]:
        """
        根据列映射清洗数据，转换为标准格式

        Args:
            data: 原始数据
            column_mapping: {原列名: 标准字段名}

        Returns:
            标准化后的数据列表
        """
        cleaned = []

        for row in data:
            cleaned_row = {}
            for original_col, standard_col in column_mapping.items():
                if original_col in row and standard_col != "unknown":
                    value = row[original_col]

                    # 数值类型处理
                    if standard_col in ["debit", "credit", "balance"]:
                        try:
                            value = float(value) if value is not None else 0.0
                        except (ValueError, TypeError):
                            value = 0.0

                    # 日期类型处理
                    elif standard_col == "date":
                        if pd.notna(value):
                            try:
                                value = pd.to_datetime(value).strftime("%Y-%m-%d")
                            except:
                                value = str(value)

                    cleaned_row[standard_col] = value

            cleaned.append(cleaned_row)

        return cleaned

    def fill_template(
            self,
            template_path: str,
            data: List[Dict],
            start_row: int = 2,
            column_config: Optional[Dict[str, str]] = None
    ) -> BytesIO:
        """
        将数据填充到Excel模板中，保持原有格式

        Args:
            template_path: 模板文件路径
            data: 要填充的数据
            start_row: 数据起始行（默认第2行，第1行为表头）
            column_config: {标准字段: Excel列号}，如 {"date": "A", "voucher_no": "B"}

        Returns:
            BytesIO对象，包含填充后的Excel
        """
        wb = load_workbook(template_path)
        ws = wb.active

        # 默认列配置
        if column_config is None:
            column_config = {
                "date": "A",
                "voucher_no": "B",
                "description": "C",
                "account_code": "D",
                "account_name": "E",
                "debit": "F",
                "credit": "G",
                "balance": "H"
            }

        # 获取模板行的样式（用于复制到数据行）
        template_row_styles = {}
        for field, col in column_config.items():
            cell = ws[f"{col}{start_row}"]
            template_row_styles[col] = {
                "font": cell.font.copy() if cell.font else None,
                "alignment": cell.alignment.copy() if cell.alignment else None,
                "border": cell.border.copy() if cell.border else None,
                "fill": cell.fill.copy() if cell.fill else None,
                "number_format": cell.number_format
            }

        # 填充数据
        for idx, row_data in enumerate(data):
            current_row = start_row + idx

            for field, col in column_config.items():
                cell_ref = f"{col}{current_row}"
                cell = ws[cell_ref]

                # 设置值
                value = row_data.get(field, "")
                cell.value = value

                # 复制样式
                if col in template_row_styles:
                    styles = template_row_styles[col]
                    if styles["font"]:
                        cell.font = styles["font"]
                    if styles["alignment"]:
                        cell.alignment = styles["alignment"]
                    if styles["border"]:
                        cell.border = styles["border"]
                    if styles["number_format"]:
                        cell.number_format = styles["number_format"]

        # 保存到BytesIO
        output = BytesIO()
        wb.save(output)
        output.seek(0)

        return output

    def extract_for_review(self, file: BinaryIO) -> str:
        """
        提取Excel内容转为Markdown格式，供AI复核

        Returns:
            Markdown格式的表格内容
        """
        wb = load_workbook(file, data_only=True)
        markdown_parts = []

        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            markdown_parts.append(f"## Sheet: {sheet_name}\n")

            # 获取数据范围
            data = []
            for row in ws.iter_rows(values_only=True):
                if any(cell is not None for cell in row):
                    data.append(row)

            if not data:
                markdown_parts.append("*空表*\n")
                continue

            # 转换为Markdown表格
            headers = data[0]
            markdown_parts.append("| " + " | ".join(str(h) if h else "" for h in headers) + " |")
            markdown_parts.append("| " + " | ".join(["---"] * len(headers)) + " |")

            for row in data[1:]:
                markdown_parts.append("| " + " | ".join(str(c) if c else "" for c in row) + " |")

            markdown_parts.append("")

        return "\n".join(markdown_parts)

    def analyze_aging(self, data: List[Dict], date_field: str = "date", amount_field: str = "balance") -> Dict:
        """
        账龄分析

        Returns:
            {
                "0-30天": {"count": x, "amount": y},
                "31-60天": {...},
                ...
            }
        """
        from datetime import datetime, timedelta

        today = datetime.now()
        aging_buckets = {
            "0-30天": {"count": 0, "amount": 0},
            "31-60天": {"count": 0, "amount": 0},
            "61-90天": {"count": 0, "amount": 0},
            "91-180天": {"count": 0, "amount": 0},
            "181-365天": {"count": 0, "amount": 0},
            "1年以上": {"count": 0, "amount": 0}
        }

        for row in data:
            try:
                date = pd.to_datetime(row.get(date_field))
                amount = float(row.get(amount_field, 0) or 0)
                days = (today - date).days

                if days <= 30:
                    bucket = "0-30天"
                elif days <= 60:
                    bucket = "31-60天"
                elif days <= 90:
                    bucket = "61-90天"
                elif days <= 180:
                    bucket = "91-180天"
                elif days <= 365:
                    bucket = "181-365天"
                else:
                    bucket = "1年以上"

                aging_buckets[bucket]["count"] += 1
                aging_buckets[bucket]["amount"] += amount

            except:
                continue

        return aging_buckets


# 全局实例
excel_service = ExcelService()
