"use client";

import React, { useState, useRef, useEffect } from "react";
import { motion, useScroll, useTransform, AnimatePresence, useInView } from "framer-motion";
import { Sparkles, UploadCloud, FileSpreadsheet, BrainCircuit, ArrowRight, Droplets } from "lucide-react";
import { cn } from "@/lib/utils";
import Link from "next/link";

// Mouse trail effect component
const MouseTrail = () => {
  const [trails, setTrails] = useState<{ x: number; y: number; id: number }[]>([]);
  const idRef = useRef(0);

  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      const newTrail = { x: e.clientX, y: e.clientY, id: idRef.current++ };
      setTrails(prev => [...prev.slice(-12), newTrail]);
    };

    window.addEventListener("mousemove", handleMouseMove);
    return () => window.removeEventListener("mousemove", handleMouseMove);
  }, []);

  useEffect(() => {
    if (trails.length === 0) return;
    const timeout = setTimeout(() => {
      setTrails(prev => prev.slice(1));
    }, 80);
    return () => clearTimeout(timeout);
  }, [trails]);

  return (
    <div className="fixed inset-0 pointer-events-none z-[100]">
      {trails.map((trail, index) => (
        <motion.div
          key={trail.id}
          initial={{ scale: 1, opacity: 0.6 }}
          animate={{ scale: 0, opacity: 0 }}
          transition={{ duration: 0.5, ease: "easeOut" }}
          className="absolute w-3 h-3 -translate-x-1/2 -translate-y-1/2 rounded-full bg-gradient-to-r from-cyan-400 to-blue-500"
          style={{
            left: trail.x,
            top: trail.y,
            filter: "blur(1px)",
          }}
        />
      ))}
    </div>
  );
};

// Cursor glow effect
const CursorGlow = () => {
  const [position, setPosition] = useState({ x: 0, y: 0 });

  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      setPosition({ x: e.clientX, y: e.clientY });
    };
    window.addEventListener("mousemove", handleMouseMove);
    return () => window.removeEventListener("mousemove", handleMouseMove);
  }, []);

  return (
    <motion.div
      className="fixed pointer-events-none z-[99] w-96 h-96 -translate-x-1/2 -translate-y-1/2 rounded-full"
      animate={{ x: position.x, y: position.y }}
      transition={{ type: "spring", damping: 30, stiffness: 200 }}
      style={{
        background: "radial-gradient(circle, rgba(34, 211, 238, 0.15) 0%, transparent 70%)",
      }}
    />
  );
};

const BackgroundGlow = () => (
  <div className="fixed inset-0 overflow-hidden pointer-events-none">
    <div className="absolute -top-[40%] -left-[20%] w-[70%] h-[70%] rounded-full bg-blue-900/20 blur-[120px] animate-pulse-slow mix-blend-screen" />
    <div className="absolute -bottom-[40%] -right-[20%] w-[70%] h-[70%] rounded-full bg-cyan-900/20 blur-[120px] animate-pulse-slow animation-delay-2000 mix-blend-screen" />
    <div className="absolute top-[20%] left-[50%] translate-x-[-50%] w-[40%] h-[40%] rounded-full bg-indigo-900/10 blur-[100px] mix-blend-screen" />
  </div>
);

const DataReactor = () => {
  const [isHovering, setIsHovering] = useState(false);
  const [isDropped, setIsDropped] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsHovering(false);
    setIsDropped(true);
    setTimeout(() => setIsDropped(false), 3000);
  };

  return (
    <div className="relative group z-10">
      <div className={cn(
        "absolute -inset-1 rounded-2xl bg-gradient-to-r from-cyan-500 via-blue-600 to-purple-600 opacity-30 blur-xl transition-all duration-500 group-hover:opacity-60 group-hover:blur-2xl",
        isHovering && "opacity-80 blur-3xl animate-pulse",
        isDropped && "opacity-100 blur-[100px] duration-200"
      )} />
      <div
        className="relative rounded-2xl bg-background/80 backdrop-blur-xl border border-white/10 p-12 text-center overflow-hidden glass-border cursor-pointer"
        onDragOver={(e) => { e.preventDefault(); setIsHovering(true); }}
        onDragLeave={() => setIsHovering(false)}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
      >
        <input type="file" className="hidden" ref={fileInputRef} accept=".xlsx,.xls,.csv" />
        <div className="absolute inset-0 bg-glass-gradient pointer-events-none" />
        <AnimatePresence mode="wait">
          {!isDropped ? (
            <motion.div key="upload" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -10 }} className="flex flex-col items-center space-y-6">
              <div className={cn("p-6 rounded-full bg-white/5 ring-1 ring-white/10 transition-all duration-500 group-hover:scale-110 group-hover:bg-cyan-500/10", isHovering && "scale-125 bg-cyan-500/20 ring-cyan-400")}>
                <UploadCloud className={cn("w-12 h-12 text-slate-400 transition-colors group-hover:text-cyan-400", isHovering && "text-cyan-300")} />
              </div>
              <div>
                <h3 className="text-2xl font-semibold text-white mb-2">
                  <span className="bg-clip-text text-transparent bg-gradient-to-r from-cyan-300 to-blue-400 font-bold">Drop</span> Any Messy Ledger
                </h3>
                <p className="text-slate-400 text-sm max-w-md mx-auto">
                  支持 SAP、金蝶、用友或任意格式的 Excel
                  <br />AI Engine 将在瞬间将其转化为标准审计底稿
                </p>
              </div>
            </motion.div>
          ) : (
            <motion.div key="proc" initial={{ opacity: 0, scale: 1.1 }} animate={{ opacity: 1, scale: 1 }} className="flex flex-col items-center space-y-6 py-10">
              <div className="relative">
                <div className="absolute inset-0 rounded-full bg-cyan-500 blur-md animate-ping opacity-50" />
                <div className="relative p-6 rounded-full bg-gradient-to-tr from-cyan-500 to-blue-600 animate-spin-slow"><BrainCircuit className="w-12 h-12 text-white" /></div>
              </div>
              <h3 className="text-2xl font-semibold text-white text-glow">AI Engine Processing...</h3>
              <p className="text-cyan-300/80 text-sm">Running ETL & Pattern Matching</p>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  );
};

