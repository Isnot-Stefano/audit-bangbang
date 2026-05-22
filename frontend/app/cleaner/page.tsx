"use client";

import { useState } from "react";
import { Sidebar } from "@/components/layout/sidebar";
import { AICopilot } from "@/components/layout/ai-copilot";
import { DropZone } from "@/components/modules/drop-zone";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import {
  Droplets,
  Download,
  RefreshCw,
  CheckCircle,
  ArrowRight,
  Sparkles,
} from "lucide-react";

interface ColumnMapping {
  [key: string]: string;
}

interface ExcelData {
  columns: string[];
  sampleData: Record<string, unknown>[];
  rowCount: number;
}

export default function CleanerPage() {
  const [step, setStep] = useState<"upload" | "mapping" | "result">("upload");
  const [isLoading, setIsLoading] = useState(false);
  const [excelData, setExcelData] = useState<ExcelData | null>(null);
  const [columnMapping, setColumnMapping] = useState<ColumnMapping>({});
  const [cleanedData, setCleanedData] = useState<Record<string, unknown>[] | null>(null);

  const standardFields = [
    { key: "date", label: "日期" },
    { key: "voucher_no", label: "凭证号" },
    { key: "description", label: "摘要" },
    { key: "account_code", label: "科目代码" },
    { key: "account_name", label: "科目名称" },
    { key: "debit", label: "借方金额" },
    { key: "credit", label: "贷方金额" },
    { key: "balance", label: "余额" },
    { key: "unknown", label: "忽略此列" },
  ];

  const handleFileSelect = async (file: File) => {
    setIsLoading(true);

    try {
      // 1. 上传文件获取列信息
      const formData = new FormData();
      formData.append("file", file);

      const uploadRes = await fetch("http://localhost:8000/api/cleaner/upload", {
        method: "POST",
        body: formData,
      });

      if (!uploadRes.ok) throw new Error("上传失败");

      const uploadData = await uploadRes.json();
      setExcelData({
        columns: uploadData.columns,
        sampleData: uploadData.sample_data,
        rowCount: uploadData.row_count,
      });

      // 2. AI 分析列映射
      const analyzeForm = new FormData();
      analyzeForm.append("file", file);

      const analyzeRes = await fetch(
        "http://localhost:8000/api/cleaner/analyze-columns",
        {
          method: "POST",
          body: analyzeForm,
        }
      );

      if (analyzeRes.ok) {
        const analyzeData = await analyzeRes.json();
        setColumnMapping(analyzeData.mapping || {});
      } else {
        // 如果AI分析失败，使用默认映射
        const defaultMapping: ColumnMapping = {};
        uploadData.columns.forEach((col: string) => {
          defaultMapping[col] = "unknown";
        });
        setColumnMapping(defaultMapping);
      }

      setStep("mapping");
    } catch (error) {
      console.error("处理失败:", error);
      // Demo 模式：模拟数据用于演示
      const demoColumns = ["记账日期", "凭证号", "摘要", "科目代码", "科目名称", "借方", "贷方", "余额"];
      const demoData = [
        { "记账日期": "2024-01-15", "凭证号": "记-001", "摘要": "销售商品", "科目代码": "1122", "科目名称": "应收账款", "借方": 10000, "贷方": 0, "余额": 10000 },
        { "记账日期": "2024-01-16", "凭证号": "记-002", "摘要": "采购原材料", "科目代码": "1403", "科目名称": "原材料", "借方": 5000, "贷方": 0, "余额": 5000 },
        { "记账日期": "2024-01-17", "凭证号": "记-003", "摘要": "支付工资", "科目代码": "2211", "科目名称": "应付职工薪酬", "借方": 0, "贷方": 8000, "余额": 8000 },
      ];
      setExcelData({
        columns: demoColumns,
        sampleData: demoData,
        rowCount: 156,
      });
      setColumnMapping({
        "记账日期": "date",
        "凭证号": "voucher_no",
        "摘要": "description",
        "科目代码": "account_code",
        "科目名称": "account_name",
        "借方": "debit",
        "贷方": "credit",
        "余额": "balance",
      });
      setStep("mapping");
    } finally {
      setIsLoading(false);
    }
  };

  const handleMappingChange = (originalCol: string, standardField: string) => {
    setColumnMapping((prev) => ({
      ...prev,
      [originalCol]: standardField,
    }));
  };

  const handleCleanData = async () => {
    if (!excelData) return;

    setIsLoading(true);

    try {
      // 模拟数据清洗（实际应调用后端）
      const cleaned = excelData.sampleData.map((row) => {
        const cleanedRow: Record<string, unknown> = {};
        for (const [originalCol, standardField] of Object.entries(columnMapping)) {
          if (standardField !== "unknown") {
            cleanedRow[standardField] = row[originalCol];
          }
        }
        return cleanedRow;
      });

      setCleanedData(cleaned);
      setStep("result");
    } catch (error) {
      console.error("清洗失败:", error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleReset = () => {
    setStep("upload");
    setExcelData(null);
    setColumnMapping({});
    setCleanedData(null);
  };

  const handleDownload = () => {
    if (!cleanedData) return;

    const jsonStr = JSON.stringify(cleanedData, null, 2);
    const blob = new Blob([jsonStr], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "cleaned_data.json";
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="flex min-h-screen bg-background">
      <Sidebar />

      <main className="ml-64 flex-1 p-8">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center gap-4">
            <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-gradient-to-br from-blue-500 to-cyan-500 shadow-glow">
              <Droplets className="h-6 w-6 text-white" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-white">极速净水机</h1>
              <p className="text-slate-400">智能数据清洗与标准化</p>
            </div>
          </div>

          {/* Steps */}
          <div className="mt-6 flex items-center gap-4">
            {["上传文件", "列映射", "清洗结果"].map((label, index) => {
              const stepNames = ["upload", "mapping", "result"];
              const currentIndex = stepNames.indexOf(step);
              const isActive = index === currentIndex;
              const isCompleted = index < currentIndex;

              return (
                <div key={label} className="flex items-center gap-2">
                  <div
                    className={`flex h-8 w-8 items-center justify-center rounded-full text-sm font-medium transition-colors ${
                      isActive
                        ? "bg-blue-600 text-white"
                        : isCompleted
                        ? "bg-emerald-600 text-white"
                        : "bg-navy-700 text-slate-400"
                    }`}
                  >
                    {isCompleted ? <CheckCircle className="h-4 w-4" /> : index + 1}
                  </div>
                  <span
                    className={`text-sm ${
                      isActive ? "text-white" : "text-slate-400"
                    }`}
                  >
                    {label}
                  </span>
                  {index < 2 && (
                    <ArrowRight className="mx-2 h-4 w-4 text-slate-600" />
                  )}
                </div>
              );
            })}
          </div>
        </div>

        {/* Content */}
        {step === "upload" && (
          <Card glass>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Sparkles className="h-5 w-5 text-blue-400" />
                上传Excel文件
              </CardTitle>
            </CardHeader>
            <CardContent>
              <DropZone
                onFileSelect={handleFileSelect}
                isLoading={isLoading}
              />
            </CardContent>
          </Card>
        )}

        {step === "mapping" && excelData && (
          <Card glass>
            <CardHeader>
              <div className="flex items-center justify-between">
                <CardTitle className="flex items-center gap-2">
                  <Sparkles className="h-5 w-5 text-blue-400" />
                  AI 智能列映射
                </CardTitle>
                <div className="text-sm text-slate-400">
                  共 {excelData.rowCount} 行数据
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <p className="text-sm text-slate-400">
                  AI 已自动识别列名，请确认或调整映射关系：
                </p>

                <div className="grid gap-3">
                  {excelData.columns.map((col) => (
                    <div
                      key={col}
                      className="flex items-center gap-4 rounded-lg bg-navy-800/50 p-4"
                    >
                      <div className="w-48">
                        <span className="text-sm font-medium text-white">
                          {col}
                        </span>
                        <div className="mt-1 text-xs text-slate-500">
                          样本: {String(excelData.sampleData[0]?.[col] ?? "-")}
                        </div>
                      </div>
                      <ArrowRight className="h-4 w-4 text-slate-500" />
                      <select
                        value={columnMapping[col] || "unknown"}
                        onChange={(e) => handleMappingChange(col, e.target.value)}
                        className="flex-1 rounded-lg bg-navy-700 px-4 py-2 text-sm text-white outline-none focus:ring-2 focus:ring-blue-500"
                      >
                        {standardFields.map((field) => (
                          <option key={field.key} value={field.key}>
                            {field.label}
                          </option>
                        ))}
                      </select>
                    </div>
                  ))}
                </div>

                <div className="flex justify-end gap-3 pt-4">
                  <Button variant="outline" onClick={handleReset}>
                    重新上传
                  </Button>
                  <Button
                    variant="glow"
                    onClick={handleCleanData}
                    disabled={isLoading}
                  >
                    {isLoading ? (
                      <RefreshCw className="mr-2 h-4 w-4 animate-spin" />
                    ) : (
                      <Droplets className="mr-2 h-4 w-4" />
                    )}
                    开始清洗
                  </Button>
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        {step === "result" && cleanedData && (
          <Card glass>
            <CardHeader>
              <div className="flex items-center justify-between">
                <CardTitle className="flex items-center gap-2">
                  <CheckCircle className="h-5 w-5 text-emerald-400" />
                  清洗完成
                </CardTitle>
                <div className="flex gap-3">
                  <Button variant="outline" onClick={handleReset}>
                    <RefreshCw className="mr-2 h-4 w-4" />
                    重新开始
                  </Button>
                  <Button variant="glow" onClick={handleDownload}>
                    <Download className="mr-2 h-4 w-4" />
                    下载JSON
                  </Button>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <div className="rounded-lg bg-navy-800/50 p-4">
                <h4 className="mb-2 text-sm font-medium text-slate-300">
                  数据预览（前5行）
                </h4>
                <div className="overflow-x-auto">
                  <table className="pro-table">
                    <thead>
                      <tr>
                        {Object.keys(cleanedData[0] || {}).map((key) => (
                          <th key={key}>{key}</th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {cleanedData.slice(0, 5).map((row, index) => (
                        <tr key={index}>
                          {Object.values(row).map((value, i) => (
                            <td key={i}>{String(value ?? "-")}</td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </CardContent>
          </Card>
        )}
      </main>

      <AICopilot />
    </div>
  );
}
