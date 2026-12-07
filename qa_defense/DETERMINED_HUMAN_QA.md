# PhD Oral Defense — Determined Human Committee Q&A (Living Reference)

> **Purpose:** Living defense reference for probing, multi-part questions from human committee members and domain specialists. Each entry pairs:
> 1. **60-Second Podium Answer** — direct, conversational spoken response (~155 words, ~58 seconds) that validates the examiner's premise and resolves the question cleanly on stage.
> 2. **First-Principles Whiteboard Deep Dive** — mathematical proofs, minimal trace counterexamples, code-verified benchmark controls, and candid scope boundaries cross-checked against the dissertation ([`gpu-simulator.tex`](../../../thesis/manuscript/chapters/gpu-simulator.tex)), defense slides ([`final_defense_slides.pdf`](../final_defense_slides.pdf)), and Rust simulator source ([`locality_mrc.rs`](../../../unified_gpu_simulator/sim/sm/src/metrics/locality_mrc.rs)).

---

## Table of Contents

1. [**Q1 (GPUsim · Ch. 5 · Slides 30–34 & 37):** Why is comparing `Sectored HOTL` against `Whole-Line 128B` and `Warp-Tick` fair? Why not change baseline cacheline sizes (`32B`, `64B`, `128B`) and run individual simulations for each?](#q1-fairness-of-whole-line-128b-warp-tick-and-individual-cacheline-size-simulations-in-gpusim-locality-evaluation)

---

## Q1. Fairness of `Whole-Line 128B`, `Warp-Tick`, and Individual Cacheline-Size Simulations in `GPUsim` Locality Evaluation

### 1. Verbatim Committee Question

> *"In the GPUsim locality accuracy comparison where we compare whole-line, warp-tick and Sectored HOTL or MRC error, how does it count fair if we use flat 128B for whole-line? Shouldn't we also change the corresponding cacheline sizes and run individual simulations for each using the above two baselines? How does this comparison make sense and how is it fair?"*

- **Slide, Manuscript & Code Anchors:**
  - **Defense Deck ([`final_defense_slides.pdf`](../final_defense_slides.pdf)):** `PDF Pages 31–35` (`Slides 30–34 / 101`: coupled tag-sector theory, 6-bundle worked trace, and 21-size corpus MRCs) and `PDF Page 38` (`Slide 37 / 101`: `625`-workload online MRC clock & coupling ablation).
  - **Dissertation & ISCA Paper:** Thesis Chapter 5, `§5.2.4` & `§5.5–§5.8` (`Theorems 5.5.1–5.5.3`, `Tables 5.5–5.6`, [`gpu-simulator.tex`](../../../thesis/manuscript/chapters/gpu-simulator.tex#L429-L762)); ISCA paper `§5` (`Algorithm 3`, `Table 4`, [`05_sectored_cache.tex`](../../../gpu_simulator_arxiv/sections/05_sectored_cache.tex)), `§6` (`Table 6`, [`06_methodology.tex`](../../../gpu_simulator_arxiv/sections/06_methodology.tex)), and `§7` (`Tables 7 & 8`, [`07_evaluation.tex`](../../../gpu_simulator_arxiv/sections/07_evaluation.tex)).
  - **Simulator Code & Empirical Datasets:** [`unified_gpu_simulator/sim/sm/src/metrics/locality_mrc.rs`](../../../unified_gpu_simulator/sim/sm/src/metrics/locality_mrc.rs) (`HOTL_INTERVAL_HISTOGRAM_BINS` at line `85`; `LOCALITY_MRC_CAPACITY_LINES` at lines `148–151`; `observe_hotl` / `flush_hotl` at lines `538–656`; exact Fenwick `observe` at lines `658–938`; `hotl_interval_bin` / `hotl_miss_count` at lines `1588–1675`), [`sm86_warptick_mrc_report.json`](../../../gpu_simulator_arxiv/data/sm86_warptick_mrc_report.json), [`sm86_coalesced_mrc_report.json`](../../../gpu_simulator_arxiv/data/sm86_coalesced_mrc_report.json), [`sm120_warptick_mrc_report.json`](../../../gpu_simulator_arxiv/data/sm120_warptick_mrc_report.json), and [`sm120_coalesced_mrc_report.json`](../../../gpu_simulator_arxiv/data/sm120_coalesced_mrc_report.json).

---

### 2. 60-Second Podium Answer (Direct, Conversational, Zero Defensiveness)

> "That is an important fairness check, and your intuition would hold if GPU caches had a single flat block size or if our `Warp-Tick` error came from a `128B`-versus-`32B` mismatch. Three facts make our comparison strictly apples-to-apples.
>
> First, on pure `128B` line curves across all `625` workloads—where ground truth, `Warp-Tick`, and our method all evaluate flat `128B` lines with zero sectoring involved—`Warp-Tick` still errs by `15.65` to `19.56` percentage points versus `0.84` and `0.79` for ours, and shrinking blocks to `32B` worsens its SIMD burst compression. On the worked trace, holding coupled sectored tracking fixed and swapping only the clock to `Warp-Tick` still loses `25` points.
>
> Second, we *do* test changing unsectored lines to `32B` and running `32B` and `128B` together (`HRD`). Every unsectored line size still fails by `25` to `42` points because GPU hardware couples `128B`-line tag eviction with `32B` sector fetches.
>
> Third, `21` individual sectored cache simulations give `0.00` error—our offline ground truth—but require `21` passes, whereas `Sectored HOTL` gets `0.34–0.44` points in one pass at `2%` overhead."

---

### 3. Deep Dive Part I — Why Physical GPU Caches Are Neither Flat `128B` Nor Flat `32B` (Shared `128B`-Line Tag × `4 × 32B` Sector Asymmetry)

#### Hardware Reality (`Volta` `SM70` through `Blackwell` `SM120`)
Every modern NVIDIA GPU `L1TEX` cache and `L2` (`LTS`) slice decouples **tag-allocation line span** ($B_{\mathrm{tag}} = 128\text{ B}$) from **data-transfer and validity granularity** ($B_{\mathrm{sec}} = 32\text{ B}$, sector fan-out $S = B_{\mathrm{tag}} / B_{\mathrm{sec}} = 4$):

1. **Shared `128B`-Line Tags ($c = C / 128\text{ B}$ ways for byte capacity $C$):** One compact 47-bit line tag, LRU replacement entry, and MSHR tracker span a `128B` cache line. Relative to a flat `32B`-line cache of the same capacity $C$, `128B`-line tagging reduces tag SRAM area, associative comparator power, and MSHR CAM width by **`4×`**, while resolving a contiguous 32-lane `FP32` warp (`32 × 4B = 128B`) in one tag lookup.
2. **`4 × 32B` Sector Valid Bits ($v_\ell \in \{0,1\}^4$ per line tag):** Each shared `128B`-line tag governs four independent `32B` valid/dirty bits matching one L1-to-L2 crossbar flit and one `GDDR6X`/`GDDR7` burst atom (`32B`). On divergent or strided warps, demand-fetching only requested `32B` sectors incurs **zero sibling over-fetch** and supports zero-RFO partial-sector write-validate. (`Fermi` `SM20` used unsectored `128B` L1 lines; `4×` over-fetch thrashing on non-unit strides was severe enough that `Kepler` `SM35` disabled default global L1 caching until `Maxwell`/`Volta` adopted sectored `128B` lines with `4 × 32B` sectors per shared tag.)

#### Ground-Truth Definition (`Exact Sectored LRU Stack`) & Baseline Role Separation
To isolate locality-model error from proprietary set-index hashing, our reference oracle in [`locality_mrc.rs`](../../../unified_gpu_simulator/sim/sm/src/metrics/locality_mrc.rs#L658-L938) (`LocalityMrcOriginStream::observe`) maintains an exact Fenwick-tree Mattson stack over `128B`-line tags ($c = C / 128\text{ B}$) paired with a 4-bit valid mask $v_\ell \in \{0,1\}^4$ per tag:
- **Demand sector fill (zero sibling over-fetch):** Requesting sector $(\ell, s)$ sets $v_{\ell, s} \leftarrow 1$ while leaving unrequested siblings $v_{\ell, s'}$ ($s' \ne s$) unchanged.
- **Coupled MRU tag refresh:** Requesting *any* sector of $\ell$ promotes parent tag $\ell$ to MRU (`depth = 0`) for *all* valid sectors of $\ell$.
- **Coupled tag eviction:** Once $c$ distinct `128B`-line tags intervene before $\ell$ is accessed again ($rd_{\mathrm{line}}(\ell) \ge c$), $\ell$ falls past capacity $c$ and **all four sector bits clear simultaneously** ($v_\ell \leftarrow \texttt{0000}$). Misses decompose into **Type I tag-invalid misses** ($rd_{\mathrm{line}} \ge c$) and **Type II tag-resident sector-fill misses** ($rd_{\mathrm{line}} < c$, tag resident with $v_{\ell,s} = 0$).

Each baseline in the slides and paper isolates one specific modeling failure without straw-manning:
- **`Whole-Line 128B`, `Flat-Sector 32B`, and `HRD` (`PDF Pages 31, 33–34`; `05_sectored_cache.tex` `§5.2`):** Evaluated in the theoretical formulation and 6-bundle (`12`-sector) worked trace to demonstrate why *no* unsectored line size—and *no* tuple of separate unsectored line-size runs—captures coupled `128B`/`32B` eviction and validity.
- **`Naive Warp-Tick (\Delta t = 1)` (`PDF Pages 33–35 & 38`; `07_evaluation.tex` `Tables 7 & 8`):** Evaluated both on the **6-bundle worked trace** (`PDF Pages 33–34`, where coupled `128B`/`32B` sector tracking is held identical and *only* $V_t \to \Delta t = 1$ changes, yielding `-25.0 pp` error) and across the **`625`-workload (`23,950`-launch) corpus** (`PDF Pages 35 & 38`), including a matched pure **`128B` Line MRC** control where zero sectoring exists at all (`15.65 -> 0.84 pp` `SM86`, `19.56 -> 0.79 pp` `SM120`).

---

### 4. Deep Dive Part II — What Happens When We DO Change the Baseline Cacheline Size (`32B`, `64B`, `128B`) or Run Separate Multi-Line-Size Simulations (`HRD`)?

**Mathematical Theorem (Exact Sectored Bottleneck Survival — Dissertation Theorem 5.5.1).** *Let $\tau_0 < \tau_1 < \dots < \tau_p = \tau$ be all consecutive accesses to parent `128B` line $\ell$ from the most recent prior request to sector $(\ell, s)$ at $\tau_0$ to the current request to $(\ell, s)$ at $\tau_p = \tau$, where intermediate touches $\tau_1, \dots, \tau_{p-1}$ access only sibling sectors $(\ell, s')$ with $s' \ne s$. Under LRU tag replacement with $c = (C / 128\text{ B})$ line tags and demand sector fetch without sibling prefetch, $(\ell, s)$ hits at $\tau$ if and only if parent tag $\ell$ survived every intermediate sub-interval:*
$$rd_{\mathrm{sec}}(\ell, s, \tau) \;=\; \max_{1 \le k \le p}\, rd_{\mathrm{line}}(\ell, \tau_k) \;<\; c.$$
*(Empirical verification: holds with **zero violations** across all `625` workloads, `23,950` kernel launches, and `49.9M` global sector references in [`sm86_coalesced_mrc_report.json`](../../../gpu_simulator_arxiv/data/sm86_coalesced_mrc_report.json) and [`sm120_coalesced_mrc_report.json`](../../../gpu_simulator_arxiv/data/sm120_coalesced_mrc_report.json).)*

Following the committee's prompt, we now evaluate **every candidate unsectored baseline line size** (`128B`, `32B` at equal byte capacity, `32B` at equal tag count, and `64B`) plus **simultaneous multi-line-size simulation (`HRD`)**. Every one violates Theorem 5.5.1 on minimal traces:

#### Case II.A — Unsectored `B = 128B` (`Whole-Line 128B`: `c = (C / 128B)` line tags, implicit `v = 1111`)
- **Preserves:** Hardware tag count ($c$ tags) and sibling MRU tag refresh.
- **Exact Counterexample (False Hits on Unfetched Siblings):** Touching one `32B` sector marks all four sectors valid (`v = 1111`).
  - *5-access trace at $C = 256\text{ B}$ ($c = 2$ tags):* $\langle A_0, B_0, C_0, A_0, A_1 \rangle$. Step 3 (`C_0`) evicts `A`. Step 4 (`A_0`) misses and reloads `A` with $v_A = \texttt{1000}$. Step 5 (`A_1`) **misses on hardware** ($v_{A,1} = 0$), whereas `Whole-Line 128B` observes $rd_{128\text{B}}(A) = 0 < 2$ and predicts a **false HIT**.
  - *Worked 6-bundle (`12`-sector) trace (`PDF Pages 33–34`, $c = 2$):* Predicts `6 / 12 = 50.0%` misses vs. exact `11 / 12 = 91.7%` (**`-41.7 pp` error**, fabricating hits at bundles `r = 1..3, 6`).

#### Case II.B — Unsectored `B = 32B` at Equal Byte Capacity `C` (`Flat-Sector 32B`: `4c = C / 32B` independent `32B`-line tags)
Changing the unsectored baseline's block size to `32B` at equal byte capacity $C$ (`Flat-Sector 32B` on `PDF Pages 33–34`) matches the `32B` fetch unit, but silently gives the model **`4c` independent tags (`4×` more tags than hardware)** and **removes sibling MRU tag refresh**. At the *exact same byte capacity* $C = 256\text{ B}$ ($c = 2$ hardware `128B`-line tags vs. $4c = 8$ `Flat-32B` block tags), it errs in **both** directions:

1. **False Hits via `4×` Tag Inflation (Blind to Sector Fragmentation / Tag Starvation):**
   - *4-access strided trace at $C = 256\text{ B}$ ($c = 2$ vs. $4c = 8$):* $\langle A_0, B_0, C_0, A_0 \rangle$ (a strided warp touching one `32B` sector per `128B` line).
   - On sectored hardware ($c = 2$), `A_0`, `B_0`, `C_0` allocate three distinct `128B`-line tags (`A[1000]`, `B[1000]`, `C[1000]`). Although only `64B` (`25%`) of data SRAM holds valid bytes, **tag starvation** evicts `A` when `C_0` arrives ($rd_{\mathrm{line}}(A) = 2 \ge 2$). The reuse of `A_0` is a **hardware MISS**.
   - Under `Flat-32B` ($4c = 8$), `A_0` sits at depth $rd_{32\text{B}}(A_0) = 2 < 8$, yielding a **false HIT**.
   - *Worked 6-bundle trace (`PDF Pages 33–34`, $c = 2 \iff 4c = 8$):* Predicts `8 / 12 = 66.7%` misses vs. exact `11 / 12 = 91.7%` (**`-25.0 pp` error**, missing tag evictions at bundles `r = 4..6`).
2. **False Misses via Missing Sibling MRU Refresh (At the Same `C = 256B`):**
   - *11-sector trace at $C = 256\text{ B}$ ($c = 2$ vs. $4c = 8$):* $\langle A_0,\, B_0, B_1, B_2, B_3,\, A_1,\, C_0, C_1, C_2, C_3,\, A_0 \rangle$ (the sibling-refresh mechanism of bundle `r = 3` on `PDF Page 33`).
   - Between the two touches of `A_0`, **nine** distinct `32B` sectors (`B_0..B_3`, `A_1`, `C_0..C_3`) intervene, so `Flat-32B` ($rd_{32\text{B}}(A_0) = 9 \ge 8$) evicts `A_0` and predicts a **false MISS**.
   - On sectored hardware ($c = 2$), `B_0..B_3` share single tag `B`, sibling touch `A_1` promotes parent tag `A` back to MRU (`depth = 0`), and `C_0..C_3` share single tag `C` (evicting `B` while leaving `A[1100]` at `depth = 1 < 2`). Thus $rd_{\mathrm{sec}}(A, 0) = \max(1, 1) = 1 < 2$, and final `A_0` is a **hardware HIT**.

#### Case II.C — Unsectored `B = 32B` at Equal Tag Count `c` (`C' = c × 32B = C / 4` bytes)
Suppose we instead fix the tag count at $c$ (`32B` data per tag) to eliminate `4×` tag inflation:
- **Exact Counterexample (`4×` Byte Loss & Coalesced Self-Eviction):** Shrinking byte capacity to $C / 4$ breaks **dense coalesced `128B` warps**. At $c = 2$ (`256B` sectored cache vs. `64B` equal-tag `Flat-32B` cache), a single unit-stride 32-lane `FP32` warp reading `128B` line `A` ($\langle A_0, A_1, A_2, A_3 \rangle$) followed by $\langle A_0 \rangle$ packs all four sectors into **one** hardware line tag (`A[1111]`, leaving Way 1 free) and **HITS** ($rd_{\mathrm{sec}} = 0 < 2$). Equal-tag `Flat-32B` ($c = 2$ sectors) **self-evicts $A_0$ and $A_1$ while loading $A_2$ and $A_3$ of the same `128B` line** ($rd_{32\text{B}}(A_0) = 3 \ge 2$), predicting a **false MISS** on contiguous streaming/tiled accesses.

#### Case II.D — Unsectored Intermediate `B = 64B` (`2c` Equal-Byte Tags or `c` Equal-Tag Lines)
Choosing $B = 64\text{ B}$ incurs both defects simultaneously: every `32B` access implicitly validates its adjacent `32B` sector (`v = 11` false hits on `32B`-strided accesses), while either inflating tag count by `2×` at equal bytes ($2c$ tags, missing `128B` line-tag starvation) or halving byte capacity at equal tags ($c$ tags, self-evicting `128B` coalesced accesses).

#### Case II.E — Running Separate Individual Simulations at `32B`, `64B`, AND `128B` Simultaneously (`HRD`, Maeda et al., HPCA '17)
Now test the strongest multi-simulation baseline: **run separate unsectored trackers for `32B`, `64B`, and `128B` in parallel and combine their reuse distances at query time.** This is **Hierarchical Reuse Distance (`HRD`)** (Maeda et al., *HPCA '17*, proposed after flat RD exhibited `55%` mean miss-rate error on sectored caches).

**Exact Counterexample (Impossibility of Marginal Multi-Line-Size Combination).** Evaluate $C = 256\text{ B}$ ($c = 2$ hardware `128B`-line tags, $2c = 4$ `64B` half-lines, $4c = 8$ `32B` sectors) on the 5-access trace $\langle A_0,\, B_0,\, C_0,\, A_2,\, A_0 \rangle$:

| Step $\tau$ | Request | Physical Sectored Cache (`c = 2` line tags, `4 × 32B` valid) | Separate `128B` Run (`c = 2`) | Separate `64B` Run (`2c = 4`) | Separate `32B` Run (`4c = 8`) | Coupled `rd_sec` (Thm. 5.5.1) |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: |
| `1` | $A_0$ | Cold miss $\to$ MRU: `A[1000]` | $\infty$ | $\infty$ | $\infty$ | $\infty$ |
| `2` | $B_0$ | Cold miss $\to$ MRU: `B[1000]`, LRU: `A[1000]` | $\infty$ | $\infty$ | $\infty$ | $\infty$ |
| `3` | $C_0$ | Cold miss $\to$ **evicts `A` (`v_A <- 0000`)**; `C[1000], B[1000]` | `A` at depth `2 >= 2` | `A_{01}` at depth `2 < 4` | `A_0` at depth `2 < 8` | `A` reaches depth `2` |
| `4` | $A_2$ | Type I tag miss $\to$ reallocates `A` at MRU with **only $s_2$ (`A[0010]`, $v_{A,0}=0$)** | `2 >= 2` (Miss, `A` $\to$ MRU) | $\infty$ (`A_{23}` cold) | $\infty$ (`A_2` cold) | $\infty$ |
| `5` | **$A_0$** | **HARDWARE MISS** (Type II: tag `A` at MRU, **$v_{A,0} = 0$**) | **`0 < 2` (HIT)** | **`3 < 4` (HIT)** | **`3 < 8` (HIT)** | **`max(2, 0) = 2 >= 2` (MISS)** |

At Step 5 (`A_0`), **every separate line-size simulation (`128B`, `64B`, and `32B`) predicts HIT** ($\mathrm{RD}_{128\text{B}} = 0 < 2$, $\mathrm{RD}_{64\text{B}} = 3 < 4$, $\mathrm{RD}_{32\text{B}} = 3 < 8$), yet **physical GPU hardware MISSES**. Sector survival in a tag-coupled cache is **path-dependent (non-Markovian in instantaneous marginal distances)**: once sibling $A_2$ resets $\mathrm{RD}_{128\text{B}}(A)$ to `0` at Step 4, the endpoint tuple $(\mathrm{RD}_{32\text{B}}, \mathrm{RD}_{64\text{B}}, \mathrm{RD}_{128\text{B}}) = (3, 3, 0)$ has lost the fact that parent tag $A$ crossed depth $2 \ge c$ at Step 3 *before* $A_2$ arrived. Only Theorem 5.5.1's coupled path-maximum $rd_{\mathrm{sec}}(A, 0, \tau_5) = \max(2, 0) = 2 \ge 2$ is exact.

---

### 5. Deep Dive Part III — Why `Warp-Tick (\Delta t = 1)` Fails Across ALL Cacheline Sizes (Code Provenance & Three Matched Controls)

Next examine **`Naive Warp-Tick (\Delta t = 1)`** across our worked trace (`PDF Pages 33–34`) and `625`-workload evaluation (`PDF Pages 35 & 38`, ISCA `Tables 7 & 8`). Could `Warp-Tick`'s `15.65–19.56 pp` error be an artifact of `128B` vs. `32B` line-size mismatch?

#### Exact Code & Paper Provenance (`sm*_warptick` vs. `observe_hotl`)
In the Rust simulator history and ISCA `Table 8` (`tab:reconciliation-discoveries`), the baseline and calibrated locality trackers have transparent, exact provenance:
- **Baseline `sm*_warptick` ([`sm86_warptick_mrc_report.json`](../../../gpu_simulator_arxiv/data/sm86_warptick_mrc_report.json), [`sm120_warptick_mrc_report.json`](../../../gpu_simulator_arxiv/data/sm120_warptick_mrc_report.json), pre-M6 `ReuseWarpStream`, commit `a2bedd71`):** Advances logical time by one tick per warp instruction ($\Delta t = 1$), records uncoupled sector gaps (`volume - prev - 1`, without parent-tag bottleneck $\max(rd_{\mathrm{line}}, rd_{\mathrm{sec}})$), and counts direct `interval >= capacity` thresholds (including censored flush tails and without finite-boundary Ding–Denning footprint inversion; clipped at `100%` when plotted in `build_data_panels.py:201`).
- **`Sectored HOTL` — `Ours` (`sm*_coalesced`, commit `737d4b15`, [`locality_mrc.rs:538–656`](../../../unified_gpu_simulator/sim/sm/src/metrics/locality_mrc.rs#L538-L656) & [`1640–1675`](../../../unified_gpu_simulator/sim/sm/src/metrics/locality_mrc.rs#L1640-L1675)):** `LocalityMrcOriginStream::observe_hotl`, `flush_hotl`, and `hotl_miss_count` advance logical time by coalesced `128B` line volume $V_t = \sum_{r=1}^t b_r$, propagate parent line gaps into coupled sector bottleneck intervals (`hotl_sector_max_gap`), and apply finite-boundary binary-search Ding–Denning footprint inversion (implementing ISCA `Algorithm 3`'s constant-space `5 × 4B = 20 B/line` `[v_prev | rt_{max,0..3}]` + logarithmic histogram formulation via sparse `BTreeMap` maps and interior interval vectors in Rust). ISCA `Table 8` accordingly separates **Row 6 (*Coupled `32B` Sector Reuse*)** and **Row 7 (*Coalesced Volume Clock $V_t$*)**.

Together with the worked trace, this gives **three strictly matched controls** proving that neither sectoring mismatch nor block size rescues `Warp-Tick`:

| Controlled Comparison | Ground Truth | Baseline Configuration | `Ours` Configuration | Observed Error (`Baseline` $\to$ `Ours`) | What Is Isolated |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **Control A: Pure `128B Line` MRC (`HOTLLine`, `PDF Page 38` / ISCA `Table 8` Row 7)** | **Flat `128B` lines** (`23,950` launches) | **Flat `128B` lines** (`sm*_warptick`, $\Delta t = 1$) | **Flat `128B` lines** (`sm*_coalesced`, $V_t$) | `SM86`: `15.65` $\to$ **`0.84 pp`** (`18.6×`)<br>`SM120`: `19.56` $\to$ **`0.79 pp`** (`24.8×`) | **Zero sectoring exists in the metric**; isolates $\Delta t = 1$ vs. $V_t$ `HOTL` inversion on identical `128B` lines. |
| **Control B: Worked 6-Bundle Trace (`PDF Pages 33–34`, $c = 2$)** | **`128B`-line tag + `4×32B` sec** (`11/12 = 91.7%`) | **Identical coupled `128B`/`32B` state**, $\Delta t = 1$ | **Identical coupled `128B`/`32B` state**, $V_t$ | **`-25.0 pp`** (`8/12 = 66.7%`) $\to$ **`0.0 pp`** (`11/12 = 91.7%` cut; `-3.0 pp` / `88.7%` interp.) | **Holds coupled 5-integer sector state fixed**; swaps *only* logical clock $V_t \to \Delta t = 1$. |
| **Control C: Coupled `32B Sector` MRC (`HOTLSector`, `PDF Pages 35 & 38` / ISCA `Table 8` Row 6)** | **`128B`-line tag + `4×32B` sec** (`23,950` launches) | Uncoupled `32B` sector gaps, $\Delta t = 1$ (`sm*_warptick`) | Coupled `hotl_sector_max_gap` + $V_t$ `HOTL` (`sm*_coalesced`) | `SM86`: `16.72` $\to$ **`0.44 pp`** (`38.0×`)<br>`SM120`: `18.17` $\to$ **`0.41 pp`** (`44.3×`) | Full sectored GPU hierarchy accuracy (`1.02%`/`0.88%` line WAPE; `0.53%`/`0.45%` sector WAPE). |

*(Capacity-grid reconciliation across slides and code: [`LOCALITY_MRC_CAPACITY_LINES`](../../../unified_gpu_simulator/sim/sm/src/metrics/locality_mrc.rs#L148-L151) evaluates `27` non-zero capacities = the **`21` power-of-two sizes (`128B–128 MiB`)** plotted on `PDF Pages 35 & 38` plus **`6` intermediate hardware L1/L2 carveouts** at `28, 96, 112, 120 KiB` and `6, 96 MiB`. In `Tables 7 & 8` and `Slide 37`, `0.44 / 0.41 pp` sector and `0.84 / 0.79 pp` line are reference-weighted per-launch MAEs over the `12`-point online L1/L2 grid `128B–256 KiB`, whereas `0.34 / 0.42 pp` sector and `0.40 / 0.74 pp` line on `Slide 34`—labeled `"0.34 pp curve (0.44 pp/launch)"`—are corpus-aggregate curve MAEs across the full `128B–128 MiB` sweep, inside Theorem 5.5.2's `0.30 / 0.40 pp` intra-warp coalescing envelope.)*

#### Mathematical Proof: Why Shrinking Block Size Worsens `Warp-Tick` & Why Sign Flips Between `Slide 33` and `Slide 34` (Theorem 5.5.3)
Denning–Xiang `HOTL` conversion requires a **unit-reference clock** ($\Delta V = 1$ per block reference) so window footprint $fp(w)$ obeys the unit-slope identity $fp(1) = 1$, keeping finite-difference miss ratio $\mathrm{MR}(c) = fp(vt(c) + 1) - fp(vt(c)) \in [0, 1]$ at fill time $vt(c) = fp^{-1}(c)$. At block size $B$, warp instruction $r$ coalesces its `32` active SIMD lanes into $b_r^{(B)} \ge 1$ distinct blocks of size $B$:

1. **Why `Slide 33` (`-25.0 pp` under-prediction) and `Slide 34` (`+16–20 pp` over-prediction) err in opposite directions under $\Delta t = 1$:**
   - Under **direct gap thresholding** ($\Delta t_{\mathrm{gap}} \ge c$ without footprint inversion, `Slide 33` / `PDF Page 34`), collapsing $V_6 = 9 \to 6$ warp ticks shrinks reuse intervals below $c = 2$ ($\Delta t_{\mathrm{gap}} \le 1 < 2$ at bundles `r = 4..6`), **under-predicting** misses (`8/12 = 66.7%` vs. `91.7%`).
   - Conversely, under **`HOTL` footprint inversion** (or raw interval counts with uncensored flush tails on `Slide 34` / `PDF Page 35`), packing $\bar{b}^{(B)} > 1$ blocks into unit window $w = 1$ makes $fp_{\mathrm{tick}}(1) = \bar{b}^{(B)} > 1$, steepening $\Delta fp$ and shifting the predicted L1 working-set knee rightward by $\bar{b}^{(B)}\times$ (`4×–8×` on `SM86`/`SM120`, **over-predicting** misses and clamping capacities up to `8 KiB` at `100%` on `SM120`).
2. **Why shrinking cacheline size $B$ from `128B` to `64B` or `32B` makes `Warp-Tick` worse:** Every contiguous 32-lane `FP32` warp (`128B`) that touched $b_r^{(128\text{B})} = 1$ block per tick now touches **$b_r^{(64\text{B})} = 2$ blocks** at `64B` and **$b_r^{(32\text{B})} = 4$ blocks** at `32B` (and up to `32` blocks on strided warps). Smaller block sizes **increase** mean burst multiplicity $\bar{b}^{(B)}$, magnifying `Warp-Tick` clock distortion. Advancing time by coalesced volume $V_t^{(B)} = \sum_{r=1}^t b_r^{(B)}$ restores $fp(1) = 1$ at every block size $B$.

---

### 6. Deep Dive Part IV — Why Not Run Individual Cache Simulations for Each `(Capacity, Line/Sector Size)` Configuration? (DSE Cost & Candid Scope Concession)

Stepping back from baseline fairness to practical simulator design: *why compute analytical `Sectored HOTL` curves rather than running individual sectored cache simulations for every `(Capacity, Line Span, Sector Size)` point?*

#### 1. Fixed `(128B Line, 32B Sector)` Silicon (`Volta` through `Blackwell`): `1` Pass vs. `21–27` Passes
- **Individual Sectored Cache Simulations (`21` Power-of-Two / `27` Total Capacities) or Online Exact Fenwick Stack:**
  - *Accuracy:* `0.00 pp` relative to exact LRU stack distance—which **is** what our offline Fenwick-tree Mattson oracle (`LocalityMrcOriginStream::observe`) computes to validate `Sectored HOTL` (subject to the physical `0.30 pp` `SM86` / `0.40 pp` `SM120` intra-warp coalescer ordering band of Theorem 5.5.2 unless cycle-level bank/MSHR arbitration is modeled).
  - *Cost:* Running `21–27` separate cache simulations multiplies replay cost by **`21×–27×`** (`~36–46 min` on 12 threads; `~3.3–4.2 h` single-threaded), while an online exact `O(\log M)` Fenwick tree slows replay by **`10×–20×` (`+1.5–3.1 h`)** with `O(M)` tree memory.
- **Single-Pass Online `Sectored HOTL` (`Ours`):**
  - *Accuracy:* **`0.34–0.42 pp` corpus-curve sector MAE** (`0.44 / 0.41 pp` per-launch `12`-point L1/L2 MAE)—already at the noise floor of Theorem 5.5.2's `0.30–0.40 pp` intra-warp hardware coalescing band.
  - *Cost:* **One pass**, `O(1)` per sector access (`5 × 4B = 20 B` shadow entry per active `128B` line + [`HOTL_INTERVAL_HISTOGRAM_BINS = 80`](../../../unified_gpu_simulator/sim/sm/src/metrics/locality_mrc.rs#L85) reuse-interval bins in ISCA `Algorithm 3` and [`hotl_interval_bin`](../../../unified_gpu_simulator/sim/sm/src/metrics/locality_mrc.rs#L1588-L1599)—comprising `16` exact linear bins `0..15` plus the `64` logarithmic sub-bins `16..79` cited in `gpu-simulator.tex` `§5.5` / `Slide 30`), adding **`+1.6%` (`SM86`) to `+2.1%` (`SM120`)** overhead (`06_methodology.tex` `Table 6`): **`~11 s` single-threaded** (on `558.1 s` corpus replay) or **`< 2 s` on 12 threads** (on `101.9 s` corpus replay)—roughly **`500×–1,000×` cheaper** than multi-pass replay.

#### 2. Individual Unsectored `Whole-Line` or `Warp-Tick` Passes per Line Size
Running separate `Whole-Line` or `Warp-Tick` passes at `32B`, `64B`, and `128B` is strictly dominated: it costs `3×` to `63×` more runtime than single-pass `Sectored HOTL` while remaining `15.65–41.7 pp` inaccurate due to tag-sector decoupling mismatch (Part II) and SIMD burst-clock distortion (Part III).

#### 3. Candid Architectural Scope Concession — Multi-Geometry DSE for Unbuilt GPUs
There is one genuine architectural case where multiple geometries are required, and stating that boundary directly clarifies how `Sectored HOTL` is used in pre-silicon design space exploration:

> **Architectural Scope Concession (Sweeping Unbuilt `(B_tag, B_sec)` Line/Sector Geometries):** A single 5-integer shadow table `[v_prev | rt_{max,0..3}]` fixes one line-to-sector ratio $S = B_{\mathrm{tag}} / B_{\mathrm{sec}} = 128\text{ B} / 32\text{ B} = 4$. If an architect designing an *unbuilt* GPU wants to compare $G$ distinct line/sector geometries—say `(64B line, 32B sector)` ($S = 2$), `(128B line, 32B sector)` ($S = 4$), and `(256B line, 64B sector)` ($S = 4$) across `21` capacities (`63` total configurations)—one `(128B, 32B)` table cannot extrapolate across different $(B_{\mathrm{tag}}, B_{\mathrm{sec}})$ pairings.
>
> **Single-Pass Multi-Geometry Resolution:** Theorem 5.5.1 generalizes to any power-of-two $(B_{\mathrm{tag}}, B_{\mathrm{sec}})$ with fan-out $S = B_{\mathrm{tag}} / B_{\mathrm{sec}}$ via a $(1 + S)$-integer shadow state `[v_prev | rt_{max,0..S-1}]` (`12 B/line` for $S=2$, `20 B/line` for $S=4$, `36 B/line` for $S=8$) updated on its own coalesced $B_{\mathrm{tag}}$-volume clock $V_t^{(g)}$. Maintaining $G = 3$ shadow tables in parallel **inside a single simulator replay** costs $3 \times (\sim 2\%) \approx \mathbf{6\%}$ total overhead (`~6 s` on 12 threads across `625` workloads) to produce all `3 × 21 = 63` sectored MRCs at once—avoiding `63` separate simulator replays. Once `Sectored HOTL` narrows those `63` points to `1–2` Pareto-optimal `(C, B_tag, B_sec)` candidates, running full cycle-level `GPUsim` timing passes (`102 s` per pass on 12 threads) at those specific candidates captures non-LRU `.EF`/`.LU` eviction hints, 4-bit MSHR merges, write-validate, and IPC (`9.20%` `SM86`, `9.94%` `SM120`).

---

### 7. Summary Comparison Table (30-Second Fairness & Trade-Off Audit)

| Method / Baseline Variant | Line Span & Tag Count | Sector Valid State | Logical Clock | Passes for `21` Sizes (`× G` Geometries) | Worked 6-Bundle Trace Error (`c = 2`, Exact `91.7%`) | `625`-Workload `128B` Line MAE (`SM86` / `SM120`) | `625`-Workload `32B` Sector MAE (`SM86` / `SM120`) | Fairness Verdict & Primary Mechanism |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **`Whole-Line 128B`** (Unsectored `B = 128B`) | `128B` line (`c` tags — exact) | Implicit `v = 1111` (biased) | Volume $V_t$ | `1` (HOTL) or `21` (sim) | **`-41.7 pp`** (`50.0%`, `6/12`) | `0.84` / `0.79 pp` *(for `128B` target)* | Biased (`v = 1111` false hits) | Fabricates hits on unfetched `32B` sibling sectors (`<A_0, B_0, C_0, A_0, A_1>`). |
| **`Flat-Sector 32B` (Equal Bytes `C`)** | `32B` line (`4c` tags — **`4×` inflated**) | `1` bit per `32B`-line tag | `32B` Volume | `1` (HOTL) or `21` (sim) | **`-25.0 pp`** (`66.7%`, `8/12`) | N/A (`32B` blocks) | Biased (both signs at same `C`) | Misses `128B` line-tag starvation (`<A_0, B_0, C_0, A_0>`) *and* misses sibling MRU refresh (`<A_0, B_{0..3}, A_1, C_{0..3}, A_0>`). |
| **`Flat-Sector 32B` (Equal Tags `c`)** | `32B` line (`c` tags — **`C/4` bytes**) | `1` bit per `32B`-line tag | `32B` Volume | `1` (HOTL) or `21` (sim) | Fails dense warps | N/A (`32B` blocks) | Biased (`4×` byte loss) | Self-evicts contiguous `128B` coalesced warps (`<A_0, A_1, A_2, A_3, A_0>` misses at `c = 2`). |
| **`Separate Multi-Line Runs / HRD`** (`32B` + `64B` + `128B`) | Separate `4c`, `2c`, `c` stacks | Uncoupled across runs | Volume | `3` trees or `63` sims | Fails Type II refill | Exact on `128B` marginal | Violates Theorem 5.5.1 | On `<A_0, B_0, C_0, A_2, A_0>` (`c=2`), `RD_128B = 0 < 2`, `RD_64B = 3 < 4`, `RD_32B = 3 < 8` all say HIT; hardware MISSES. |
| **`Naive Warp-Tick`** (`\Delta t = 1`: coupled on trace; `sm*_warptick` on corpus) | `128B` line (`c` tags) | Coupled `4×32B` (trace) / uncoupled (`sm*_warptick`) | **Warp Tick `\Delta t = 1`** | `1` (`+1.6%` overhead) | **`-25.0 pp`** (`66.7%`, `8/12`) | **`15.65` / `19.56 pp`** *(matched `128B`!)* | **`16.72` / `18.17 pp`** (`12`-pt L1/L2) | Violates $fp(1)=1$ when $b_r > 1$; shrinking block size to `32B` *raises* $b_r$ (`1 -> 4..32`) and worsens error. |
| **`Sectored HOTL` — Ours** (`V_t = \sum b_r`, `sm*_coalesced`) | **`128B` line (`c` tags)** | **`4 × 32B` coupled (`[v_prev \| rt_max]`)** | **Coalesced Volume $V_t$** | **`1` pass** (`+1.6–2.1%` per geometry; `~6%` for `G=3`) | **`0.0 pp`** (`91.7%` cut; `-3.0 pp` / `88.7%` interp.) | **`0.84` / `0.79 pp`** (`0.40` / `0.74 pp` curve) | **`0.44` / `0.41 pp`** (`0.34` / `0.42 pp` curve) | **Matches `128B`/`32B` LRU within `0.30–0.40 pp` coalescing band in `< 2 s` (12 threads).** |
| **`Exact Sectored LRU Oracle`** (Mattson / Fenwick) | `128B` line (`c` tags) | `4 × 32B` coupled (`[Option<u64>; 4]`) | Exact stack order | `1` pass per geometry (`10×–20×` slower) | `0.0 pp` (Ground truth) | `0.00 pp` (Ground truth) | `0.00 pp` (`±0.30–0.40 pp` Thm. 5.5.2) | Offline validation oracle (`+1.5–3.1 h`); `500×+` too slow for always-on online profiling. |
| **`Individual Sectored Cache Sims`** (`sim_mem` / Fixed-`C`) | `128B` line (`c` tags) + set hash + `.EF` | `4 × 32B` + MSHR + write-validate | Cycle / Next-event | **`21 × G` passes** (`21×–63×` replay cost) | `0.0 pp` | `0.00 pp` (per point) | `6.07%` / `1.70%` vs. silicon `NCU` L1 | `36 min–2+ h` for full sweep; used *after* `Sectored HOTL` selects top `1–2` `(C, B_tag, B_sec)` points. |