// Animated section wrapper with better scroll trigger
const AnimatedSection = ({ children, className }: { children: React.ReactNode; className?: string }) => {
  const ref = useRef(null);
  const isInView = useInView(ref, { once: true, margin: "-100px" });

  return (
    <motion.div
      ref={ref}
      initial={{ opacity: 0, y: 80 }}
      animate={isInView ? { opacity: 1, y: 0 } : { opacity: 0, y: 80 }}
      transition={{ duration: 0.8, ease: [0.21, 0.47, 0.32, 0.98] }}
      className={className}
    >
      {children}
    </motion.div>
  );
};

const FeatureCard = ({ icon: Icon, title, description, delay, href, index }: { icon: React.ElementType; title: string; description: string; delay: number; href: string; index: number }) => {
  const ref = useRef(null);
  const isInView = useInView(ref, { once: true, margin: "-50px" });

  return (
    <motion.div
      ref={ref}
      initial={{ opacity: 0, y: 60, scale: 0.95 }}
      animate={isInView ? { opacity: 1, y: 0, scale: 1 } : { opacity: 0, y: 60, scale: 0.95 }}
      transition={{
        duration: 0.7,
        delay: index * 0.15,
        ease: [0.21, 0.47, 0.32, 0.98]
      }}
    >
      <Link href={href}>
        <div className="group relative rounded-xl border border-white/10 bg-surface/50 backdrop-blur-lg p-8 overflow-hidden hover:border-white/20 transition-all duration-500 h-full hover:scale-[1.02] hover:shadow-glow-cyan">
          <div className="absolute inset-0 bg-gradient-to-br from-cyan-500/5 via-transparent to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500" />
          <div className="relative z-10 flex flex-col h-full">
            <motion.div
              className="mb-6 p-4 rounded-2xl bg-white/5 w-fit ring-1 ring-white/10 group-hover:ring-cyan-500/30 transition-all"
              whileHover={{ rotate: [0, -10, 10, 0], transition: { duration: 0.5 } }}
            >
              <Icon className="w-8 h-8 text-cyan-400/80 group-hover:text-cyan-300" />
            </motion.div>
            <h4 className="text-xl font-semibold text-white mb-4">{title}</h4>
            <p className="text-slate-400 leading-relaxed flex-grow">{description}</p>
            <div className="mt-8 flex items-center text-sm text-cyan-500 font-medium opacity-0 -translate-x-4 group-hover:opacity-100 group-hover:translate-x-0 transition-all duration-300">
              Enter Module <ArrowRight className="ml-2 w-4 h-4" />
            </div>
          </div>
        </div>
      </Link>
    </motion.div>
  );
};

