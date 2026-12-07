# Category I — Human Determined Committee Q&A

> **Scope of This File:** Contains **strictly real committee questions asked by human reviewers**, keeping human-determined examination questions cleanly separated from our slide-by-slide self-reviewed defense audit ([`02_OPENING_AND_SYNTHESIS_SELF_QA.md`](./02_OPENING_AND_SYNTHESIS_SELF_QA.md), [`02a_GPUSIM_DEFENSE_QA.md`](./02a_GPUSIM_DEFENSE_QA.md), [`02b_TABRD_DEFENSE_QA.md`](./02b_TABRD_DEFENSE_QA.md), [`02c_VITABETA_DEFENSE_QA.md`](./02c_VITABETA_DEFENSE_QA.md)) and foundational concept drills ([`03_BASIC_CONCEPTS_QA.md`](./03_BASIC_CONCEPTS_QA.md)).
> **Format:** Self-Explanatory Audit Table + Full `60–120s` Stage-Ready Verbal Answer + First-Principles Whiteboard Backup Proofs.

---

## DQ-1 (`Q1` · `GPUsim` · Ch. 5 · Slides 30–34 & 37): Fairness of `Whole-Line 128B`, `Flat-32B`, `HRD`, `Warp-Tick`, and Individual Cacheline Simulations vs. `Sectored HOTL`

### 1. Committee Question

> *"In the GPUsim locality accuracy comparison where we compare whole-line, warp-tick and Sectored HOTL or MRC error, how does it count fair if we use flat 128B for whole-line? Shouldn't we also change the corresponding cacheline sizes and run individual simulations for each using the above two baselines? How does this comparison make sense and how is it fair?"*

