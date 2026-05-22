"use client";

import { useState } from "react";
import { Sidebar } from "@/components/layout/sidebar";
import { AICopilot } from "@/components/layout/ai-copilot";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import {
  Settings,
  Key,
  Server,
  CheckCircle,
  Save,
} from "lucide-react";

type AIProvider = "openai" | "deepseek" | "custom";

export default function SettingsPage() {
  const [provider, setProvider] = useState<AIProvider>("openai");
  const [apiKey, setApiKey] = useState("");
  const [apiBase, setApiBase] = useState("");
  const [model, setModel] = useState("");
  const [saved, setSaved] = useState(false);

  const providerConfigs = {
    openai: {
      name: "OpenAI",
      defaultBase: "https://api.openai.com/v1",
      defaultModel: "gpt-4-turbo-preview",
      description: "GPT-4 系列，功能强大",
    },
    deepseek: {
      name: "DeepSeek",
      defaultBase: "https://api.deepseek.com/v1",
      defaultModel: "deepseek-chat",
      description: "国内友好，性价比高",
    },
    custom: {
      name: "自定义/私有化",
      defaultBase: "",
      defaultModel: "",
      description: "支持任意 OpenAI 兼容接口",
    },
  };

  const handleProviderChange = (newProvider: AIProvider) => {
    setProvider(newProvider);
    const config = providerConfigs[newProvider];
    setApiBase(config.defaultBase);
    setModel(config.defaultModel);
  };

  const handleSave = async () => {
    // 这里应该调用后端保存配置
    // 目前仅做UI演示
    setSaved(true);
    setTimeout(() => setSaved(false), 3000);
  };

  return (
    <div className="flex min-h-screen bg-background">
      <Sidebar />

      <main className="ml-64 flex-1 p-8">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center gap-4">
            <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-gradient-to-br from-slate-500 to-slate-600 shadow-lg">
              <Settings className="h-6 w-6 text-white" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-white">设置</h1>
              <p className="text-slate-400">配置 AI 模型和系统参数</p>
            </div>
          </div>
        </div>

        <div className="max-w-2xl space-y-6">
          {/* AI Provider Selection */}
          <Card glass>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Server className="h-5 w-5 text-blue-400" />
                AI 模型提供商
              </CardTitle>
              <CardDescription>
                选择你要使用的 AI 服务提供商
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-3 gap-4">
                {(Object.keys(providerConfigs) as AIProvider[]).map((key) => {
                  const config = providerConfigs[key];
                  const isSelected = provider === key;

                  return (
                    <button
                      key={key}
                      onClick={() => handleProviderChange(key)}
                      className={`relative rounded-lg border-2 p-4 text-left transition-all ${
                        isSelected
                          ? "border-blue-500 bg-blue-500/10"
                          : "border-navy-700 bg-navy-800/30 hover:border-navy-600"
                      }`}
                    >
                      {isSelected && (
                        <CheckCircle className="absolute right-2 top-2 h-4 w-4 text-blue-400" />
                      )}
                      <h4 className="font-medium text-white">{config.name}</h4>
                      <p className="mt-1 text-xs text-slate-400">
                        {config.description}
                      </p>
                    </button>
                  );
                })}
              </div>
            </CardContent>
          </Card>

          {/* API Configuration */}
          <Card glass>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Key className="h-5 w-5 text-blue-400" />
                API 配置
              </CardTitle>
              <CardDescription>
                配置选中提供商的 API 密钥和端点
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-slate-300 mb-2">
                  API Key
                </label>
                <input
                  type="password"
                  value={apiKey}
                  onChange={(e) => setApiKey(e.target.value)}
                  placeholder="sk-..."
                  className="w-full rounded-lg bg-navy-800/50 px-4 py-3 text-sm text-white placeholder-slate-500 outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-slate-300 mb-2">
                  API Base URL
                </label>
                <input
                  type="text"
                  value={apiBase}
                  onChange={(e) => setApiBase(e.target.value)}
                  placeholder="https://api.openai.com/v1"
                  className="w-full rounded-lg bg-navy-800/50 px-4 py-3 text-sm text-white placeholder-slate-500 outline-none focus:ring-2 focus:ring-blue-500"
                />
                <p className="mt-1 text-xs text-slate-500">
                  私有化部署时填写你的模型服务地址
                </p>
              </div>

              <div>
                <label className="block text-sm font-medium text-slate-300 mb-2">
                  模型名称
                </label>
                <input
                  type="text"
                  value={model}
                  onChange={(e) => setModel(e.target.value)}
                  placeholder="gpt-4-turbo-preview"
                  className="w-full rounded-lg bg-navy-800/50 px-4 py-3 text-sm text-white placeholder-slate-500 outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              <Button
                variant="glow"
                className="w-full mt-4"
                onClick={handleSave}
              >
                {saved ? (
                  <>
                    <CheckCircle className="mr-2 h-4 w-4" />
                    保存成功
                  </>
                ) : (
                  <>
                    <Save className="mr-2 h-4 w-4" />
                    保存配置
                  </>
                )}
              </Button>
            </CardContent>
          </Card>

          {/* About */}
          <Card glass>
            <CardHeader>
              <CardTitle>关于</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-2 text-sm text-slate-400">
                <p>
                  <span className="text-slate-300">版本：</span> 1.0.0
                </p>
                <p>
                  <span className="text-slate-300">产品：</span> 审计小梆梆 (Audit BangBang)
                </p>
                <p>
                  <span className="text-slate-300">定位：</span> 审计师的贾维斯 — 专业、利落、梆梆脆
                </p>
              </div>
            </CardContent>
          </Card>
        </div>
      </main>

      <AICopilot />
    </div>
  );
}