export default function Home() {
  const containerRef = useRef(null);
  const heroRef = useRef(null);
  const { scrollYProgress } = useScroll({ target: heroRef, offset: ["start start", "end start"] });
  const y = useTransform(scrollYProgress, [0, 1], ["0%", "30%"]);
  const opacity = useTransform(scrollYProgress, [0, 0.8], [1, 0]);
  const scale = useTransform(scrollYProgress, [0, 1], [1, 0.95]);

  return (
    <main ref={containerRef} className="relative bg-background selection:bg-cyan-500/30 overflow-x-hidden">
      <MouseTrail />
      <CursorGlow />
      <BackgroundGlow />

      <nav className="fixed top-0 inset-x-0 z-50 h-20 flex items-center justify-between px-8 md:px-20 bg-background/5 backdrop-blur-md border-b border-white/5">
        <div className="flex items-center space-x-2">
          <motion.div
            className="w-8 h-8 bg-gradient-to-tr from-cyan-400 to-blue-600 rounded-lg flex items-center justify-center"
            whileHover={{ rotate: 180, scale: 1.1 }}
            transition={{ duration: 0.3 }}
          >
            <Sparkles className="w-5 h-5 text-white" strokeWidth={2.5} />
          </motion.div>
          <span className="text-lg font-bold text-white">审计小梆梆</span>
        </div>
        <div className="flex space-x-8 text-sm font-medium text-slate-400">
          <a href="#features" className="hover:text-white transition-colors">Modules</a>
          <Link href="/cleaner" className="hover:text-white transition-colors">Data Cleaner</Link>
          <Link href="/settings" className="text-cyan-400 hover:text-white transition-colors">Settings</Link>
        </div>
      </nav>

      {/* Hero Section */}
      <section ref={heroRef} className="relative h-screen flex flex-col items-center justify-center pt-20 px-4">
        <motion.div style={{ y, opacity, scale }} className="text-center z-10 max-w-4xl mx-auto">
          <motion.div
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.8 }}
            className="inline-flex items-center space-x-2 px-4 py-2 rounded-full bg-white/5 border border-white/10 mb-8"
          >
            <span className="relative flex h-2.5 w-2.5">
              <span className="animate-ping absolute h-full w-full rounded-full bg-cyan-400 opacity-75"></span>
              <span className="relative rounded-full h-2.5 w-2.5 bg-cyan-500"></span>
            </span>
            <span className="text-xs font-medium text-cyan-300 tracking-wider">THE FUTURE OF AUDIT IS HERE</span>
          </motion.div>

          <motion.h1
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="text-5xl md:text-7xl font-extrabold tracking-tight text-white mb-8 leading-[1.2]"
          >
            以光速与逻辑<br />
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-cyan-400 via-blue-500 to-purple-600 text-glow">
              Redefine Audit
            </span>
          </motion.h1>

          <motion.p
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
            className="text-xl md:text-2xl text-slate-400 max-w-2xl mx-auto mb-16"
          >
            Your AI-Powered Audit Command Center<br />
            从混乱数据到完美底稿，只需一次清脆的拖拽<br />
            <span className="text-cyan-400 font-medium">就问你梆梆不梆梆</span>
          </motion.p>

          <motion.div
            initial={{ opacity: 0, y: 40 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.6 }}
            className="max-w-2xl mx-auto"
          >
            <DataReactor />
          </motion.div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 1.5 }}
          className="absolute bottom-10 left-1/2 -translate-x-1/2 flex flex-col items-center space-y-2 text-slate-500"
        >
          <span className="text-xs tracking-widest">SCROLL TO EXPLORE</span>
          <motion.div
            animate={{ y: [0, 10, 0] }}
            transition={{ duration: 1.5, repeat: Infinity }}
            className="w-1 h-8 rounded-full bg-gradient-to-b from-slate-500 to-transparent"
          />
        </motion.div>
      </section>

      {/* Features Section */}
      <section id="features" className="relative z-20 py-32 px-8 md:px-20 bg-background/50 backdrop-blur-lg border-t border-white/5">
        <div className="max-w-7xl mx-auto">
          <AnimatedSection className="text-center mb-24">
            <motion.h2
              className="text-4xl md:text-5xl font-bold text-white mb-6"
            >
              Core Modules for{" "}
              <span className="text-transparent bg-clip-text bg-gradient-to-r from-cyan-400 to-blue-500">
                Big 4 Pros
              </span>
            </motion.h2>
            <p className="text-slate-400 text-lg max-w-3xl mx-auto">
              抛弃繁琐的手工与等待，让 AI 接管重复性劳动。Stay rigorous, but blazingly fast.
            </p>
          </AnimatedSection>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-8 lg:gap-12">
            <FeatureCard
              index={0}
              delay={0}
              icon={Droplets}
              title="Smart Cleaner"
              description="无论客户给的是 SAP 还是手搓的 Excel，AI 都能瞬间识别字段，将其清洗并转化为标准的审计序时账。No manual alignment needed."
              href="/cleaner"
            />
            <FeatureCard
              index={1}
              delay={0.1}
              icon={FileSpreadsheet}
              title="Auto Workpaper"
              description="基于清洗后的数据，自动将数字填入您预设的四大标准底稿模板。Formulas and formats perfectly preserved."
              href="/workpaper"
            />
            <FeatureCard
              index={2}
              delay={0.2}
              icon={BrainCircuit}
              title="AI Reviewer"
              description="像一位严格的经理一样审查您的手工底稿。自动揪出勾稽不平、公式错误和潜在的准则违规风险。"
              href="/reviewer"
            />
            <FeatureCard
              index={3}
              delay={0.3}
              icon={Sparkles}
              title="Audit Copilot"
              description="内嵌最新会计准则的 RAG 知识库。随时解答复杂的确认问题，并生成专业严谨的审计说明文案。"
              href="/consultant"
            />
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-20 text-center text-slate-500 text-sm border-t border-white/5 bg-background">
        <motion.div
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          viewport={{ once: true }}
          transition={{ duration: 0.8 }}
        >
          2025 审计小梆梆 · Built for Modern Auditors
        </motion.div>
      </footer>
    </main>
  );
}
