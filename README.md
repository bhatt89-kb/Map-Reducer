# Duplicate Record Detection in Large Datasets Using MapReduce

A scalable Big Data entity-resolution and deduplication pipeline built using the **MapReduce** paradigm (compatible with both **Apache Hadoop Streaming** on HDFS/YARN and local multi-process execution). The system detects both **exact duplicates** and **fuzzy/noisy duplicates** (typos, case changes, phone formatting variations) in linear $O(N)$ time using **Multi-Key Blocking**.

---

## Architecture & Workflow

1. **Map Phase (`mapreduce/mapper.py`):**
   - Normalizes raw CSV fields (strips `+91-` / non-digits from phone numbers, lowercases text).
   - Emits two complementary blocking keys per record (`B1_{city}_{phone_last4}` and `B2_{city}_{name_prefix}_{last_initial}`) so records with typos in names or changes in phone numbers still co-locate on the same reducer.
2. **Combiner Phase (`mapreduce/combiner.py`):**
   - Collapses identical SHA-256 record signatures locally on each mapper node before network shuffle to minimize Shuffle & Sort I/O.
3. **Shuffle & Sort Phase:**
   - Groups all emitted records by composite blocking key and sorts keys lexicographically.
4. **Reduce Phase (`mapreduce/reducer.py`):**
   - Performs deterministic master assignment (`min(record_id)`), $O(1)$ SHA-256 exact hash matching, length-difference & `real_quick_ratio()` upper-bound pruning, and weighted fuzzy similarity scoring (`0.45 * phone + 0.40 * name_similarity + 0.15 * city >= 0.85`).
   - Emits native Hadoop Streaming `reporter:counter` metrics to `stderr`.

---

## Folder Structure

```text
Duplicate Record/
├── data/
│   ├── generate_dataset.py       # Synthetic Big Data generator (exact + fuzzy duplicates)
│   └── customers_large.csv       # Generated input dataset
├── mapreduce/
│   ├── mapper.py                 # Multi-key blocking Mapper
│   ├── combiner.py               # Local SHA-256 pre-shuffle Combiner
│   └── reducer.py                # Exact + Fuzzy Deduplication Reducer
├── scripts/
│   ├── run_local_mapreduce.py    # Parallel local MapReduce runner & cross-block consolidator
│   ├── run_hadoop.sh             # Production Hadoop HDFS + YARN Streaming job with Gzip compression
│   ├── benchmark.py              # Multi-scale performance benchmark (10k to 100k records)
│   └── plot_results.py           # Generates 300 DPI scalability and breakdown charts
├── tests/
│   └── test_deduplication.py     # Automated unit test suite
├── output/
│   ├── deduplicated_clean.csv    # Clean master records
│   ├── detected_duplicates.csv   # Duplicate audit log with similarity scores
│   ├── summary_report.txt        # Run metrics & Hadoop Streaming counters
│   ├── benchmark_results.csv     # Multi-scale execution timings & throughput
│   ├── scalability_comparison.png
│   └── deduplication_breakdown.png
├── requirements.txt
└── README.md