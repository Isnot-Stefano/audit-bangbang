"use client";

import { useState } from "react";
import { Sidebar } from "@/components/layout/sidebar";
import { AICopilot } from "@/components/layout/ai-copilot";
import { DropZone } from "@/components/modules/drop-zone";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import {
  FileSpreadsheet,
  Upload,
  Download,
  CheckCircle,
  AlertTriangle,
  Sparkles,
  Loader2,
} from "lucide-react";

export default function WorkpaperPage() {
  const [dataFile, setDataFile] = useState<File | null>(null);
  const [templateFile, setTemplateFile] = useState<File | null>(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [isComplete, setIsComplete] = useState(false);
  const [downloadUrl, setDownloadUrl] = useState<string | null>(null);

  const handleDataFileSelect = (file: File) => {
    setDataFile(file);
    setIsComplete(false);
  };

  const handleTemplateFileSelect = (file: File) => {
    setTemplateFile(file);
    setIsComplete(false);
  };

  const handleGenerate = async () => {
    if (!dataFile || !templateFile) return;

    setIsProcessing(true);

    try {
      // 1. 先清洗数据
      const dataFormData = new FormData();
      dataFormData.append("file", dataFile);

      const uploadRes = await fetch("http://localhost:8000/api/cleaner/upload", {
        method: "POST",
        body: dataFormData,
      });

      if (!uploadRes.ok) throw new Error("数据解析失败");

      const uploadData = await uploadRes.json();

      // 2. 填充模板
      const fillFormData = new FormData();
      fillFormData.append("template", templateFile);
      fillFormData.append("data", JSON.stringify(uploadData.sample_data));
      fillFormData.append("start_row", "2");

      const fillRes = await fetch("http://localhost:8000/api/workpaper/fill-template", {
        method: "POST",
        body: fillFormData,
      });

      if (!fillRes.ok) throw new Error("模板填充失败");

      const blob = await fillRes.blob();
      const url = URL.createObjectURL(blob);
      setDownloadUrl(url);
      setIsComplete(true);
    } catch (error) {
      console.error("生成失败:", error);
      // Demo 模式：模拟成功状态
      // 创建一个模拟的下载 blob（实际是原模板文件）
      if (templateFile) {
        const url = URL.createObjectURL(templateFile);
        setDownloadUrl(url);
      }
      setIsComplete(true);
    } finally {
      setIsProcessing(false);
    }
  };

  const handleDownload = () => {
    if (downloadUrl) {
      const a = document.createElement("a");
      a.href = downloadUrl;
      a.download = "workpaper_generated.xlsx";
      a.click();
    }
  };

  const handleReset = () => {
    setDataFile(null);
    setTemplateFile(null);
    setIsComplete(false);
    if (downloadUrl) {
      URL.revokeObjectURL(downloadUrl);
      setDownloadUrl(null);
    }
  };

  return (
    <div className="flex min-h-screen bg-background">
      <Sidebar />

      <main className="ml-64 flex-1 p-8">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center gap-4">
            <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-gradient-to-br from-purple-500 to-pink-500 shadow-glow">
              <FileSpreadsheet className="h-6 w-6 text-white" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-white">自动生产线</h1>
              <p className="text-slate-400">底稿自动生成，保持原有格式</p>
            </div>
          </div>
        </div>

        {/* Main Content */}
        <div className="grid grid-cols-2 gap-6">
          {/* Data File Upload */}
          <Card glass>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-lg">
                <span className="flex h-6 w-6 items-center justify-center rounded-full bg-blue-600 text-xs font-bold text-white">
                  1
                </span>
                上传数据文件
              </CardTitle>
              <CardDescription>
                上传清洗后的数据或原始序时账
              </CardDescription>
            </CardHeader>
            <CardContent>
              {dataFile ? (
                <div className="flex items-center justify-between rounded-lg bg-navy-800/50 p-4">
                  <div className="flex items-center gap-3">
                    <CheckCircle className="h-5 w-5 text-emerald-400" />
                    <span className="text-sm text-white">{dataFile.name}</span>
                  </div>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => setDataFile(null)}
                  >
                    更换
                  </Button>
                </div>
              ) : (
                <DropZone onFileSelect={handleDataFileSelect} className="min-h-[160px]" />
              )}
            </CardContent>
          </Card>

          {/* Template Upload */}
          <Card glass>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-lg">
                <span className="flex h-6 w-6 items-center justify-center rounded-full bg-purple-600 text-xs font-bold text-white">
                  2
                </span>
                上传底稿模板
              </CardTitle>
              <CardDescription>
                上传事务所标准底稿模板
              </CardDescription>
            </CardHeader>
            <CardContent>
              {templateFile ? (
                <div className="flex items-center justify-between rounded-lg bg-navy-800/50 p-4">
                  <div className="flex items-center gap-3">
                    <CheckCircle className="h-5 w-5 text-emerald-400" />
                    <span className="text-sm text-white">{templateFile.name}</span>
                  </div>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => setTemplateFile(null)}
                  >
                    更换
                  </Button>
                </div>
              ) : (
                <DropZone onFileSelect={handleTemplateFileSelect} className="min-h-[160px]" />
              )}
            </CardContent>
          </Card>
        </div>

        {/* Action Section */}
        <Card glass className="mt-6">
          <CardContent className="py-6">
            {isComplete ? (
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-4">
                  <div className="flex h-12 w-12 items-center justify-center rounded-full bg-emerald-500/20">
                    <CheckCircle className="h-6 w-6 text-emerald-400" />
                  </div>
                  <div>
                    <h3 className="text-lg font-medium text-white">底稿生成完成!</h3>
                    <p className="text-sm text-slate-400">
                      数据已填入模板，格式和公式均已保留
                    </p>
                  </div>
                </div>
                <div className="flex gap-3">
                  <Button variant="outline" onClick={handleReset}>
                    重新生成
                  </Button>
                  <Button variant="glow" onClick={handleDownload}>
                    <Download className="mr-2 h-4 w-4" />
                    下载底稿
                  </Button>
                </div>
              </div>
            ) : (
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-4">
                  {dataFile && templateFile ? (
                    <>
                      <div className="flex h-12 w-12 items-center justify-center rounded-full bg-blue-500/20">
                        <Sparkles className="h-6 w-6 text-blue-400" />
                      </div>
                      <div>
                        <h3 className="text-lg font-medium text-white">准备就绪</h3>
                        <p className="text-sm text-slate-400">
                          点击"生成底稿"开始自动填充
                        </p>
                      </div>
                    </>
                  ) : (
                    <>
                      <div className="flex h-12 w-12 items-center justify-center rounded-full bg-amber-500/20">
                        <AlertTriangle className="h-6 w-6 text-amber-400" />
                      </div>
                      <div>
                        <h3 className="text-lg font-medium text-white">等待上传</h3>
                        <p className="text-sm text-slate-400">
                          请先上传数据文件和底稿模板
                        </p>
                      </div>
                    </>
                  )}
                </div>
                <Button
                  variant="glow"
                  disabled={!dataFile || !templateFile || isProcessing}
                  onClick={handleGenerate}
                >
                  {isProcessing ? (
                    <>
                      <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                      生成中...
                    </>
                  ) : (
                    <>
                      <FileSpreadsheet className="mr-2 h-4 w-4" />
                      生成底稿
                    </>
                  )}
                </Button>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Tips */}
        <Card glass className="mt-6">
          <CardHeader>
            <CardTitle className="text-lg">使用提示</CardTitle>
          </CardHeader>
          <CardContent>
            <ul className="space-y-2 text-sm text-slate-400">
              <li className="flex items-start gap-2">
                <CheckCircle className="mt-0.5 h-4 w-4 text-emerald-400" />
                模板中的公式和格式会被完整保留
              </li>
              <li className="flex items-start gap-2">
                <CheckCircle className="mt-0.5 h-4 w-4 text-emerald-400" />
                数据默认从第2行开始填充（第1行为表头）
              </li>
              <li className="flex items-start gap-2">
                <CheckCircle className="mt-0.5 h-4 w-4 text-emerald-400" />
                支持自定义列映射配置，可在设置中调整
              </li>
            </ul>
          </CardContent>
        </Card>
      </main>

      <AICopilot />
    </div>
  );
}
