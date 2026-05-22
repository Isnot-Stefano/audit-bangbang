"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";
import {
  Droplets,
  FileSpreadsheet,
  Bot,
  BookOpen,
  Settings,
  Sparkles,
} from "lucide-react";

const navigation = [
  {
    name: "极速净水机",
    href: "/cleaner",
    icon: Droplets,
    description: "智能数据清洗",
  },
  {
    name: "自动生产线",
    href: "/workpaper",
    icon: FileSpreadsheet,
    description: "底稿自动生成",
  },
  {
    name: "AI 复核官",
    href: "/reviewer",
    icon: Bot,
    description: "智能底稿复核",
  },
  {
    name: "审计百宝箱",
    href: "/consultant",
    icon: BookOpen,
    description: "准则问答咨询",
  },
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="fixed left-0 top-0 z-40 h-screen w-64 glass-card rounded-none border-r border-navy-700/30">
      {/* Logo */}
      <div className="flex h-16 items-center gap-3 border-b border-navy-700/30 px-6">
        <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-blue-600 shadow-glow">
          <Sparkles className="h-5 w-5 text-white" />
        </div>
        <div>
          <h1 className="text-lg font-bold text-white">审计小梆梆</h1>
          <p className="text-xs text-slate-400">Audit BangBang</p>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 space-y-1 p-4">
        {navigation.map((item) => {
          const isActive = pathname === item.href;
          return (
            <Link
              key={item.name}
              href={item.href}
              className={cn(
                "group flex items-center gap-3 rounded-lg px-4 py-3 text-sm font-medium transition-all duration-200",
                isActive
                  ? "bg-blue-600/20 text-blue-400 shadow-glow"
                  : "text-slate-400 hover:bg-navy-800/50 hover:text-white"
              )}
            >
              <item.icon
                className={cn(
                  "h-5 w-5 transition-colors",
                  isActive ? "text-blue-400" : "text-slate-500 group-hover:text-blue-400"
                )}
              />
              <div>
                <div>{item.name}</div>
                <div className="text-xs text-slate-500">{item.description}</div>
              </div>
            </Link>
          );
        })}
      </nav>

      {/* Footer */}
      <div className="border-t border-navy-700/30 p-4">
        <Link
          href="/settings"
          className="flex items-center gap-3 rounded-lg px-4 py-3 text-sm font-medium text-slate-400 transition-colors hover:bg-navy-800/50 hover:text-white"
        >
          <Settings className="h-5 w-5" />
          <span>设置</span>
        </Link>
        <div className="mt-4 px-4 text-xs text-slate-600">
          v1.0.0 · 梆梆脆！
        </div>
      </div>
    </aside>
  );
}
