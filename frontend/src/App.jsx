import { useEffect, useState } from "react";
import {
  Database,
  Play,
  Upload,
  CheckCircle2,
  Copy,
  Sparkles,
  Search,
  Cpu,
  Layers,
  Clock,
  FileDown,
  Zap,
} from "lucide-react";
import SideRays from "./components/SideRays";
import GooeyNav from "./components/GooeyNav";
import SplitText from "./components/SplitText";
import BorderGlow from "./components/BorderGlow";
import Features20 from "./components/Features20";
import AnimatedList from "./components/AnimatedList";

const API_BASE = (import.meta.env.VITE_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

const GLOW_PROPS = {
  edgeSensitivity: 30,
  glowColor: "38 92 68",
  backgroundColor: "#11131D",
  borderRadius: 20,
  glowRadius: 36,
  glowIntensity: 1.0,
  coneSpread: 25,
  colors: ["#FFC46B", "#FF9900", "#38bdf8"],
};

export default function App() {
  const [data, setData] = useState(null);
  const [rowCount, setRowCount] = useState(25000);
  const [loading, setLoading] = useState(false);
  const [activeStage, setActiveStage] = useState(0);
  const [activeNavIndex, setActiveNavIndex] = useState(0);
  const [filterType, setFilterType] = useState("ALL");
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedDup, setSelectedDup] = useState(null);
  const [logs, setLogs] = useState("");
  const [error, setError] = useState("");

  const fetchLatest = async () => {
    try {
      const res = await fetch(`${API_BASE}/api/results`);
      const json = await res.json();
      setData(json);
    } catch {
      setError("Backend API offline. Start FastAPI on port 8000 or check VITE_API_URL.");
    }
  };

  useEffect(() => {
    fetchLatest();
  }, []);

  const simulateStages = () => {
    setActiveStage(1);
    const t1 = setTimeout(() => setActiveStage(2), 1200);
    const t2 = setTimeout(() => setActiveStage(3), 2600);
    return () => {
      clearTimeout(t1);
      clearTimeout(t2);
    };
  };

  const runWithRows = async (rowsToRun) => {
    setLoading(true);
    setError("");
    const cleanup = simulateStages();
    try {
      const res = await fetch(`${API_BASE}/api/generate-and-run`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ rows: Number(rowsToRun) }),
      });
      const json = await res.json();
      if (!res.ok) throw new Error(json.detail || "Job failed");
      setLogs(json.logs);
      setData(json.results);
      setActiveStage(4);
    } catch (err) {
      setError(err.message);
      setActiveStage(0);
    } finally {
      cleanup();
      setLoading(false);
    }
  };

  const handleFileUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setLoading(true);
    setError("");
    const cleanup = simulateStages();
    try {
      const formData = new FormData();
      formData.append("file", file);
      const res = await fetch(`${API_BASE}/api/upload-and-run`, {
        method: "POST",
        body: formData,
      });
      const json = await res.json();
      if (!res.ok) throw new Error(json.detail || "Upload failed");
      setLogs(json.logs);
      setData(json.results);
      setActiveStage(4);
    } catch (err) {
      setError(err.message);
      setActiveStage(0);
    } finally {
      cleanup();
      setLoading(false);
      e.target.value = "";
    }
  };

  const summary = data?.summary || {};
  const duplicates = (data?.duplicates_sample || []).filter((row) => {
    const matchesType = filterType === "ALL" || row.duplicate_type === filterType;
    const q = searchQuery.toLowerCase();
    const matchesSearch =
      !q ||
      row.full_name?.toLowerCase().includes(q) ||
      row.duplicate_record_id?.toLowerCase().includes(q) ||
      row.matched_master_id?.toLowerCase().includes(q) ||
      row.city?.toLowerCase().includes(q);
    return matchesType && matchesSearch;
  });

  useEffect(() => {
    if (duplicates.length > 0 && !selectedDup) {
      setSelectedDup(duplicates[0]);
    }
  }, [duplicates, selectedDup]);

  const gooeyItems = [
    { label: "Dashboard", href: "#top", icon: <Layers className="w-4 h-4" /> },
    { label: "Run 10K", icon: <Zap className="w-4 h-4" /> },
    { label: "Run 50K", icon: <Zap className="w-4 h-4" /> },
    {
      label: "Clean CSV",
      href: `${API_BASE}/api/download/deduplicated_clean.csv`,
      icon: <FileDown className="w-4 h-4" />,
    },
    {
      label: "Duplicates CSV",
      href: `${API_BASE}/api/download/detected_duplicates.csv`,
      icon: <FileDown className="w-4 h-4" />,
    },
  ];

  const handleGooeyChange = (index) => {
    setActiveNavIndex(index);
    if (index === 1) runWithRows(10000);
    if (index === 2) runWithRows(50000);
  };

  const animatedDuplicateItems = duplicates.slice(0, 60).map((row, idx) => {
    const isExact = row.duplicate_type === "DUPLICATE_EXACT";
    return {
      id: `${row.duplicate_record_id}-${idx}`,
      raw: row,
      icon: isExact ? (
        <Copy className="w-4 h-4 text-amber-400" />
      ) : (
        <Sparkles className="w-4 h-4 text-purple-400" />
      ),
      title: `${row.full_name} (${row.duplicate_record_id})`,
      description: `Matched Master: ${row.matched_master_id} • ${row.city} • ${row.phone}`,
      meta: `${isExact ? "EXACT" : "FUZZY"} ${(Number(row.similarity_score) * 100).toFixed(0)}%`,
    };
  });

  return (
    <div id="top" className="relative min-h-screen bg-[#07080D] text-slate-100 overflow-x-hidden">
      {/* Full-Screen SideRays WebGL Background */}
      <div className="fixed inset-0 z-0 pointer-events-none">
        <SideRays
          rayColor1="#FFC46B"
          rayColor2="#96c8ff"
          origin="top-right"
          speed={2.5}
          intensity={1.6}
          spread={2}
          density={5}
          followMouse={true}
          opacity={0.75}
        />
      </div>

      {/* Foreground Content Layer */}
      <div className="relative z-10 max-w-7xl mx-auto px-6 pt-6 pb-16 space-y-8">
        {/* Top Bar with MapReduce Logo + GooeyNav Menu */}
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="inline-flex items-center gap-2.5 px-4 py-2 rounded-full bg-[#26232E]/70 backdrop-blur-xl border border-white/10 shadow-lg select-none">
            <svg
              width="30"
              height="24"
              viewBox="0 0 120 96"
              fill="none"
              xmlns="http://www.w3.org/2000/svg"
              aria-hidden="true"
            >
              <line x1="26" y1="48" x2="62" y2="16" stroke="#FF9900" strokeWidth="5" />
              <line x1="26" y1="48" x2="96" y2="34" stroke="#FF9900" strokeWidth="5" />
              <line x1="26" y1="48" x2="96" y2="62" stroke="#FF9900" strokeWidth="5" />
              <line x1="26" y1="48" x2="62" y2="80" stroke="#FF9900" strokeWidth="5" />
              <line x1="62" y1="16" x2="96" y2="34" stroke="#FF9900" strokeWidth="5" />
              <line x1="62" y1="16" x2="96" y2="62" stroke="#FF9900" strokeWidth="5" />
              <line x1="96" y1="34" x2="96" y2="62" stroke="#FF9900" strokeWidth="5" />
              <line x1="96" y1="34" x2="62" y2="80" stroke="#FF9900" strokeWidth="5" />
              <line x1="96" y1="62" x2="62" y2="80" stroke="#FF9900" strokeWidth="5" />
              <rect x="6" y="31" width="36" height="34" rx="5" fill="#FF9900" />
              <rect x="51" y="5" width="22" height="22" rx="4" fill="#FF9900" />
              <rect x="85" y="23" width="22" height="22" rx="4" fill="#FF9900" />
              <rect x="85" y="51" width="22" height="22" rx="4" fill="#FF9900" />
              <rect x="51" y="69" width="22" height="22" rx="4" fill="#FF9900" />
            </svg>
            <span className="text-white font-bold tracking-tight text-base">
              MapReduce
            </span>
          </div>

          <GooeyNav
            items={gooeyItems}
            activeIndex={activeNavIndex}
            onChange={handleGooeyChange}
            theme="dark"
            color="#FFC46B"
            activeTextColor="#090D16"
            colors={["#FFC46B", "#FF9900", "#38bdf8"]}
            size="md"
            frame={true}
            particleCount={15}
            spread={56}
            animationTime={600}
            timeVariance={300}
            gooeyness={0.5}
            wobble={0.5}
            hoverEffect={true}
          />

          <button
            onClick={() => runWithRows(rowCount)}
            disabled={loading}
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-full bg-gradient-to-r from-amber-400 to-amber-300 hover:brightness-105 disabled:opacity-50 text-slate-950 text-sm font-bold transition cursor-pointer shadow-lg shadow-amber-500/20"
          >
            <Play className="w-4 h-4 fill-current" />
            {loading ? "Running..." : "Run Job"}
          </button>
        </div>

        {/* SplitText Animated Project Title */}
        <header className="pt-4 pb-2 text-center space-y-3">
          <SplitText
            tag="h1"
            text="Map Reducer"
            className="text-5xl sm:text-7xl font-extrabold tracking-tight text-slate-50"
            effect="rise"
            splitType="chars"
            delay={45}
            duration={1.1}
            staggerFrom="start"
            trigger="load"
            hoverEffect="lift"
            accentColor="#FFC46B"
            textAlign="center"
          />
          <p className="text-sm text-slate-300/80 max-w-2xl mx-auto font-medium">
            Distributed Duplicate Record Detection using Multi-Key Blocking (B1/B2), SHA-256 Exact
            Signatures, and Fuzzy Entity Resolution
          </p>
        </header>

        {error && (
          <div className="p-4 rounded-2xl bg-red-500/15 backdrop-blur-md border border-red-500/30 text-red-200 text-sm">
            {error}
          </div>
        )}

        {/* Execution Control Panel + Hadoop Streaming Counters with BorderGlow */}
        <section className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <BorderGlow {...GLOW_PROPS} className="lg:col-span-2">
            <div className="p-6 space-y-5">
              <div className="flex items-center justify-between">
                <h2 className="text-xs font-bold uppercase tracking-widest text-slate-300">
                  Execute MapReduce Pipeline
                </h2>
                <span className="text-xs font-medium px-3 py-1 rounded-full bg-amber-400/10 text-amber-200 border border-amber-400/20">
                  Hadoop Streaming Compatible
                </span>
              </div>

              <div className="flex flex-wrap items-center gap-4">
                <div>
                  <label className="block text-xs text-slate-400 mb-1.5 font-medium">
                    Synthetic Dataset Scale
                  </label>
                  <select
                    value={rowCount}
                    onChange={(e) => setRowCount(e.target.value)}
                    disabled={loading}
                    className="px-3.5 py-2.5 rounded-xl bg-black/50 border border-white/15 text-sm text-white focus:outline-none focus:border-amber-300"
                  >
                    <option value={10000}>10,000 Records (~2,000 Dups)</option>
                    <option value={25000}>25,000 Records (~5,000 Dups)</option>
                    <option value={50000}>50,000 Records (~10,000 Dups)</option>
                    <option value={100000}>100,000 Records (~20,000 Dups)</option>
                  </select>
                </div>

                <div className="pt-5 flex flex-wrap items-center gap-3">
                  <button
                    onClick={() => runWithRows(rowCount)}
                    disabled={loading}
                    className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-gradient-to-r from-amber-400 to-amber-300 hover:brightness-105 disabled:opacity-50 text-slate-950 text-sm font-bold transition cursor-pointer shadow-lg shadow-amber-500/20"
                  >
                    <Play className="w-4 h-4 fill-current" />
                    {loading ? "Running MapReduce..." : "Generate & Run Job"}
                  </button>

                  <label className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-white/5 hover:bg-white/10 border border-white/15 text-slate-100 text-sm font-semibold transition cursor-pointer">
                    <Upload className="w-4 h-4 text-sky-300" />
                    Upload Custom CSV
                    <input
                      type="file"
                      accept=".csv"
                      onChange={handleFileUpload}
                      disabled={loading}
                      className="hidden"
                    />
                  </label>
                </div>
              </div>
            </div>
          </BorderGlow>

          {/* Hadoop Streaming YARN Counters Card */}
          <BorderGlow {...GLOW_PROPS}>
            <div className="p-6 h-full flex flex-col justify-between">
              <div>
                <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-widest text-slate-300 mb-4">
                  <Cpu className="w-4 h-4 text-sky-300" />
                  Hadoop Streaming Counters
                </div>
                {summary.counters && Object.keys(summary.counters).length > 0 ? (
                  <div className="space-y-2.5">
                    {Object.entries(summary.counters).map(([k, v]) => (
                      <div
                        key={k}
                        className="flex items-center justify-between text-xs py-1.5 border-b border-white/10"
                      >
                        <span className="text-slate-300 font-medium">{k}</span>
                        <span className="font-bold text-amber-300">
                          {Number(v).toLocaleString()}
                        </span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-xs text-slate-400">
                    Run a job to populate YARN job counters.
                  </p>
                )}
              </div>

              <div className="mt-4 pt-3 border-t border-white/10 flex items-center justify-between text-xs text-slate-300 font-medium">
                <span className="inline-flex items-center gap-1.5">
                  <Layers className="w-3.5 h-3.5 text-sky-300" />
                  Blocks: {(summary.blocks_created || 0).toLocaleString()}
                </span>
                <span className="inline-flex items-center gap-1.5">
                  <Clock className="w-3.5 h-3.5 text-emerald-400" />
                  Time: {summary.execution_time || 0}s
                </span>
              </div>
            </div>
          </BorderGlow>
        </section>

        {/* Features 20 Ruled Six-Cell Architecture Block */}
        <section>
          <Features20
            activeStage={activeStage}
            summary={summary}
            onRunQuick={runWithRows}
          />
        </section>

        {/* KPI Summary Cards with BorderGlow */}
        <section className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <KpiCard
            title="Total Input Records"
            value={(summary.total_records || 0).toLocaleString()}
            sub="Ingested CSV Rows"
            icon={<Database className="w-5 h-5 text-sky-300" />}
          />
          <KpiCard
            title="Unique Clean Records"
            value={(summary.unique_records || 0).toLocaleString()}
            sub="Master Entities Retained"
            icon={<CheckCircle2 className="w-5 h-5 text-emerald-400" />}
          />
          <KpiCard
            title="Exact Duplicates"
            value={(summary.exact_duplicates || 0).toLocaleString()}
            sub="SHA-256 Signature Match"
            icon={<Copy className="w-5 h-5 text-amber-300" />}
          />
          <KpiCard
            title="Fuzzy Duplicates"
            value={(summary.fuzzy_duplicates || 0).toLocaleString()}
            sub="Similarity Score >= 0.85"
            icon={<Sparkles className="w-5 h-5 text-purple-300" />}
          />
        </section>

        {/* AnimatedList Duplicate Inspector + Selected Record Detail with BorderGlow */}
        <BorderGlow {...GLOW_PROPS}>
          <section className="p-6 space-y-5">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div>
                <h2 className="text-base font-bold text-white">
                  Detected Duplicate Audit Inspector
                </h2>
                <p className="text-xs text-slate-400">
                  Select any duplicate entry from the animated list to inspect its master entity link
                </p>
              </div>

              <div className="flex flex-wrap items-center gap-3">
                <div className="relative">
                  <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
                  <input
                    type="text"
                    placeholder="Search name, ID, city..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    className="pl-9 pr-3 py-1.5 rounded-xl bg-black/40 border border-white/15 text-xs text-white focus:outline-none focus:border-amber-300"
                  />
                </div>

                {["ALL", "DUPLICATE_EXACT", "DUPLICATE_FUZZY"].map((type) => (
                  <button
                    key={type}
                    onClick={() => setFilterType(type)}
                    className={`px-3 py-1.5 rounded-xl text-xs font-semibold border transition cursor-pointer ${
                      filterType === type
                        ? "bg-amber-400 border-amber-300 text-slate-950"
                        : "bg-white/5 border-white/15 text-slate-200 hover:bg-white/10"
                    }`}
                  >
                    {type === "ALL" ? "All" : type.replace("DUPLICATE_", "")}
                  </button>
                ))}
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-5 gap-6 items-start">
              <div className="lg:col-span-3">
                <AnimatedList
                  items={animatedDuplicateItems}
                  onItemSelect={(item) => setSelectedDup(item.raw)}
                  animation="pop"
                  theme="dark"
                  accentColor="#FFC46B"
                  width="100%"
                  maxHeight={420}
                />
              </div>

              {/* Selected Duplicate Entity Card */}
              <div className="lg:col-span-2 p-5 rounded-2xl bg-black/40 border border-white/10 space-y-4">
                <div className="text-xs font-bold uppercase tracking-widest text-amber-300">
                  Entity Resolution Details
                </div>
                {selectedDup ? (
                  <div className="space-y-3 text-xs">
                    <div className="flex justify-between py-2 border-b border-white/10">
                      <span className="text-slate-400">Classification</span>
                      <span className="font-bold text-white">{selectedDup.duplicate_type}</span>
                    </div>
                    <div className="flex justify-between py-2 border-b border-white/10">
                      <span className="text-slate-400">Duplicate Record ID</span>
                      <span className="font-bold text-amber-300">{selectedDup.duplicate_record_id}</span>
                    </div>
                    <div className="flex justify-between py-2 border-b border-white/10">
                      <span className="text-slate-400">Canonical Master ID</span>
                      <span className="font-bold text-emerald-400">{selectedDup.matched_master_id}</span>
                    </div>
                    <div className="flex justify-between py-2 border-b border-white/10">
                      <span className="text-slate-400">Confidence Score</span>
                      <span className="font-bold text-sky-300">
                        {(Number(selectedDup.similarity_score) * 100).toFixed(1)}%
                      </span>
                    </div>
                    <div className="flex justify-between py-2 border-b border-white/10">
                      <span className="text-slate-400">Full Name</span>
                      <span className="font-semibold text-white">{selectedDup.full_name}</span>
                    </div>
                    <div className="flex justify-between py-2 border-b border-white/10">
                      <span className="text-slate-400">Email</span>
                      <span className="text-slate-200">{selectedDup.email}</span>
                    </div>
                    <div className="flex justify-between py-2 border-b border-white/10">
                      <span className="text-slate-400">Phone</span>
                      <span className="text-slate-200">{selectedDup.phone}</span>
                    </div>
                    <div className="flex justify-between py-2">
                      <span className="text-slate-400">City</span>
                      <span className="text-slate-200">{selectedDup.city}</span>
                    </div>
                  </div>
                ) : (
                  <p className="text-xs text-slate-400">
                    Click any duplicate record in the list to inspect its fields.
                  </p>
                )}
              </div>
            </div>
          </section>
        </BorderGlow>

        {/* Terminal Execution Output with BorderGlow */}
        {logs && (
          <BorderGlow {...GLOW_PROPS} backgroundColor="#0A0C12">
            <section className="p-5">
              <div className="text-xs font-bold uppercase tracking-widest text-slate-400 mb-2">
                MapReduce Execution Stdout
              </div>
              <pre className="text-xs text-emerald-300 whitespace-pre-wrap leading-relaxed">
                {logs}
              </pre>
            </section>
          </BorderGlow>
        )}
      </div>
    </div>
  );
}

function KpiCard({ title, value, sub, icon }) {
  return (
    <BorderGlow {...GLOW_PROPS} borderRadius={18} glowRadius={28}>
      <div className="p-5 flex items-start justify-between">
        <div>
          <div className="text-xs font-medium text-slate-400">{title}</div>
          <div className="text-2xl font-extrabold text-white mt-1">{value}</div>
          <div className="text-[11px] text-slate-400 mt-1">{sub}</div>
        </div>
        <div className="p-2.5 rounded-xl bg-white/5 border border-white/10">{icon}</div>
      </div>
    </BorderGlow>
  );
}