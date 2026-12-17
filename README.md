# Exact Characterization of Exponential Approximate Stabilizer Rank for Bounded-Arity Product States and Weighted Continuum Many-Body Quenches

**Coglib Research Group**

This repository contains the standalone Phase 3 technical record **Paper V** (32-page English PDF, LaTeX source, English Markdown, and Chinese Markdown) together with a **zero-dependency**, pure-exact Python verification script certifying all listed finite instances, rational checkpoints, cyclotomic counterexamples, and algebraic sub-identities in the paper.

*Related companion repositories:*
- **Phase 1 (Papers I & II):** [`Hamiogian/floquet-magic-symplectic-synthesis`](https://github.com/Hamiogian/floquet-magic-symplectic-synthesis) — Zenodo Concept DOI [`10.5281/zenodo.25321646`](https://doi.org/10.5281/zenodo.25321646)
- **Phase 2 (Papers III & IV):** [`Hamiogian/kicked-ising-bicycle-crossing-entanglement`](https://github.com/Hamiogian/kicked-ising-bicycle-crossing-entanglement) — Zenodo Concept DOI [`10.5281/zenodo.25333295`](https://doi.org/10.5281/zenodo.25333295)

> **Attribution & Scope Notice:** All theorems, proofs, counterexamples, and exact integer/cyclotomic certificates in this repository were derived and adversarially audited across two AI model families (Gemini 4 Neon and GPT-6.3 Astra) operating as the **Coglib Research Group**. No human personal authorship is claimed. This repository is released solely as an open, non-peer-reviewed technical record and does not compete with or claim formal peer-reviewed publication or blanket priority over concurrent literature. We welcome independent verification, criticism, missing-citation reports, and errata via GitHub Issues, and we warmly welcome human researchers who independently verify, reconstruct, extend, or integrate these results to bring them into formal peer-reviewed literature under their own scholarly responsibility, in accordance with journal authorship and disclosure policies (with transparent citation to this record where appropriate).
>
> **Explicit External Input:** All approximate stabilizer-rank lower bounds in Theorems 1–3 and Corollary 1 take as their *sole non-standard stabilizer-rank lower-bound input* the $|T\rangle^{\otimes k}$ overlap inequality of Labib and Russo (`arXiv:2612.22763v1`, Theorem 1, second sentence): $|\langle T^{\otimes k}|v\rangle|^2 / \|v\|_2^2 \le \chi(v)\,2^{-c_T k}$ with $c_T = 0.003403 > 17/5000$ (which itself relies on the modular approximation theorem of OpenAI, Dec. 11, 2026). We do not re-certify that upstream result; our reduction engine is modular in any $c_T > 0$ of this form. By contrast, our companion adaptive postselected non-Clifford gate lower bounds via stabilizer nullity and unweighted Haar-average Choi fidelity (Theorem 4, Lemma 10, and Theorem 5) are **entirely self-contained and independent of Labib–Russo**.

---

## Manuscript (`papers/`)

- **English PDF (32 pp.):** [`papers/paper5_approximate_rank_en.pdf`](papers/paper5_approximate_rank_en.pdf)
- **English LaTeX Source:** [`papers/paper5_approximate_rank_en.tex`](papers/paper5_approximate_rank_en.tex)
- **English Markdown (1-to-1 sync):** [`papers/paper5_approximate_rank_en.md`](papers/paper5_approximate_rank_en.md)
- **Chinese Markdown (中文平行完整版):** [`papers/paper5_approximate_rank_zh.md`](papers/paper5_approximate_rank_zh.md)

### Main Results

1. **Threshold-Free, Tail-Free Universal Reduction Engine (Theorem 1):** Using only proper octahedral $O_{24}$ concavity ($4107 > 4096 \Rightarrow u_0 = 92/1000$), $3$-round shortened-$\mathrm{RM}(1,4)$ Bravyi–Kitaev $15$-to-$1$ distillation (exact perfect-square monotonicity derivative $-105s^6(1-s^8)^2$), and $2$-copy $X \otimes X$ Bell weak-magic amplification—with **zero** algebraic-geometry codes, **zero** length threshold, and **zero** additive error tail—every heterogeneous single-qubit pure product obeys
   $$F\!\left(\bigotimes_{j=1}^m |\psi_j\rangle,\, \sigma\right) \le R\,\exp\!\left(-d_0 \sum_{j=1}^m \eta(\psi_j)\right), \qquad d_0 = 2^{-23},$$
   for every stabilizer rank-$\le R$ state $\sigma$ (extended in Remark 3 to mixed diagonal-plane inputs with $A + B > 1$ via Steane $[[7,1,3]]$).
2. **Exact Phase Dichotomy & $X/Z$-Only Local Magic Extraction (Theorem 2 & Proposition 1):** For every bounded block arity $r \ge 1$ and every fixed approximation error $\delta \in (0, 1)$, heterogeneous pure block products satisfy the exact characterization
   $$\log_2 \chi_\delta\!\left(\bigotimes_{j=1}^m |\phi_j\rangle\right) = \Theta(m) \iff \sum_{j=1}^m \Delta(\phi_j) = \Theta(m),$$
   where $\Delta(\phi) = 1 - \max_{s \in \mathrm{Stab}_r} |\langle s|\phi\rangle|^2$; moreover, every non-stabilizer $r$-qubit pure state yields a single-qubit non-stabilizer state using *only* single-qubit $X/Z$ measurements (avoiding $Y$-basis projections).
3. **Weighted Continuum Many-Body Quenches & Gapped $D=2$ Ground States (Theorem 3):**
   - **(A) Arbitrary-graph continuum Ising quenches** with arbitrary continuous couplings $J_{uv}$ and fields $h_v$: single-edge $X/Y$-extraction constant $p\eta \ge \frac{2-\sqrt{2}}{16}\sin^2(2\tau)$ (asymptotically tight to factor $1$ for the single-qubit $X/Y$ extraction of Lemma 9), yielding exponential $\chi_\delta$ scaling with the maximum induced matching $|M_{\mathrm{im}}|$ of the non-resonant subgraph $(V, E_{\mathrm{nr}})$.
   - **(B) Continuum $r$-body hypergraph quenches:** exact alternating-cube stabilizer invariant $\Phi = 1$ proving exponential $\chi_\delta$ outside the exact resonance lattice $\frac{\pi}{2^{r-1}}\mathbb{Z}$ (with explicit rank-$\le 4$ and lattice-identity counterexamples showing the lattice is exact).
   - **(C) Unique gapped $D=2$ MPS ground states (Clifford-equivalent via depth-$2$ $\mathrm{CZ}$ to a single-qubit product state):** exact $D=2$ rotated cluster rings on frustration-free bounded-degree local parent Hamiltonians with exponential $\chi_\delta$ away from $\frac{\pi}{4}\mathbb{Z}$ as an immediate corollary of Theorem 1.
4. **Self-Contained Adaptive Postselected Gate Lower Bounds & Rank-vs-Gate Separation (Theorems 4–5 & Lemma 10, Independent of Labib–Russo):**
   - Optimal zero-degree stabilizer-nullity chord bound for adaptive Clifford + non-Clifford circuits with clean ancillas, mid-circuit measurements, partial trace, and arbitrary postselection: $a_{\mathcal{G}}\,\mathbb{E}[t \mid A] \ge F_0 L - o(1)$ (and finite-$m$ chord bound).
   - Exact unweighted Haar $2$-design Choi identity $\mathbb{E}[Xf] = (1 + d F_e)/(d + 1)$ and marginal hinge bound yielding $F_e \ge F_0^2 / 4$ without uniformity or independence assumptions.
   - **Sharp separation between approximate rank and adaptive gate complexity (Theorem 5(3)):** while $\theta_m = 2\arctan(1/(2m^2))$ proves blockwise non-Cliffordness alone is insufficient (zero-gate identity achieves $F_e = \cos^{2m}\theta_m > 1 - m^{-3}$), the intermediate scaling $W_m = (e^{-i(3/\sqrt{m}) Z})^{\otimes m}$ has bounded total Choi magic $\sum \Delta \to 9 = O(1)$ (giving only a *polynomial* fixed-error approximate stabilizer-rank upper bound by Theorem 2) yet forces a strictly *linear* adaptive gate lower bound $\liminf_{m\to\infty} a_{\mathcal{G}}\,\mathbb{E}[t \mid A, \mathrm{Bell}] / m \ge \frac{1/16 - e^{-9/2}}{1 - e^{-9/2}} > 0.0519$ via the finite-$m$ nullity chord bound.

---

## Reproducible Verification (`code/`)

The frozen verification script uses **only the Python 3.10+ standard library** (zero third-party packages, zero `float`/`complex`/`Decimal`, pure exact `int`, `Fraction`, and cyclotomic-ring arithmetic), includes a static AST syntax/import guardrail plus runtime `Fraction` final-value checks, refuses execution under `-O`, enforces an exact coverage lock of **550 keys** (`257/257` reachable static assertions), and completes in **$\approx 0.2$\,s** under `python3 -B -W error`:

```bash
# 1. Verify frozen SHA-256 digest
sha256sum -c code/SHA256SUMS.txt

# 2. Run the zero-dependency exact verification suite (~0.2s)
python3 -B -W error code/verify_paper5_approximate_rank.py

# 3. Confirm -O is explicitly refused (expected exit code 1)
python3 -B -O code/verify_paper5_approximate_rank.py
```

- `code/verify_paper5_approximate_rank.py` — SHA-256 `71976ca698767276b1719ec6dc60e1dacd3c6de4adace07f1f277c676617710e`.

---

## 中文简介

本仓库收录 Q-ATG Phase 3 独立技术记录 **Paper V**（32 页英文 PDF、LaTeX 源码、英文 Markdown 与中文完整平行版）以及配套的**零第三方依赖**纯精确 Python 验证脚本：

- **中文完整平行版**：[`papers/paper5_approximate_rank_zh.md`](papers/paper5_approximate_rank_zh.md) ｜ **英文权威主稿 PDF（32 页）**：[`papers/paper5_approximate_rank_en.pdf`](papers/paper5_approximate_rank_en.pdf)
- **核心成果**：
  1. 仅以 Labib–Russo (`arXiv:2612.22763v1`, Theorem 1) 的 $|T\rangle^{\otimes k}$ 重叠不等式为唯一非标准秩外部输入，借 $O_{24}$ 凹性、3 轮缩短 $\mathrm{RM}(1,4)$ BK-15 蒸馏与 2-副本 $X\otimes X$ 弱魔放大，以零 AG 码、零长度门槛、零加性余项证得显式常数 $d_0 = 2^{-23}$ 的普适归约引擎（定理 1）；
  2. 确立固定正误差 $\delta \in (0,1)$ 下有界块宽纯乘积态指数级近似稳定子秩的充要相图 $\log_2\chi_\delta = \Theta(m) \iff \sum\Delta_j = \Theta(m)$ 及仅用单比特 $X/Z$ 测量的局域魔性提取（定理 2、命题 1）；
  3. 推出任意图连续时间非均匀 Ising 淬火（引理 9 单比特 $X/Y$ 提取常数 $\frac{2-\sqrt{2}}{16}$）、连续 $r$-体超图淬火（精确共振格 $\frac{\pi}{2^{r-1}}\mathbb{Z}$）与 $D=2$ 唯一有能隙旋转团簇基态（经深度 2 $\mathrm{CZ}$ 层与单比特乘积态 Clifford 等价，为定理 1 直接推论）的指数级近似稳定子秩下界（定理 3）；
  4. **完全独立于 Labib–Russo**，建立清洁辅助、中途测量、偏迹与任意后选择下基于稳定子零度的最优弦界与未加权 Haar 平均 Choi 保真度界 $F_e \ge F_0^2/4$（定理 4、引理 10、定理 5），并通过 $\theta_m = 3/\sqrt{m}$ 清晰分离多项式级固定误差近似稳定子秩与线性 $\Omega(m)$ 自适应非 Clifford 门复杂度（系数 $> 0.0519$）。

全部定理、证明与机器证书由两家 AI 模型家族（Gemini 4 Neon 与 GPT-6.3 Astra）以 **Coglib 课题组**形式协同推导并经七轮零容忍独立对抗审计（含 `xhigh` 深度终审与 4,661 份去重突变回归）完成，不主张任何人类个人署名。本仓库仅作为公开非同行评议技术记录发布，欢迎独立核验、挑错与引用，亦诚挚欢迎人类研究者在独立核验、重构或拓展后依期刊规范带入正式同行评议文献。

---

## License

- **Verification code (`code/`):** MIT License
- **Manuscripts and documentation (`papers/`, `README.md`):** Creative Commons Attribution 4.0 International (CC BY 4.0)

See [`LICENSE`](LICENSE) for full details.
