"use client";

import { useState } from "react";
import { Sidebar } from "@/components/layout/sidebar";
import { AICopilot } from "@/components/layout/ai-copilot";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import {
  BookOpen,
  Send,
  Loader2,
  Sparkles,
  FileText,
  Copy,
  CheckCircle,
} from "lucide-react";
import ReactMarkdown from "react-markdown";

const quickTopics = [
  "审计抽样的要求是什么？",
  "如何确定重要性水平？",
  "收入确认的五步法是什么？",
  "函证的替代程序有哪些？",
  "坏账计提比例的一般规定？",
  "关联方交易的披露要求？",
];

export default function ConsultantPage() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [copied, setCopied] = useState(false);

  const handleAsk = async (q?: string) => {
    const queryQuestion = q || question;
    if (!queryQuestion.trim()) return;

    setIsLoading(true);
    setAnswer(null);

    try {
      const res = await fetch("http://localhost:8000/api/consultant/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: queryQuestion }),
      });

      if (!res.ok) throw new Error("请求失败");

      const data = await res.json();
      setAnswer(data.answer);
    } catch (error) {
      console.error("咨询失败:", error);
      // 模拟响应用于演示
      setAnswer(`## 关于「${queryQuestion}」的解答

根据《中国注册会计师审计准则》相关规定：

### 1. 基本概念
审计抽样是指审计人员对具有审计相关性的总体中低于百分之百的项目实施审计程序，使所有抽样单元都有被选取的机会，为审计人员针对整个总体得出结论提供合理基础。

### 2. 主要要求
- **样本设计**：应当考虑审计目标和拟测试总体的特征
- **样本规模**：应足以将抽样风险降至可接受的低水平
- **选取方法**：可采用统计抽样或非统计抽样方法

### 3. 实务建议
在确定样本规模时，需要综合考虑：
- 可接受的抽样风险水平
- 可容忍错报或偏差率
- 预计总体错报或偏差率

> 参考：《中国注册会计师审计准则第1314号——审计抽样》`);
    } finally {
      setIsLoading(false);
    }
  };

  const handleCopy = () => {
    if (answer) {
      navigator.clipboard.writeText(answer);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  const handleQuickTopic = (topic: string) => {
    setQuestion(topic);
    handleAsk(topic);
  };

  return (
    <div className="flex min-h-screen bg-background">
      <Sidebar />

      <main className="ml-64 flex-1 p-8">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center gap-4">
            <div className="flex h-12 w-12 items-center justify-center rounded-xl bg-gradient-to-br from-emerald-500 to-teal-500 shadow-glow">
              <BookOpen className="h-6 w-6 text-white" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-white">审计百宝箱</h1>
              <p className="text-slate-400">
                准则查询、文案生成，有问必答
              </p>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-3 gap-6">
          {/* Left: Input & Quick Topics */}
          <div className="space-y-6">
            {/* Question Input */}
            <Card glass>
              <CardHeader>
                <CardTitle className="text-lg">提问咨询</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <textarea
                    value={question}
                    onChange={(e) => setQuestion(e.target.value)}
                    placeholder="输入你的审计问题..."
                    className="w-full h-32 rounded-lg bg-navy-800/50 px-4 py-3 text-sm text-white placeholder-slate-500 outline-none resize-none focus:ring-2 focus:ring-blue-500"
                  />
                  <Button
                    variant="glow"
                    className="w-full"
                    onClick={() => handleAsk()}
                    disabled={isLoading || !question.trim()}
                  >
                    {isLoading ? (
                      <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    ) : (
                      <Send className="mr-2 h-4 w-4" />
                    )}
                    发送问题
                  </Button>
                </div>
              </CardContent>
            </Card>

            {/* Quick Topics */}
            <Card glass>
              <CardHeader>
                <CardTitle className="text-lg">常见问题</CardTitle>
                <CardDescription>点击快速提问</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-2">
                  {quickTopics.map((topic, index) => (
                    <button
                      key={index}
                      onClick={() => handleQuickTopic(topic)}
                      className="w-full text-left rounded-lg bg-navy-800/30 px-4 py-3 text-sm text-slate-300 transition-colors hover:bg-navy-700/50 hover:text-white"
                    >
                      {topic}
                    </button>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Right: Answer Display */}
          <div className="col-span-2">
            <Card glass className="h-full">
              <CardHeader>
                <div className="flex items-center justify-between">
                  <CardTitle className="flex items-center gap-2 text-lg">
                    <Sparkles className="h-5 w-5 text-blue-400" />
                    AI 解答
                  </CardTitle>
                  {answer && (
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={handleCopy}
                      className="text-slate-400 hover:text-white"
                    >
                      {copied ? (
                        <>
                          <CheckCircle className="mr-2 h-4 w-4 text-emerald-400" />
                          已复制
                        </>
                      ) : (
                        <>
                          <Copy className="mr-2 h-4 w-4" />
                          复制
                        </>
                      )}
                    </Button>
                  )}
                </div>
              </CardHeader>
              <CardContent>
                {isLoading ? (
                  <div className="flex flex-col items-center justify-center py-20">
                    <Loader2 className="h-10 w-10 animate-spin text-blue-500" />
                    <p className="mt-4 text-slate-400">AI 正在思考中...</p>
                  </div>
                ) : answer ? (
                  <div className="prose prose-invert prose-sm max-w-none">
                    <ReactMarkdown
                      components={{
                        h2: ({ children }) => (
                          <h2 className="text-lg font-semibold text-white mt-6 mb-3">
                            {children}
                          </h2>
                        ),
                        h3: ({ children }) => (
                          <h3 className="text-base font-medium text-slate-200 mt-4 mb-2">
                            {children}
                          </h3>
                        ),
                        p: ({ children }) => (
                          <p className="text-slate-300 mb-3 leading-relaxed">
                            {children}
                          </p>
                        ),
                        ul: ({ children }) => (
                          <ul className="list-disc list-inside space-y-1 text-slate-300 mb-3">
                            {children}
                          </ul>
                        ),
                        li: ({ children }) => (
                          <li className="text-slate-300">{children}</li>
                        ),
                        blockquote: ({ children }) => (
                          <blockquote className="border-l-2 border-blue-500 pl-4 italic text-slate-400 my-4">
                            {children}
                          </blockquote>
                        ),
                        strong: ({ children }) => (
                          <strong className="font-semibold text-white">
                            {children}
                          </strong>
                        ),
                      }}
                    >
                      {answer}
                    </ReactMarkdown>
                  </div>
                ) : (
                  <div className="flex flex-col items-center justify-center py-20 text-center">
                    <FileText className="h-16 w-16 text-slate-600" />
                    <h3 className="mt-4 text-lg font-medium text-slate-400">
                      等待你的问题
                    </h3>
                    <p className="mt-2 text-sm text-slate-500">
                      输入问题或选择常见问题快速开始
                    </p>
                  </div>
                )}
              </CardContent>
            </Card>
          </div>
        </div>
      </main>

      <AICopilot />
    </div>
  );
}
