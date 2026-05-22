"use client";

import { useCallback, useState } from "react";
import { useDropzone } from "react-dropzone";
import { cn } from "@/lib/utils";
import { Upload, FileSpreadsheet, Loader2, Check, X } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

interface DropZoneProps {
  onFileSelect: (file: File) => void;
  accept?: Record<string, string[]>;
  isLoading?: boolean;
  isSuccess?: boolean;
  className?: string;
}

export function DropZone({
  onFileSelect,
  accept = {
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": [".xlsx"],
    "application/vnd.ms-excel": [".xls"],
    "text/csv": [".csv"],
  },
  isLoading = false,
  isSuccess = false,
  className,
}: DropZoneProps) {
  const [fileName, setFileName] = useState<string | null>(null);

  const onDrop = useCallback(
    (acceptedFiles: File[]) => {
      if (acceptedFiles.length > 0) {
        const file = acceptedFiles[0];
        setFileName(file.name);
        onFileSelect(file);
      }
    },
    [onFileSelect]
  );

  const { getRootProps, getInputProps, isDragActive, isDragReject } =
    useDropzone({
      onDrop,
      accept,
      maxFiles: 1,
      disabled: isLoading,
    });

  return (
    <div
      {...getRootProps()}
      className={cn(
        "relative flex min-h-[240px] cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed transition-all duration-300",
        isDragActive && !isDragReject
          ? "border-blue-500 bg-blue-500/10 glow-border"
          : isDragReject
          ? "border-red-500 bg-red-500/10"
          : isSuccess
          ? "border-emerald-500 bg-emerald-500/10"
          : "border-navy-600 bg-navy-800/30 hover:border-blue-500/50 hover:bg-navy-800/50",
        isLoading && "pointer-events-none opacity-70",
        className
      )}
    >
      <input {...getInputProps()} />

      <AnimatePresence mode="wait">
        {isLoading ? (
          <motion.div
            key="loading"
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.9 }}
            className="flex flex-col items-center gap-4"
          >
            <div className="relative">
              <Loader2 className="h-12 w-12 animate-spin text-blue-500" />
              <div className="absolute inset-0 animate-ping">
                <Loader2 className="h-12 w-12 text-blue-500/30" />
              </div>
            </div>
            <div className="text-center">
              <p className="text-lg font-medium text-white">正在处理数据...</p>
              <p className="text-sm text-slate-400">极速净水中，杂质过滤中</p>
            </div>
            {/* 数据流动动画 */}
            <div className="mt-4 h-2 w-48 overflow-hidden rounded-full bg-navy-700">
              <div className="data-flow-bg h-full w-full" />
            </div>
          </motion.div>
        ) : isSuccess ? (
          <motion.div
            key="success"
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.9 }}
            className="flex flex-col items-center gap-4"
          >
            <div className="flex h-16 w-16 items-center justify-center rounded-full bg-emerald-500/20">
              <Check className="h-8 w-8 text-emerald-400" />
            </div>
            <div className="text-center">
              <p className="text-lg font-medium text-white">处理完成!</p>
              <p className="text-sm text-slate-400">{fileName}</p>
            </div>
          </motion.div>
        ) : isDragReject ? (
          <motion.div
            key="reject"
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.9 }}
            className="flex flex-col items-center gap-4"
          >
            <div className="flex h-16 w-16 items-center justify-center rounded-full bg-red-500/20">
              <X className="h-8 w-8 text-red-400" />
            </div>
            <p className="text-lg font-medium text-red-400">不支持的文件格式</p>
          </motion.div>
        ) : (
          <motion.div
            key="idle"
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.9 }}
            className="flex flex-col items-center gap-4"
          >
            <div
              className={cn(
                "flex h-16 w-16 items-center justify-center rounded-full transition-colors",
                isDragActive
                  ? "bg-blue-500/20"
                  : "bg-navy-700/50"
              )}
            >
              {isDragActive ? (
                <Upload className="h-8 w-8 text-blue-400" />
              ) : (
                <FileSpreadsheet className="h-8 w-8 text-slate-400" />
              )}
            </div>
            <div className="text-center">
              <p className="text-lg font-medium text-white">
                {isDragActive ? "松开即可上传" : "拖拽Excel文件到这里"}
              </p>
              <p className="mt-1 text-sm text-slate-400">
                或点击选择文件 · 支持 .xlsx, .xls, .csv
              </p>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