- **Slide, Dissertation & Simulator Code Anchors:**
  - **Defense Deck ([`../final_defense_slides.pdf`](../final_defense_slides.pdf)):** `PDF Pages 31–35` (`Slides 30–34 / 101`: coupled tag-sector theory, 6-bundle worked trace, and 21-size corpus MRCs) and `PDF Page 38` (`Slide 37 / 101`: `625`-workload online MRC clock & coupling ablation).
  - **Dissertation & ISCA Manuscript:** Thesis Chapter 5, `§5.2.4` & `§5.5–§5.8` (`Theorems 5.5.1–5.5.3`, `Tables 5.5–5.6`, [`gpu-simulator.tex`](../../../thesis/manuscript/chapters/gpu-simulator.tex#L429-L762)); ISCA submission `§5` (`Algorithm 3`, `Table 4`), `§6` (`Table 6`), and `§7` (`Tables 7 & 8`).
  - **Simulator Source & Datasets:** [`locality_mrc.rs`](../../../unified_gpu_simulator/sim/sm/src/metrics/locality_mrc.rs) (`HOTL_INTERVAL_HISTOGRAM_BINS = 80` at line `85`; `LOCALITY_MRC_CAPACITY_LINES` at lines `148–151`; `observe_hotl` / `flush_hotl` at lines `538–656`; exact Fenwick `observe` at lines `658–938`; `hotl_interval_bin` / `hotl_miss_count` at lines `1588–1675`) and `sm{86,120}_{warptick,coalesced}_mrc_report.json`.

---

### 2. Self-Explanatory Audit Table (Complete 8-Row Fairness & Trade-Off Comparison)

| Method / Baseline Variant | Line Span & Tag Count | Sector Valid State | Logical Clock | Passes for `21` Sizes (`× G` Geometries) | Worked 6-Bundle Trace Error (`c = 2`, Exact `91.7%`) | `625`-Workload `128B` Line MAE (`SM86` / `SM120`) | `625`-Workload `32B` Sector MAE (`SM86` / `SM120`) | Fairness Verdict & Primary Physical / Mathematical Mechanism |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **`Whole-Line 128B`** (Unsectored `B = 128B`) | `128B` line (`c` tags — exact) | Implicit `v = 1111` (biased) | Volume $V_t$ | `1` (`HOTL`) or `21` (sim) | **`-41.7 pp`** (`50.0%`, `6/12`) | `0.84` / `0.79 pp` *(for `128B` target)* | Biased (`v = 1111` false hits) | Fabricates hits on unfetched `32B` sibling sectors (`<A_0, B_0, C_0, A_0, A_1>`). |
| **`Flat-Sector 32B` (Equal Bytes `C`)** | `32B` line (`4c` tags — **`4×` inflated**) | `1` bit per `32B`-line tag | `32B` Volume | `1` (`HOTL`) or `21` (sim) | **`-25.0 pp`** (`66.7%`, `8/12`) | N/A (`32B` blocks) | Biased (both signs at same `C`) | Misses `128B` line-tag starvation (`<A_0, B_0, C_0, A_0>`) *and* misses sibling MRU refresh (`<A_0, B_{0..3}, A_1, C_{0..3}, A_0>`). |
| **`Flat-Sector 32B` (Equal Tags `c`)** | `32B` line (`c` tags — **`C/4` bytes**) | `1` bit per `32B`-line tag | `32B` Volume | `1` (`HOTL`) or `21` (sim) | Fails dense warps | N/A (`32B` blocks) | Biased (`4×` byte loss) | Self-evicts contiguous `128B` coalesced warps (`<A_0, A_1, A_2, A_3, A_0>` misses at `c = 2`). |
| **`Separate Multi-Line Runs / HRD`** (`32B` + `64B` + `128B`) | Separate `4c`, `2c`, `c` stacks | Uncoupled across runs | Volume | `3` trees or `63` sims | Fails Type II refill | Exact on `128B` marginal | Violates Theorem 5.5.1 | On `<A_0, B_0, C_0, A_2, A_0>` (`c = 2`), `RD_128B = 0 < 2`, `RD_64B = 3 < 4`, `RD_32B = 3 < 8` all say HIT; hardware MISSES. |
| **`Naive Warp-Tick`** (`Δt = 1`: coupled on trace; `sm*_warptick` on corpus) | `128B` line (`c` tags) | Coupled `4×32B` (trace) / uncoupled (`sm*_warptick`) | **Warp Tick `Δt = 1`** | `1` (`+1.6%` overhead) | **`-25.0 pp`** (`66.7%`, `8/12`) | **`15.65` / `19.56 pp`** *(matched `128B`!)* | **`16.72` / `18.17 pp`** (`12`-pt L1/L2) | Violates $fp(1)=1$ when $b_r > 1$; shrinking block size to `32B` *raises* $b_r$ (`1 -> 4..32`) and worsens error. |
| **`Sectored HOTL` — Ours** (`V_t = Σ b_r`, `sm*_coalesced`) | **`128B` line (`c` tags)** | **`4 × 32B` coupled (`[v_prev \| rt_max]`)** | **Coalesced Volume $V_t$** | **`1` pass** (`+1.6–2.1%` / geom.; `~6%` for `G = 3`) | **`0.0 pp`** (`91.7%` cut; `-3.0 pp` / `88.7%` interp.) | **`0.84` / `0.79 pp`** (`0.40` / `0.74 pp` curve) | **`0.44` / `0.41 pp`** (`0.34` / `0.42 pp` curve) | **Matches `128B`/`32B` LRU within `0.30–0.40 pp` coalescing band in `< 2 s` (`12` threads).** |
| **`Exact Sectored LRU Oracle`** (Mattson / Fenwick) | `128B` line (`c` tags) | `4 × 32B` coupled (`[Option<u64>; 4]`) | Exact stack order | `1` pass / geom. (`10×–20×` slower) | `0.0 pp` (Ground truth) | `0.00 pp` (Ground truth) | `0.00 pp` (`±0.30–0.40 pp` Thm. 5.5.2) | Offline validation oracle (`+1.5–3.1 h`); `500×+` too slow for always-on online profiling. |
| **`Individual Sectored Cache Sims`** (`sim_mem` / Fixed-`C`) | `128B` line (`c` tags) + set hash + `.EF` | `4 × 32B` + MSHR + write-validate | Cycle / Next-event | **`21 × G` passes** (`21×–63×` replay cost) | `0.0 pp` | `0.00 pp` (per point) | `6.07%` / `1.70%` vs. silicon `NCU` L1 | `36 min–2+ h` for full sweep; used *after* `Sectored HOTL` selects top `1–2` `(C, B_tag, B_sec)` points. |

---

### 3. Verbal Stage Answer (`60–120s` Spoken Window)

That fairness question goes right to the physical structure of modern GPU caches. From `Volta` through `Blackwell`, NVIDIA `L1TEX` and `L2` caches are neither flat `128B` caches nor flat `32B` caches: hardware allocates and evicts shared `128B`-line tags ($c = C / 128\text{B}$) to cut tag SRAM area fourfold, while demand-fetching `4 × 32B` sectors with zero sibling over-fetch.

Changing an unsectored baseline's block size cannot represent that coupled state. Unsectored `128B` lines assume all four sectors are valid (`v = 1111`), fabricating sibling hits for a `-41.7` percentage-point error on our worked trace. Equal-byte `Flat-32B` (`4c` tags) silently quadruples tag capacity, missing `128B` line-tag starvation (`-25.0` points) and sibling MRU refresh, whereas equal-tag `Flat-32B` (`C/4` bytes) loses fourfold byte capacity and self-evicts contiguous coalesced warps. Even running `32B`, `64B`, and `128B` `HRD` stacks together violates Theorem 5.5.1 on `<A_0, B_0, C_0, A_2, A_0>` at `c = 2`: all three marginal distances predict a hit after `C_0` evicts tag `A` and `A_2` reloads only sector `2`, yet hardware misses on `A_0`.

`Warp-Tick` (`Δt = 1`) is not failing from a block-size mismatch either. On strictly matched flat `128B` lines across all `625` workloads with zero sectoring, `Warp-Tick` still errs by `15.65` to `19.56` points versus `0.84` and `0.79` for ours, and loses `25.0` points on the coupled worked trace. Shrinking blocks to `32B` raises warp burst multiplicity $b_r$ from `1` to `4..32`, further breaking `HOTL` unit slope $fp(1) = 1$.

Running `21` individual sectored cache simulations gives `0.00` offline error at `21×` replay cost, whereas one-pass `Sectored HOTL` achieves `0.34–0.44` points—inside Theorem 5.5.2's `0.30–0.40` point intra-warp coalescing band—at `+2%` overhead (`< 2 s` on `12` threads). For unbuilt `(B_tag, B_sec)` sweeps, three parallel `(1 + S)`-integer shadow tables cost `~6%` in a single replay to screen `63` configurations before cycle-level `GPUsim` timing on the top `1–2` Pareto candidates.

---

### 4. Concise First-Principles Whiteboard Backup Notes

1. **Exact Coupled Bottleneck Theorem (Theorem 5.5.1):** Under `c = C / 128B` LRU tags and demand `32B` sector fill without sibling prefetch, sector $(\ell, s)$ hits at $\tau_p = \tau$ after prior touch $\tau_0$ and intermediate sibling touches $\tau_1, \dots, \tau_{p-1}$ iff parent tag $\ell$ survived every sub-interval:
   $$rd_{\mathrm{sec}}(\ell, s, \tau) \;=\; \max_{1 \le k \le p}\, rd_{\mathrm{line}}(\ell, \tau_k) \;<\; c.$$
   Verified with **zero violations** across `625` workloads (`23,950` launches, `49.9M` sector references).
2. **Three Strictly Matched Controls Ruling Out Straw-Manning:**
   - *Control A (`HOTLLine`, pure `128B` lines, zero sectoring, `23,950` launches):* `Warp-Tick` `15.65 / 19.56 pp` $\to$ `Ours` **`0.84 / 0.79 pp`** (`SM86` / `SM120`).
   - *Control B (Worked 6-bundle trace, identical coupled 5-integer sector state, swapping only $V_t \to \Delta t = 1$):* `Warp-Tick` **`-25.0 pp`** (`8/12 = 66.7%`) $\to$ `Ours` **`0.0 pp`** (`11/12 = 91.7%` integer cut; `-3.0 pp` / `88.7%` interpolated).
   - *Control C (`HOTLSector`, coupled `128B`/`32B` across `625` workloads):* `16.72 / 18.17 pp` $\to$ **`0.44 / 0.41 pp`** (`12`-pt L1/L2 per-launch MAE; **`0.34 / 0.42 pp`** `21`-pt corpus curve MAE).
3. **Why `Slide 33` (`-25.0 pp` raw gap under-prediction) and `Slide 34` (`+16–20 pp` `HOTL` knee shift over-prediction) Flip Sign Under `Δt = 1` (Theorem 5.5.3):** Direct gap thresholding ($\Delta t_{\mathrm{gap}} \ge c$) compresses $V_6 = 9 \to 6$ ticks and under-predicts misses, whereas `HOTL` footprint inversion with $fp_{\mathrm{tick}}(1) = \bar{b}^{(B)} > 1$ steepens $\Delta fp$ and shifts predicted working-set knees rightward by `4×–8×`.
