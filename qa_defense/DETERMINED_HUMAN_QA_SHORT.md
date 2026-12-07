# PhD Oral Defense — Determined Human Committee Q&A (Short Spoken Version)

> **Podium Budget (`<= 120s` Hard Cap):** Every answer in this standalone file is strictly budgeted to **at most `120 seconds`** of natural `1X` defense speech (`en-US-AndrewMultilingualNeural`, `+0%`), containing only stage-ready spoken responses.
> **Full Whiteboard Companion:** See [`DETERMINED_HUMAN_QA.md`](./DETERMINED_HUMAN_QA.md) for first-principles theorems, minimal trace counterexamples, summary tables, and simulator source anchors.

## Q1. Fairness of `Whole-Line 128B`, `Warp-Tick`, and Individual Cacheline-Size Simulations in `GPUsim` Locality Evaluation

**Committee Question:**
> *"In the GPUsim locality accuracy comparison where we compare whole-line, warp-tick and Sectored HOTL or MRC error, how does it count fair if we use flat 128B for whole-line? Shouldn't we also change the corresponding cacheline sizes and run individual simulations for each using the above two baselines? How does this comparison make sense and how is it fair?"*

**Answer (`189 words · 115.0s verified 1X spoken <= 120s`):**

That fairness check is sharp, and holds only for one flat block size. From `Volta` through `Blackwell`, NVIDIA `L1` and `L2` caches instead allocate and evict `128B`-line tags (`c=C/128B`) while demand-fetching `4×32B` sectors with zero sibling over-fetch.

Every unsectored line size fails. Flat `128B` (`v=1111`) fabricates sibling hits (`-41.7` points on our worked trace). Equal-byte `Flat-32B` (`4c` tags) quadruples tags, missing `128B` line-tag starvation (`-25.0` points) and sibling MRU refresh, while `c`-tag `Flat-32B` (`C/4` bytes) self-evicts coalesced warps. Simultaneous `32B`, `64B`, and `128B` `HRD` also predicts a hit after intermediate tag eviction before sibling refill, where hardware misses without our coupled tag-gap maximum.

`Warp-Tick` fails on matched `128B` lines too. Across `625` workloads with zero sectoring, `Warp-Tick` errs by `15.65–19.56` points versus `0.84` and `0.79` for ours (`-25.0` points on our coupled trace), and shrinking blocks to `32B` raises `b_r` from `1` to `4..32`, breaking `HOTL` slope `fp(1)=1`.

Twenty-one sectored simulations give `0.00` offline error at `21x` replay cost, whereas one-pass `Sectored HOTL` gets `0.34–0.44` points at `2%` overhead (`<2s` on `12` threads), or `~6%` with `3` shadow tables across `3` unbuilt `(tag, sector)` ratios instead of `63` replays.
