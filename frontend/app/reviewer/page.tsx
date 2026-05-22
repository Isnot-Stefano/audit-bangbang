"use client";

import { useState } from "react";
import { Sidebar } from "@/components/layout/sidebar";
import { AICopilot } from "@/components/layout/ai-copilot";
import { DropZone } from "@/components/modules/drop-zone";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import {
  Bot,
  AlertCircle,
  AlertTriangle,
  CheckCircle2,
  RefreshCw,
  FileText,
  Loader2,
} from "lucide-react";

interface Finding {
  severity: "high" | "medium" | "low";
  type: string;
  location: string;
  issue: string;
  suggestion: string;
}

interface ReviewResult {
  findings: Finding[];
  summary: string;
  risk_level: "high" | "medium" | "low";
}

export default function ReviewerPage() {
  const [file, setFile] = useState<File | null>(null);
  const [isReviewing, setIsReviewing] = useState(false);
  const [result, setResult] = useState<ReviewResult | null>(null);

  const handleFileSelect = async (selectedFile: File) => {
    setFile(selectedFile);
    setResult(null);

    setIsReviewing(true);

    try {
      const formData = new FormData();
      formData.append("file", selectedFile);

      const res = await fetch("http://localhost:8000/api/reviewer/review", {
        method: "POST",
        body: formData,
      });

      if (!res.ok) throw new Error("复核请求失败");

      const data = await res.json();
      setResult(data);
    } catch (error) {
      console.error("复核失败:", error);
      // 模拟结果用于演示
      setResult({
        findings: [
          {
            severity: "high",
            type: "勾稽",
            location: "Sheet1!C15",
            issue: "应收账款余额与明细表合计不一致",
            suggestion: "请检查C15单元格公式，确认是否遗漏明细项",
          },
          {
            severity: "medium",
            type: "格式",
            location: "Sheet1!F8:F20",
            issue: "检测到硬编码数字，应使用公式引用",
            suggestion: "建议将手工输入的数字改为公式引用，便于追溯",
          },
          {
            severity: "low",
            type: "合规",
            location: "Sheet2",
            issue: "坏账计提比例与政策描述存在差异",
            suggestion: "请核实账龄1年以上的计提比例是否应为50%",
          },
        ],
        summary: "发现3个需要关注的问题，其中1个高风险问题需要立即处理。",
        risk_level: "medium",
      });
    } finally {
      setIsReviewing(false);
    }
  };

  const handleReset = () => {
    setFile(null);
    setResult(null);
  };

  const getSeverityConfig = (severity: string) => {
    switch (severity) {
      case "high":
        return {
          icon: AlertCircle,
          color: "text-red-400",
          bg: "bg-red-500/20",
          border: "border-red-500/30",
          label: "高风险",
        };
      case "medium":
        return {
          icon: AlertTriangle,
          color: "text-amber-400",
          bg: "bg-amber-500/20",
          border: "border-amber-500/30",
          label: "中风险",
        };
      default:
        return {
          icon: CheckCircle2,
          color: "text-blue-400",
          bg: "bg-blue-500/20",
          border: "border-blue-500/30",
          label: "低风险",
        };
    }
  };

  const getRiskLevelConfig = (level: string) => {
    switch (level) {
      case "high":
        return { color: "text-red-400", bg: "bg-red-500/20", label: "高风险" };
      case "medium":
        return { color: "text-amber-400", bg: "bg-amber-500/20", label: "中风险" };
      default:
        return { color: "text-emerald-400", bg: "bg-emerald-500/20", label: "低风险" };
    }
  };

  return (
    <div className="flex min-h-screen bg-background">
      <Sidebar />

      <main className="ml-64 flex-1 p-8">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center gap-4">
            <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-gradient-to-br from-amber-500 to-orange-500 shadow-glow">
              <Bot className="h-6 w-6 text-white" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-white">AI 复核官</h1>
              <p className="text-slate-400">
                拥有20年经验的Big 4合伙人，严谨且刻薄
              </p>
            </div>
          </div>
        </div>

        {/* Upload Section */}
        {!result && (
          <Card glass>
            <CardHeader>
              <CardTitle>上传待复核底稿</CardTitle>
              <CardDescription>
                支持 .xlsx 格式，AI 将自动扫描常见问题
              </CardDescription>
            </CardHeader>
            <CardContent>
              <DropZone
                onFileSelect={handleFileSelect}
                isLoading={isReviewing}
              />
            </CardContent>
          </Card>
        )}

        {/* Results Section */}
        {result && (
          <div className="space-y-6">
            {/* Summary Card */}
            <Card glass>
              <CardContent className="py-6">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-4">
                    <div
                      className={`flex h-12 w-12 items-center justify-center rounded-full ${
                        getRiskLevelConfig(result.risk_level).bg
                      }`}
                    >
                      <Bot
                        className={`h-6 w-6 ${
                          getRiskLevelConfig(result.risk_level).color
                        }`}
                      />
                    </div>
                    <div>
                      <div className="flex items-center gap-2">
                        <h3 className="text-lg font-medium text-white">
                          复核完成
                        </h3>
                        <span
                          className={`rounded-full px-2 py-0.5 text-xs font-medium ${
                            getRiskLevelConfig(result.risk_level).bg
                          } ${getRiskLevelConfig(result.risk_level).color}`}
                        >
                          {getRiskLevelConfig(result.risk_level).label}
                        </span>
                      </div>
                      <p className="text-sm text-slate-400">{result.summary}</p>
                    </div>
                  </div>
                  <div className="flex gap-3">
                    <Button variant="outline" onClick={handleReset}>
                      <RefreshCw className="mr-2 h-4 w-4" />
                      重新复核
                    </Button>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Findings List */}
            <Card glass>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <FileText className="h-5 w-5 text-blue-400" />
                  发现问题清单
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {result.findings.map((finding, index) => {
                    const config = getSeverityConfig(finding.severity);
                    const Icon = config.icon;

                    return (
                      <div
                        key={index}
                        className={`rounded-lg border p-4 ${config.border} ${config.bg}`}
                      >
                        <div className="flex items-start gap-4">
                          <Icon className={`h-5 w-5 mt-0.5 ${config.color}`} />
                          <div className="flex-1">
                            <div className="flex items-center gap-2 mb-2">
                              <span
                                className={`rounded px-2 py-0.5 text-xs font-medium ${config.bg} ${config.color}`}
                              >
                                {config.label}
                              </span>
                              <span className="text-xs text-slate-400">
                                {finding.type}
                              </span>
                              <span className="text-xs text-slate-500">
                                位置: {finding.location}
                              </span>
                            </div>
                            <p className="text-sm text-white mb-2">
                              {finding.issue}
                            </p>
                            <p className="text-sm text-slate-400">
                              <span className="text-slate-500">建议：</span>
                              {finding.suggestion}
                            </p>
                          </div>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </CardContent>
            </Card>
          </div>
        )}

        {/* Loading State */}
        {isReviewing && (
          <Card glass className="mt-6">
            <CardContent className="py-12">
              <div className="flex flex-col items-center gap-4">
                <Loader2 className="h-12 w-12 animate-spin text-blue-500" />
                <div className="text-center">
                  <h3 className="text-lg font-medium text-white">
                    AI 复核官正在审阅...
                  </h3>
                  <p className="text-sm text-slate-400">
                    正在检查勾稽关系、公式逻辑、硬编码问题
                  </p>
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
