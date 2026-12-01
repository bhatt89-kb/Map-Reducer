import { Database, GitBranch, Hash, Sparkles, Cpu, FileSpreadsheet } from "lucide-react";

export default function Features20({ activeStage = 0, summary = {}, onRunQuick }) {
  const isStageDone = (stageId) =>
    activeStage > stageId || (activeStage === 0 && (summary.total_records || 0) > 0);

  return (
    <div className="rounded-2xl border border-white/15 bg-[#0C0E16]/80 backdrop-blur-xl overflow-hidden shadow-2xl">
      <div className="px-6 py-4 border-b border-white/10 flex flex-wrap items-center justify-between gap-2">
        <div>
          <span className="text-[11px] font-bold uppercase tracking-widest text-amber-300">
            Distributed Architecture
          </span>
          <h3 className="text-base font-bold text-white">
            MapReduce Entity Resolution Pipeline
          </h3>
        </div>
        <span className="text-xs text-slate-400">
          6-Stage Ruled Execution Matrix
        </span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 divide-y md:divide-y-0 border-white/10">
        <div className="p-5 border-b lg:border-r border-white/10 flex flex-col justify-between gap-4">
          <div className="space-y-1">
            <div className="flex items-center justify-between">
              <span className="inline-flex items-center gap-1.5 text-xs font-bold text-white">
                <GitBranch className="w-3.5 h-3.5 text-amber-300" />
                1. Multi-Key Blocking (B1/B2)
              </span>
              <StatusBadge active={activeStage === 1} done={isStageDone(1)} />
            </div>
            <p className="text-xs text-slate-400">
              Emits composite phonetic + prefix keys to avoid O(N²) comparisons.
            </p>
          </div>
          <div className="p-3 rounded-xl bg-black/50 border border-white/10 font-mono text-[11px] space-y-1.5">
            <div className="flex justify-between text-slate-300">
              <span className="text-amber-300">B1:</span>
              <span>KAP_DEL_9811</span>
            </div>
            <div className="flex justify-between text-slate-300">
              <span className="text-sky-300">B2:</span>
              <span>BHATT_1998_IN</span>
            </div>
          </div>
        </div>

        <div className="p-5 border-b lg:border-r border-white/10 flex flex-col justify-between gap-4">
          <div className="space-y-1">
            <div className="flex items-center justify-between">
              <span className="inline-flex items-center gap-1.5 text-xs font-bold text-white">
                <Database className="w-3.5 h-3.5 text-sky-300" />
                2. Shuffle & Sort Partitioner
              </span>
              <StatusBadge active={activeStage === 2} done={isStageDone(2)} />
            </div>
            <p className="text-xs text-slate-400">
              Groups candidate records by block key across reducer nodes.
            </p>
          </div>
          <div className="p-3 rounded-xl bg-black/50 border border-white/10 space-y-2">
            <div className="flex items-center justify-between text-[11px]">
              <span className="text-slate-400">Active Blocks</span>
              <span className="font-bold text-sky-300">
                {(summary.blocks_created || 0).toLocaleString()}
              </span>
            </div>
            <div className="w-full h-1.5 rounded-full bg-white/10 overflow-hidden">
              <div
                className="h-full bg-gradient-to-r from-amber-400 to-sky-400 transition-all duration-500"
                style={{ width: isStageDone(2) ? "100%" : activeStage === 2 ? "65%" : "15%" }}
              />
            </div>
          </div>
        </div>

        <div className="p-5 border-b border-white/10 flex flex-col justify-between gap-4">
          <div className="space-y-1">
            <div className="flex items-center justify-between">
              <span className="inline-flex items-center gap-1.5 text-xs font-bold text-white">
                <Hash className="w-3.5 h-3.5 text-emerald-400" />
                3. SHA-256 Exact Filter
              </span>
              <StatusBadge active={activeStage === 3} done={isStageDone(3)} />
            </div>
            <p className="text-xs text-slate-400">
              Canonicalizes fields and eliminates byte-identical duplicates in O(1).
            </p>
          </div>
          <div className="p-3 rounded-xl bg-black/50 border border-white/10 font-mono text-[11px] flex items-center justify-between">
            <span className="text-slate-400 truncate max-w-[140px]">9f86d081884c7d65...</span>
            <span className="px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-300 font-sans font-semibold">
              {(summary.exact_duplicates || 0).toLocaleString()} hits
            </span>
          </div>
        </div>

        <div className="p-5 border-b lg:border-b-0 lg:border-r border-white/10 flex flex-col justify-between gap-4">
          <div className="space-y-1">
            <div className="flex items-center justify-between">
              <span className="inline-flex items-center gap-1.5 text-xs font-bold text-white">
                <Sparkles className="w-3.5 h-3.5 text-purple-300" />
                4. Fuzzy Similarity Scoring
              </span>
              <span className="text-[11px] font-semibold text-purple-300">Threshold 0.85</span>
            </div>
            <p className="text-xs text-slate-400">
              Catches typos, transpositions, and nickname variants inside each block.
            </p>
          </div>
          <div className="p-3 rounded-xl bg-black/50 border border-white/10 space-y-1.5 text-[11px]">
            <div className="flex justify-between">
              <span className="text-slate-300">Kapil Bhatt ↔ Kapil Bhat</span>
              <span className="font-bold text-purple-300">94.2%</span>
            </div>
            <div className="flex justify-between text-slate-400">
              <span>Detected Fuzzy Dups</span>
              <span className="text-white font-semibold">
                {(summary.fuzzy_duplicates || 0).toLocaleString()}
              </span>
            </div>
          </div>
        </div>

        <div className="p-5 border-b md:border-b-0 lg:border-r border-white/10 flex flex-col justify-between gap-4">
          <div className="space-y-1">
            <div className="flex items-center justify-between">
              <span className="inline-flex items-center gap-1.5 text-xs font-bold text-white">
                <Cpu className="w-3.5 h-3.5 text-amber-300" />
                5. Hadoop Streaming Ready
              </span>
              <span className="text-[11px] text-slate-400">{summary.execution_time || 0}s</span>
            </div>
            <p className="text-xs text-slate-400">
              Stateless stdin/stdout mapper & reducer scripts compatible with HDFS.
            </p>
          </div>
          <div className="p-3 rounded-xl bg-black/50 border border-white/10 flex items-center justify-between text-[11px]">
            <span className="text-slate-300">Quick Benchmark</span>
            <button
              type="button"
              onClick={() => onRunQuick?.(10000)}
              className="px-2.5 py-1 rounded-lg bg-amber-400/20 hover:bg-amber-400/30 text-amber-200 font-semibold transition cursor-pointer"
            >
              Run 10k Test
            </button>
          </div>
        </div>

        <div className="p-5 flex flex-col justify-between gap-4">
          <div className="space-y-1">
            <div className="flex items-center justify-between">
              <span className="inline-flex items-center gap-1.5 text-xs font-bold text-white">
                <FileSpreadsheet className="w-3.5 h-3.5 text-emerald-400" />
                6. Canonical Master Output
              </span>
              <span className="text-[11px] font-semibold text-emerald-300">CSV / Audit</span>
            </div>
            <p className="text-xs text-slate-400">
              Outputs clean master entities alongside a traceable duplicate lineage log.
            </p>
          </div>
          <div className="p-3 rounded-xl bg-black/50 border border-white/10 flex items-center justify-between text-[11px]">
            <span className="text-slate-400">Clean Retention</span>
            <span className="font-bold text-emerald-300">
              {(summary.unique_records || 0).toLocaleString()} records
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}

function StatusBadge({ active, done }) {
  if (active) {
    return (
      <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-400/20 text-amber-200 border border-amber-400/40 animate-pulse">
        RUNNING
      </span>
    );
  }
  if (done) {
    return (
      <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">
        DONE
      </span>
    );
  }
  return (
    <span className="px-2 py-0.5 rounded-full text-[10px] font-semibold bg-white/5 text-slate-400">
      READY
    </span>
  );
}
