# 有界块宽乘积态指数级近似稳定子秩的精确刻画与带权连续时间多体淬火下界

**署名：** Coglib 课题组（Coglib Research Group）  
**文档：** Phase 3 技术记录 — Paper V（完整中文平行版，与英文权威主稿 `paper5_approximate_rank_en.tex/.pdf` 逐条对齐）  
**日期：** 2026 年 12 月 18 日

> **署名、定位与外部依赖声明。**
> 本稿全部定理、证明、反例与精确整数/分圆环证书均由 Coglib 课题组下两支异构 AI 模型家族（Gemini 4 Neon 与 GPT-6.3 Astra）协同推导并经零容忍对抗审计生成（不主张任何人类个人署名）。本稿仅作为公开、非同行评议的技术记录发布，不与正规同行评议期刊竞争，亦不对同期预印本主张笼统优先权；我们诚挚欢迎人类学者独立核验、重构、拓展或整合其中成果，并在符合期刊署名与披露规范的前提下以自身学术责任带入正式同行评议文献（视需要透明引用本技术记录即可）。
>
> **显式外部输入声明。** 本稿定理 1–3 与推论 1 中一切近似稳定子秩下界均以 Labib 与 Russo（`arXiv:2612.22763v1`，Theorem 1 第二句）的 $|T\rangle^{\otimes k}$ 重叠不等式为**唯一非标准稳定子秩下界外部输入**：对一切正整数 $k \ge 1$ 及一切非零向量 $v \in (\mathbb{C}^2)^{\otimes k}$，有 $|\langle T^{\otimes k}|v\rangle|^2 / \|v\|_2^2 \le \chi(v)\,2^{-c_T k}$，其中 $c_T = 0.003403 > 17/5000$（其上游依赖 OpenAI 2026 年 12 月 11 日预印本的模近似定理，modular approximation theorem）。本文不重复认证该上游定理；整套归约引擎对任意该形式常数 $c_T > 0$ 模块化适用（更换 $c_T$ 时相应重选第 0 层阈值 $u_3$、蒸馏轮数与显式缺口 $d_0$）。与之相对，本文配套的自适应后选择非 Clifford 门数下界——基于稳定子零度与未加权 Haar 平均 Choi 保真度（定理 4、引理 10、定理 5）——**完全自洽，不依赖 Labib–Russo**。

---

## 摘要

本文的全部近似稳定子秩下界（定理 1–3 与推论 1）均**条件依赖于** Labib 与 Russo（`arXiv:2612.22763v1`，Theorem 1，本身基于 OpenAI 2026 年 12 月 11 日非同行评议算术张量几何预印本）的 $|T\rangle^{\otimes k}$ 重叠不等式，而配套的自适应门数与 Choi 保真度界（定理 4、引理 10、定理 5）则完全自洽、独立于 Labib–Russo。在此框架下，我们提出一套轻量级**带旗张量幂乘法引擎（flagged tensor-powering multiplicative engine）**，彻底免除代数几何（AG）码塔、统一魔性间隔、最小长度门槛与加性误差尾项，对任意有界块宽纯乘积态确立精确充要刻画，并对对角多体淬火给出带权连续时间下界：

1. **带显式常数 $d_0 = 2^{-23}$ 的普适单比特乘法保真度界（定理 1）：** 仅以 Labib–Russo 的 $|T\rangle^{\otimes k}$ 界（$c_T = 0.003403$）作非标准秩下界输入，结合有限层级带旗张量幂归纳、正八面体群 $O_{24}$ 上的一行凹性估计（将一切稳定子失真度 $\eta \ge 1/32$ 的单比特纯态直接送入噪声 $T$ 态 $u \le 92/1000$）、**仅三轮** Bravyi–Kitaev 15-to-1 蒸馏（其单调性由精确完全平方恒等式 $du_{\mathrm{out}}/du = 105 s^6(1 - s^8)^2 / (1 + 15 s^8)^2 \ge 0$ 一行锁定），以及弱魔区 $\eta \in (0, 1/32)$ 的 2-副本 $X \otimes X = +1$ Bell 基放大，严证对**一切** $m \ge 1$、**一切**异质单比特纯态序列 $|\psi_1\rangle, \dots, |\psi_m\rangle$ 及**一切**混态比较对象 $\sigma \in \mathcal{C}_R := \operatorname{conv}\{|\phi\rangle\langle\phi| : \|\phi\|_2 = 1,\, \chi(\phi) \le R\}$，
   $$F\!\left(\bigotimes_{j=1}^m |\psi_j\rangle\langle\psi_j|,\,\sigma\right) \le R \exp\!\left(-d_0 \sum_{j=1}^m \eta(\psi_j)\right), \qquad d_0 := 2^{-23} \approx 1.19 \times 10^{-7}.$$
2. **有界块宽纯乘积态的精确充要刻画与完整相图（定理 2 与命题 1）：** 对任意有限组纯 $r_j$-比特块 $|\phi_j\rangle$（$\Delta_j := 1 - F_{\mathrm{stab}}(\phi_j)$），块到单比特稳定子提取给出 $F(\bigotimes_j |\phi_j\rangle\langle\phi_j|, \sigma) \le R \exp(-d_0 \sum_j \Delta_j / (2^{r_j} - 1))$。配以匹配指数性判据的 Markov 计算基截断上界 $\chi_\delta \le \sum_{i=0}^{\min(\lfloor A/\delta^2\rfloor, m)} \binom{m}{i}(2^r - 1)^i$（$A := \sum_{j=1}^m \Delta_j$），对固定 $r \ge 1$ 与固定 $\delta \in (0, 1)$ 确立精确充要二分：
   $$\log_2 \chi_\delta\!\left(\bigotimes_{j=1}^m |\phi_{m,j}\rangle\right) = \Theta(m) \iff \sum_{j=1}^m \Delta_{m,j} = \Theta(m),$$
   并给出完整相图：$\sum \Delta = O(1) \Rightarrow \chi_\delta = \operatorname{poly}(m)$，$\sum \Delta = \omega(\log m) \Rightarrow \chi_\delta = m^{\omega(1)}$（与精确秩 $\delta = 0$ 形成鲜明对照——$\delta = 0$ 时逆命题不成立，见 `arXiv:2612.02236v1`）。作为严格局域配套，命题 1 证明**仅用单比特 $X$ 与 $Z$ 测量**（零 $Y$ 测量）即可从任意纯非稳定子态中提取单比特魔性。
3. **带权连续时间 Ising 淬火、任意 $r$-体超图精确共振与有能隙 1D 面积律基态（定理 3）：**
   - **(A)** 对任意简单图上的非均匀 2-体对角 Ising 演化与任意局域纵场，先撤销 Clifford 边（$J_e \in \frac{\pi}{4}\mathbb{Z}$）并取剩余子图的任意诱导匹配 $M_{\mathrm{im}}$，即得 $F \le R \exp(-d_0 \frac{2 - \sqrt{2}}{16}\sum_{e \in M_{\mathrm{im}}}\sin^2(2\operatorname{dist}(J_e, \frac{\pi}{4}\mathbb{Z})))$（其中系数 $\frac{2-\sqrt{2}}{16}$ 就引理 9 的单比特 $X/Y$ 测量提取而言渐近精确至比值 1）；辅以偶完全图 $K_{2k}$ 精确秩 $\le 4$ 反例反驳将任意普通匹配代入同一普适下界。
   - **(B)** 对任意 $r$-体（$r \ge 3$）连续时间对角超图淬火上的强匹配 $M_{\mathrm{sm}}$，引入交替立方体相位积不变量 $\Phi(\phi) = e^{-i 2^r J}$（在一切全支撑稳定子态上恒等于 $1$），严证 $\Delta \ge \sin^2(2^{r-1} J) / 2^{2r-1}$ 并锁定精确顶阶共振格 $\frac{\pi}{2^{r-1}}\mathbb{Z}$，附一般恒等演化反例族 $H = (-1)^r J\prod_{j=1}^r(I - Z_j)$（如 $r = 4, J = \pi/8$）。
   - **(C)** 对一切 $N \ge 3$ 与固定 $\theta \notin \frac{\pi}{4}\mathbb{Z}$，3-局域无阻挫有能隙（精确能隙 $\Delta_{\mathrm{gap}} = 2$）旋转团簇环的唯一基态（经深度 2 的 $\mathrm{CZ}$ 层与单比特乘积态 Clifford 等价，因而为定理 1 的直接推论）拥有精确键维 $D = 2$ 周期 MPS 表示（任意**连续区间**纠缠熵 $\le 2$ bits，但 $N = 2\ell$ 偶环交错奇偶二分的精确纠缠熵为 $\ell - 1$ bits，$N = 8$ 为 $3$ bits），直接逆掉 $\prod \mathrm{CZ}$ 即对全部 $N$ 比特给出指数级近似稳定子秩（且清晰界定其不蕴含经典模拟困难）。
4. **自适应后选择非 Clifford 门数下界与未加权 Haar 平均 Choi 定理（定理 4 与定理 5）：** 在含干净稳定子辅助、任意 Clifford、连续可测经典随机、偏迹与任意非零后选择概率 $p_{\mathrm{acc}} > 0$（含几乎必然有限终止的 RUS）的通用模型中，既作为定理 1–3 的推论 1 给出最坏与条件期望门数下界，也给出**完全免除 Labib–Russo** 的自洽稳定子零度证明（定理 4，含首项最优的条件期望弦界 $a\mathbb{E}[t \mid A] \ge F_0 L - o(1)$）。进一步对线性成功 CP 子通道证明精确 Haar 2-设计恒等式 $\mathbb{E}[Xf] = (1 + d F_e)/(d + 1)$ 与未加权 Haar 平均界 $\mathbb{E}[(u - X)_+] \le u^2/2 \Rightarrow F_e \ge F_0^2/4$（$d \ge 4/F_0^2$，定理 5），在目标 Choi 态具备线性魔性资源前提下推出 $\Omega(m)$ 门数下界，并以 $m^2$ 孤立比特反例、$\theta_m = 2\arctan(1/(2m^2))$ 逐块非 Clifford 不足反例、$\theta_m = 3/\sqrt{m}$ 秩-门分离例与 $\operatorname{diag}(1, 1/2)$ 非线性反例严明边界。

---

## 1. 引言与 2024–2026 文献版图定位

近似稳定子秩 $\chi_\delta(\psi)$ 刻画以欧氏误差不超过 $\delta$ 逼近 $n$-比特纯态 $|\psi\rangle$ 所需的最小稳定子线性组合项数（`arXiv:1506.01396`, `arXiv:1601.07601`, `arXiv:1808.00128`），并与魔性稳健度（`arXiv:1609.07488`）和稳定子延展（`arXiv:1808.00128`, `arXiv:2002.06181`）同处量子魔性资源理论核心。近十年来，常数误差下的最优下界停留在多项式级（对 $|T\rangle^{\otimes m}$ 最高达 $\Omega(m^2/\log m)$，`arXiv:2305.10277`, `arXiv:2610.06819`），直至 2026 年底欧氏与算术张量几何突破（`OAI26a`, `OAI26b`）为任意异质纯非稳定子乘积确立指数精确秩（`arXiv:2612.02236v1`）并为 $|T\rangle^{\otimes m}$（及 `LR26` 中的 $|\mathrm{CCZ}\rangle^{\otimes m}$）确立指数固定误差近似秩（`arXiv:2612.22763v1`, Hexagon `2612.01599v1`, `2612.01733v1`）。

然而离散基准态与真实物理多体态之间仍横亘三道核心鸿沟：(1) **异质与趋零魔性**：对无共同角度、无统一正间隔、单块失真度甚至可趋零的任意有界块宽纯乘积序列 $\bigotimes_{j=1}^m |\phi_{m,j}\rangle$，何时具有 $\log_2 \chi_\delta = \Theta(m)$？(2) **连续时间多体物理**：既有应用（含姊妹篇 Paper I，Zenodo 概念 DOI `10.5281/zenodo.25321646`）锁死在 $Jt \in \frac{2q+1}{8}\pi$ 或 $\frac{2q+1}{16}\pi$ 的离散无纵场角；任意非均匀连续时间 2-体及 $r$-体（$r \ge 3$）对角淬火与有能隙 1D 基态规律何在？(3) **摆脱重型渐近编码机器**：若试图借助渐近常数开销代数几何（AG）魔态蒸馏（`2408.07764v2`, `2408.09254v1`, `2408.10140v2`）归约至 $|T\rangle^{\otimes K}$ 或 $|\mathrm{CCZ}\rangle^{\otimes K}$，不仅会引入庞大的代数几何曲线塔与渐近码长体制，还需非零魔性间隔并附带有限块长误差尾项。

本文提出的**带旗张量幂乘法引擎**精确解决了有界块宽纯乘积态刻画，并对对角多体淬火给出带权连续时间下界：同时保留接受与拒绝分支进入带旗直和保真度，并对目标与比较态同步取 $b$ 次张量幂（$\sigma^{\otimes b} \in \mathcal{C}_{R^b}$），将任意有限深度正概率蒸馏步骤直接反传为**零门槛、零误差尾、严格乘法型**的保真度界；辅以 $O_{24}$ 凹性估计、仅 3 轮 Bravyi–Kitaev 15-to-1 蒸馏与 2-副本 $X\otimes X$ 弱魔放大，斩获显式常数 $d_0 = 2^{-23}$、有界纯乘积充要相图（定理 2）及带权连续时间多体下界（定理 3）。

### 表 1：Paper V 与 2024–2026 同期文献精确对照

*（下列对照基于截至 2026 年 12 月 17 日所引版本的题录与定理声明范围；本文不重复核验全部上游证明，亦不对同期预印本主张笼统优先权。）*

| 文献 | 研究对象 | 误差/资源口径 | 与 Paper V 的精确关系 |
|---|---|---|---|
| Reichardt (`0411036`); BK (`0403025`) | 一般单比特纯/混态 | 魔态蒸馏普适性 | 提供 15-to-1 与 Steane 原语；Paper V 将接受/拒绝概率反转为乘法保真度界。 |
| WHY (`2408.07764`); GG (`2408.09254`); Ngu (`2408.10140`) | $\lvert T\rangle, \lvert\mathrm{CCZ}\rangle$ 蒸馏 | 好量子码 / $O(1)$ 渐近空间开销 | Paper V 借带旗张量幂**彻底免除**渐近 AG 码塔（零长度门槛、零误差尾）。 |
| SL26 (`2610.06819`) | 单比特非稳定子幂 | 近二次近似秩（$\Omega(m^2/\log m)$） | 多项式下界；Paper V 给出任意异质有界块乘积的指数秩（即对数秩线性 $\log_2\chi_\delta = \Theta(m)$）充要二分。 |
| LZ26a (`2612.02236v1`) | 异质纯非稳定子乘积 | **精确**秩（$\delta = 0$，下界指数 $\approx 0.0656$） | 指数精确秩下界指数；Paper V 刻画固定 $\delta \in (0,1)$ 下的充要条件 $\sum \Delta_j = \Theta(m)$（$\delta=0$ 时逆不成立）。 |
| LR26 (`2612.22763v1`); LD26 (`2612.01599`); LZ26b (`2612.01733`) | $\lvert T\rangle^{\otimes m}$（`LR26` 另含 $\lvert\mathrm{CCZ}\rangle^{\otimes m}$） | 固定误差近似秩（$\delta \in (0,1)$） | Paper V **仅**以 `LR26` 定理 1 的 $\lvert T\rangle^{\otimes k}$ 界（$c_T=0.003403$）作模块化非标准秩输入。 |
| Rya26 (`hexagon:2612.01669`) | $\lvert T\rangle^{\otimes m}, \lvert\mathrm{CCZ}\rangle^{\otimes m}$ | 条件 $\Omega(\min(2^{cm}, \delta^{-c/a}))$ 近似界 | 固定 $\delta$ 不给指数秩；与 Paper V 属不同体制。 |
| CRG 姊妹篇 I–IV (2026) | 离散 Floquet/Ising（$\frac{\pi}{8},\frac{\pi}{16}$）；交叉切口 | 精确 PTM / 借位 $T$ 与离散 $\chi_\delta$ | Paper V 将离散角全面提升至带权连续 Ising、$r$-体超图与有能隙 1D 环。 |
| GKW24 (`2411.04790v3`); GKZ25 (`2510.07223`); LHCAR26 (`2612.16497v1`) | 自适应 Clifford+$T$、Toffoli、受控 Clifford | 近似 $T$ 门数、稳健零度 | 高度相近的门数方法；Paper V 给出免 LR 的任意后选择零度证明与未加权 Haar-Choi 界，并引 `GKW24` 定理 1.4（$U^{\otimes m}$ 仅需 $O(m+\log(1/\varepsilon))$ 个 $T$ 门）界定重复幂紧性。 |

---

## 2. 预备定义与物理带旗稳定子仪器

全文默认 $\log$ 以 $2$ 为底（自然对数记 $\ln$），$n$-比特空间为 $(\mathbb{C}^2)^{\otimes n}$（$(\mathbb{C}^2)^{\otimes 0} := \mathbb{C}$），$\zeta := e^{i\pi/4}$，$T := \operatorname{diag}(1, \zeta)$，$S := T^2 = \operatorname{diag}(1, i)$，$H := \frac{1}{\sqrt{2}}\begin{pmatrix}1 & 1 \\ 1 & -1\end{pmatrix}$。

**定义 1（稳定子秩、近似稳定子秩与有界秩凸包）。**
$n$-比特稳定子态为 Clifford 像 $C|0\rangle^{\otimes n}$（$n=0$ 时为 $\mathbb{C}$ 中唯一单位射线，以 $1$ 为代表）。向量 $v$ 的精确稳定子秩 $\chi(v)$（Bravyi–Smith–Smolin [5]）为将其写成稳定子态线性组合的最少项数，特设 $\chi(0) := 0$。与 Labib–Russo 一致，对单位向量 $|\psi\rangle$ 与 $\delta \in [0, 1)$，定义
$$\chi_\delta(\psi) := \min\bigl\{\chi(v) : v \in (\mathbb{C}^2)^{\otimes n},\ \|\,|\psi\rangle - v\,\|_2 \le \delta\bigr\}$$
（逼近向量 $v$ 范数不限）。对实数 $R \ge 1$ 定义紧凸集 $\mathcal{C}_R^{(n)} := \operatorname{conv}\{|\phi\rangle\langle\phi| : |\phi\rangle \in (\mathbb{C}^2)^{\otimes n},\, \|\phi\|_2 = 1,\, \chi(\phi) \le R\}$（简记 $\mathcal{C}_R$）。对 $r$-比特纯态 $|\phi\rangle$ 定义 $F_{\mathrm{stab}}(\phi) := \max_{|s\rangle\text{ 稳定子}} |\langle s|\phi\rangle|^2$ 与 $\Delta(\phi) := 1 - F_{\mathrm{stab}}(\phi)$；单比特纯态记 $\eta(\psi) := \Delta(\psi) = \frac{1 - \max(|r_x|, |r_y|, |r_z|)}{2}$。对任意 $\|\,|\psi\rangle - v\,\|_2 \le \delta < 1$ 均有 $v \ne 0$ 及
$$1 - \frac{|\langle\psi|v\rangle|^2}{\|v\|_2^2} = \min_{c \in \mathbb{C}} \|\,|\psi\rangle - cv\,\|_2^2 \le \|\,|\psi\rangle - v\,\|_2^2 \le \delta^2, \tag{1}$$
故 $\hat{v} := v/\|v\|_2$ 满足 $|\hat{v}\rangle\langle\hat{v}| \in \mathcal{C}_{\chi(v)}$ 且 $F(|\psi\rangle\langle\psi|, |\hat{v}\rangle\langle\hat{v}|) \ge 1 - \delta^2$。（若要求逼近向量为单位向量，最佳相位对齐给 $\||\psi\rangle - |u\rangle\|_2^2 = 2(1 - |\langle\psi|u\rangle|)$，精确关系为 $\chi_\delta^{\mathrm{unit}}(\psi) = \chi_{\delta\sqrt{1-\delta^2/4}}(\psi)$，满足 $\chi_\delta(\psi) \le \chi_\delta^{\mathrm{unit}}(\psi) \le \chi_{\delta/\sqrt{2}}(\psi)$。）

**定义 2（平方混态保真度）。**
对密度算符 $\rho, \sigma$，定义平方保真度 $F(\rho, \sigma) := \bigl(\operatorname{Tr}\sqrt{\sqrt{\rho}\sigma\sqrt{\rho}}\bigr)^2 = \|\sqrt{\rho}\sqrt{\sigma}\|_1^2$。在纯态上即 $|\langle\psi|\phi\rangle|^2$；当 $\rho = |\psi\rangle\langle\psi|$ 为纯态时 $F(|\psi\rangle\langle\psi|, \sigma) = \langle\psi|\sigma|\psi\rangle$ 对 $\sigma$ 线性。

**定义 3（物理带旗稳定子仪器）。**
将 $n$-比特输入 $Q$ 映至有限经典旗集 $y \in \mathcal{Y}$（各自输出比特数 $n_y \ge 0$，建于分块直和空间 $\bigoplus_y \mathcal{H}_y$，$\mathcal{H}_y = \mathbb{C}$ 当 $n_y = 0$）的*物理带旗稳定子仪器* $\mathcal{I} = \{\mathcal{I}_y\}$，是指仅由以下五类保迹初等操作与经典叶节点粗粒化组成的有限自适应决策树：(1) 添加干净辅助 $|0\rangle$ 或 $|+\rangle$；(2) Clifford 酉门 $C$；(3) Pauli 投影测量 $\{\Pi_{P,+}, \Pi_{P,-}\}$；(4) 以计算基左矢族 $\{\langle x| : x \in \mathbb{F}_2^k\}$ 丢弃 $k$ 根量子线（全丢则输出 $n_y = 0$ 标量）；(5) 依历史 $h$ 用独立私币以概率 $a_{j|h}$ 选取合法保迹稳定子子仪器 $\{L_{j,l}\}_l$，对应 Kraus 算符 $\sqrt{a_{j|h}}\,L_{j,l}$（仅经典币取平方根，测量 Born 权重已在 $\Pi_{P,\pm}$ 中）。

**引理 1（旁观比特寄存器安全保秩与 $\mathcal{C}_R$ 凸性）。**
对任意物理带旗稳定子仪器 $\mathcal{I}$ 及任意**有限比特旁观寄存器** $E$：(1) 每条细轨迹 Kraus 算符满足 $\chi((K_\omega \otimes I_E)|\phi\rangle) \le \chi(|\phi\rangle)$；(2) 对任意 $\sigma \in \mathcal{C}_R$ 与正概率旗 $y$，条件态 $\sigma_y := q_y^{-1}(\mathcal{I}_y \otimes \mathrm{id}_E)(\sigma) \in \mathcal{C}_R$；(3) 对任意整数 $b \ge 1$，$\sigma^{\otimes b} \in \mathcal{C}_{R^b}$。

*证明。* (1) 由线性性只需检验五类初等操作张量 $I_E$ 作用于单个稳定子态 $|s\rangle$：辅助、Clifford 与标量 $\sqrt{a_{j|h}}$ 显然保稳定子；对 $\Pi_{P,\pm}\otimes I_E$，若对易则映为 $|s\rangle$ 或 $0$，否则任选一反对易生成元 $g_1$ 消去其余反对易生成元后再以 $\pm(P\otimes I_E)$ 替换 $g_1$；对丢线 $\langle x|_1\otimes I$，先投影 $\Pi_{Z_1,(-1)^x}$，非零时 $(-1)^x Z_1$ 进入稳定子群并解耦第 1 比特为 $|x\rangle_1\otimes|s'\rangle$，再施 $\langle x|_1$ 得稳定子倍数。(2) 将 $(\mathcal{I}_y\otimes\mathrm{id}_E)(\sigma)$ 的每个非零秩 $\le R$ 纯态项归一化即得 $\mathcal{C}_R$ 中凸组合。(3) 由精确秩张量次乘性立得。 $\square$

**注 1（具体 Kraus 细化的必要性）。**
不可笼统宣称“稳定子 CPTP 映射的任意 Kraus 分解均保秩”：随机 $Z$ 通道 $\rho \mapsto \frac{1}{2}\rho + \frac{1}{2}Z\rho Z$ 的酉等价分解 $M_+ = \frac{1}{\sqrt{2}}(\cos t\,I + \sin t\,Z)$、$M_- = \frac{1}{\sqrt{2}}(-\sin t\,I + \cos t\,Z)$（$t \in \mathbb{R}$）在 $t = \pi/8$ 时，**归一化后的 $M_+$ 分支**（两支各以概率 $1/2$ 出现、Bloch 向量互为相反数，不读旗平均输出 $I/2$）将 $|+\rangle$ 映至 Bloch 向量 $(1/\sqrt{2}, 0, 1/\sqrt{2})$ 的非稳定子态。定义 3 锁定物理细化，彻底堵死此漏洞。

**引理 2（平方保真度三条初等性质）。**
(1) 张量乘性 $F(\rho_1 \otimes \rho_2, \sigma_1 \otimes \sigma_2) = F(\rho_1, \sigma_1)F(\rho_2, \sigma_2)$（奇异值相乘）；(2) CPTP 单调性 $F(\rho, \sigma) \le F(\mathcal{E}(\rho), \mathcal{E}(\sigma))$（Uhlmann 纯化 + Stinespring 等距）；(3) 正交直和根保真度可加性 $\sqrt{F(\bigoplus_y p_y \rho_y, \bigoplus_y q_y \sigma_y)} = \sum_y \sqrt{p_y q_y}\sqrt{F(\rho_y, \sigma_y)}$（分块迹范数，$p_y=0$ 或 $q_y=0$ 项为零）。 $\square$

---

## 3. 带旗张量幂引擎与显式常数 $d_0 = 2^{-23}$

### 3.1 通用乘法权重传播规则

设态族 $\mathcal{F}$ 配权函数 $w : \mathcal{F} \to [0, 1]$，考察乘法保真度性质 `(P)`：
$$\text{对一切有限列表 }\tau_1,\dots,\tau_m \in \mathcal{F}\text{、}R \ge 1\text{ 及 }\sigma \in \mathcal{C}_R：\qquad F\!\left(\bigotimes_{j=1}^m \tau_j,\,\sigma\right) \le R \prod_{j=1}^m w(\tau_j), \tag{P}$$
空列表权积约定为 $1$。

**引理 3（带旗 Cauchy–Schwarz `(F)` 与单元数张量幂闭包 `(R)`）。**
设 $(\mathcal{F}, w)$ 满足 `(P)`：
1. *带旗一步 `(F)`：* 若物理带旗稳定子仪器 $\mathcal{I}$ 将目标 $\rho$ 映为 $\mathcal{I}_y(\rho) = p_y \bigotimes_{i \in I_y} \tau_{y,i}$（$\tau_{y,i} \in \mathcal{F}$，$W_y := \prod_i w(\tau_{y,i})$），则对一切 $R \ge 1$ 及 $\sigma \in \mathcal{C}_R$ 有
   $$F(\rho, \sigma) \le R \sum_y p_y W_y. \tag{F}$$
2. *单元数闭包 `(R)`：* 固定正整数 $b \ge 1$，设 $\mathcal{F}_{\mathrm{new}}$ 为一组态（仅在集合差 $\mathcal{F}_{\mathrm{new}} \setminus \mathcal{F}$ 上套用 `(R)`，保留 $\mathcal{F}$ 原有权重）。若每个 $\tau \in \mathcal{F}_{\mathrm{new}} \setminus \mathcal{F}$ 上存在作用于 $\tau^{\otimes b}$ 的物理带旗仪器 $\mathcal{I}^{(\tau)}$ 将其映至 $\mathcal{F}$ 中列表，令
   $$w(\tau) := \left(\sum_y p_y^{(\tau)} W_y^{(\tau)}\right)^{1/b}, \qquad W_y^{(\tau)} := \prod_{i \in I_y^{(\tau)}} w(\tau'_{y,i}), \tag{R}$$
   则 $(\mathcal{F} \cup \mathcal{F}_{\mathrm{new}}, w)$ 满足 `(P)`（调大权重至 $[w(\tau), 1]$ 亦保持）。特别地，若以概率 $p$ 接受产出单个缺口 $d' = 1 - w(\tau')$ 的低层态、拒绝丢弃为空列表（$W_{\mathrm{rej}} = 1$），则新缺口 $d = 1 - w(\tau)$ 满足
   $$d = 1 - (1 - p d')^{1/b} \ge \frac{p d'}{b}. \tag{G}$$

*证明。* (1) 记 $q_y := \operatorname{Tr}(\mathcal{I}_y(\sigma))$（$\sum_y q_y = 1$），由引理 1(2)、引理 2(2)–(3) 及对 $(\sqrt{p_y W_y}, \sqrt{q_y R})$ 的 Cauchy–Schwarz 即得（零概率支自然消去，无分母为零风险）。(2) **绝不假定 `(P)` 对任意两个态族之并自动封闭**；而是对含新旧块的任意有限混搭列表 $\tau_1,\dots,\tau_m \in \mathcal{F} \cup \mathcal{F}_{\mathrm{new}}$（分指标为 $S_{\mathrm{new}} = \{j : \tau_j \in \mathcal{F}_{\mathrm{new}} \setminus \mathcal{F}\}$ 与 $S_{\mathrm{old}}$）与 $\sigma \in \mathcal{C}_R$ 同步取 $b$ 次张量幂（$\sigma^{\otimes b} \in \mathcal{C}_{R^b}$），以 Clifford 置换将每个新位置的 $b$ 份同态成组施以 $\mathcal{I}^{(\tau_j)}$（各组独立私币）、旧位置保留 $b$ 份不动，因目标跨位置独立，套用 `(F)`（秩界 $R^b$）后开 $b$ 次方即得 `(P)`；Bernoulli 不等式 $(1-x/b)^b \ge 1-x$ 给 `(G)`。张量幂纯属对不等式取幂，不涉及未知态克隆或假设原输入有重复。 $\square$

### 3.2 第 0 层：由 Labib–Russo 得噪声 $T$ 态基层

记 $|T\rangle := \frac{|0\rangle + e^{i\pi/4}|1\rangle}{\sqrt{2}}$，对 $u \in [0, 1/2]$ 记 $\tau(u) := (1 - u)|T\rangle\langle T| + u\,Z|T\rangle\langle T|Z$。

**引理 4（第 0 层基层族）。**
承接 Labib–Russo 定理 1（$c_T = 0.003403 > 17/5000$），取 $u_3 := 25 \times 10^{-8} = 2.5 \times 10^{-7}$、$d_T := 1/750$。则 $\mathcal{F}_0 := \{\tau(u) : 0 \le u \le u_3\}$ 配常数权重 $w_0 := 1 - d_T = 749/750$ 满足 `(P)`。

*证明。* **仅在证明中**对目标与 $\sigma \in \mathcal{C}_R$ 施以正交基 $\{Z^e|T\rangle^{\otimes k}\}$ 投影测量（引理 2(2) 不要求其为稳定子测量）。目标分布 $p_e$ 为独立 Bernoulli，比较态每项 $q_e \le R\,2^{-c_T k}$（因 $Z^e$ 为 Clifford）。故 $F(\rho, \sigma) \le (\sum_e \sqrt{p_e q_e})^2 \le R\prod_{j=1}^k 2^{-c_T}(1 + 2\sqrt{u_j(1-u_j)})$。当 $u_j \le 2.5\times 10^{-7}$ 时 $4u_j(1-u_j) < 10^{-6}$ 即 $2\sqrt{u_j(1-u_j)} < 1/1000$，精确整数不等式 $(1001 \cdot 750)^{5000} < (1000 \cdot 749)^{5000} \cdot 2^{17}$ 证得单因子权 $< 749/750 = 1 - d_T$。 $\square$

**注 2（Hölder–Rényi 锐化）。**
对任意 $\alpha \in (1/2, 1)$ 与 $\lambda = (1-\alpha)/\alpha$，Hölder 不等式给 $F(\rho, \sigma) \le R^\lambda \prod_j 2^{-\lambda(c_T - H_\alpha(u_j))}$，可将基层噪声阈值推至 Shannon 极限 $H_1(u) < c_T$（对任意固定上限 $u_{\max} < H_1^{-1}(c_T)$ 存在共同 $\alpha \in (1/2, 1)$ 在 $[0, u_{\max}]$ 上给正指数，规则 `(F)`–`(R)` 中 $R$ 改 $R^\lambda$）。

### 3.3 第 1–3 层：三轮 Bravyi–Kitaev 15-to-1 蒸馏

取 $[15, 4, 8]$ **缩短** Reed–Muller 单纯形码 $C_X \subset \mathbb{F}_2^{15}$（$\mathrm{RM}(1,4)$ 在 $0$ 坐标缩短，由 $\mathbb{F}_2^4 \setminus \{0\}$ 上四个坐标向量 $v_1,\dots,v_4$ 张成；15 个非零码字全为 8 重，两两交重均为偶），其对偶 $C_Z = C_X^\perp$ 为 $[15, 11, 3]$ Hamming 码，分为偶重 $C_{Z,\mathrm{even}}$（1024 个）与奇重 $C_{Z,\mathrm{odd}}$（1024 个）。

**引理 5（精确 Bravyi–Kitaev 15-to-1 仪器与完全平方单调性）。**
存在 15-比特物理带旗稳定子仪器 $\mathcal{I}_{\mathrm{BK}}$，对一切 $u \in [0, 1/2]$（令 $s := 1 - 2u \in [0, 1]$）满足 $\mathcal{I}_{\mathrm{BK},\mathrm{acc}}(\tau(u)^{\otimes 15}) = p_{\mathrm{acc}}(u)\tau(u_{\mathrm{out}}(u))$（拒绝输出空寄存器），其中
$$p_{\mathrm{acc}}(u) = \frac{1 + 15 s^8}{16}, \qquad u_{\mathrm{out}}(u) = \frac{1 - 15 s^7 + 15 s^8 - s^{15}}{2(1 + 15 s^8)}. \tag{2}$$
在 $[0, 1/2]$ 上 $p_{\mathrm{acc}}(u)$ 严格递减（$dp_{\mathrm{acc}}/du = -15 s^7 \le 0$），且 $u_{\mathrm{out}}(u)$ 由精确完全平方恒等式严格递增：
$$\frac{du_{\mathrm{out}}}{du} = \frac{105\,s^6\,(1 - s^8)^2}{(1 + 15 s^8)^2} \ge 0. \tag{3}$$

*证明。* 在 15 个干净辅助比特上由固定 Clifford 编码器 $E_{15} := U_L(I \otimes H^{\otimes 4} \otimes I^{\otimes 10})$（其中 $U_L$ 为前五列取 $\mathbf{1}, v_1, v_2, v_3, v_4$ 的可逆 $\mathbb{F}_2$-线性 CNOT/SWAP 线路，整套编码器 $E_{15}$ 作用在 $|b\rangle|0^{14}\rangle$ 上映成 $|\bar{0}\rangle = \frac{1}{4}\sum_{u\in C_X}|u\rangle, |\bar{1}\rangle = \frac{1}{4}\sum_{u\in C_X}|\mathbf{1}+u\rangle$，特别地 $E_{15}|+\rangle|0^{14}\rangle = |\bar{+}\rangle$，逆编码 $E_{15}^\dagger$ 含 $H^{\otimes 4}$ 层）制备 $|\bar{+}\rangle$。因 $|u| \equiv 0 \pmod 8$、$|\mathbf{1}+u| \equiv -1 \pmod 8$，横截 $T^{\otimes 15}|\bar{+}\rangle = |\overline{T^\dagger}\rangle$。逐比特以 $\tau(u)^{\otimes 15}$ 传态 $T$（$\mathrm{CNOT}_{\mathrm{anc}_i\to\mathrm{in}_i}$、$Z$ 测得 $s_i$ 丢线、施 $S^{s_i}$），全部 8 种 $(s_i, x_i, e_i) \in \{0,1\}^3$ 在 $\mathbb{Q}[\zeta_8]$ 精确核对满足
$$(S^{s_i}\otimes\langle s_i|)\mathrm{CNOT}_{a\to r}(|x_i\rangle_a \otimes Z^{e_i}|T\rangle_r) = \frac{((-1)^{e_i}\zeta)^{s_i}}{\sqrt{2}}\,Z^{e_i}T|x_i\rangle_a.$$
合并全部 $2^{15}$ 个均匀结果 $s$ 得 $\sum_{e\in\mathbb{F}_2^{15}} q(e)\,Z(e)|\overline{T^\dagger}\rangle\langle\overline{T^\dagger}|Z(e)$（其中 $q(e) := (1-u)^{15-|e|} u^{|e|}$）。测 4 个 $X$ 稳定子 $X(v_1),\dots,X(v_4)$（因 $u \mapsto u + v_r$ 保持两陪集，$X(v_r)|\overline{T^\dagger}\rangle = +|\overline{T^\dagger}\rangle$）：零综合征精确筛出 $e \in C_Z$（拒绝全丢），偶重无逻辑错，奇重施逻辑 $\bar{Z}$；$E_{15}^\dagger$ 解码、丢 14 辅助位并施 $X$（$X|T^\dagger\rangle = e^{-i\pi/4}|T\rangle$，$XZ|T^\dagger\rangle = -e^{-i\pi/4}Z|T\rangle$）得 $p_{\mathrm{good}}|T\rangle\langle T| + p_{\mathrm{bad}} Z|T\rangle\langle T|Z$。MacWilliams 恒等式（兼 32,768 错串全穷举验证）给出
$$p_{\mathrm{good}}(u) = \frac{1 + 15 s^7 + 15 s^8 + s^{15}}{32}, \qquad p_{\mathrm{bad}}(u) = \frac{1 - 15 s^7 + 15 s^8 - s^{15}}{32},$$
即得 (2)。令 $N(s) = 1 - 15 s^7 + 15 s^8 - s^{15}$、$D(s) = 1 + 15 s^8$，直接求导得 $N'(s)D(s) - N(s)D'(s) = -105 s^6(1-s^8)^2$，乘 $\frac{1}{2}\frac{ds}{du} = -1$ 即得 (3)。 $\square$

### 3.4 第 4 层（强魔）与第 $4 + t$ 层（弱魔）：定理 1 证明

**引理 6（强魔凹性归约至 $u_0 = 92/1000$）。**
对一切 $\eta(\psi) \ge 1/32$ 的单比特纯态 $|\psi\rangle$，存在 $b = 1$ 物理稳定子通道 $\mathcal{E}_\psi = C_T \circ \mathcal{T}_H \circ C_\psi$（正八面体旋转 $C_\psi \in O_{24}$、公平币 $H$-twirl $\mathcal{T}_H$、$C_T := H S^\dagger H$）使 $\mathcal{E}_\psi(|\psi\rangle\langle\psi|) = \tau(u)$ 且 $0 \le u \le u_0 := 92/1000$。

*证明。* 排序 Bloch 模长 $A \ge B \ge C \ge 0$，则 $A = 1 - 2\eta \in [1/\sqrt{3}, 15/16]$。$O_{24} = \langle H, S\rangle$ 传递作用于 24 对有序正交带向轴，故可将两最大轴映至 $(+\hat{x}, +\hat{z})$；$H$-twirl 得 $(x, 0, x)$（$x = (A+B)/2$）；$C_T$ 映至 $(x, x, 0)$ 即 $\tau(u)$（$u = (1 - \sqrt{2}x)/2$，由 $A+B \le \sqrt{2(A^2+B^2)} \le \sqrt{2}$ 保证 $u \ge 0$）。固定 $A$ 时 $A + B \ge g(A) := A + \sqrt{(1-A^2)/2}$；在 $[1/\sqrt{3}, 15/16]$（乃至 $[0, 1)$）上 $g''(A) = -2^{-1/2}(1-A^2)^{-3/2} < 0$ 严格凹，故最小值在端点取得：$g(1/\sqrt{3}) = 2/\sqrt{3}$，而 $g(15/16) = \frac{15}{16} + \frac{\sqrt{62}}{32} > \frac{37}{32} > \frac{2}{\sqrt{3}}$（因 $7^2 < 62$ 且 $3 \cdot 37^2 = 4107 > 4096 = 64^2$）。故 $x \ge 1/\sqrt{3}$ 且 $u \le (1 - \sqrt{2/3})/2 < 92/1000$（因 $3 \cdot 816^2 = 1{,}997{,}568 < 2{,}000{,}000$）。 $\square$

**引理 7（弱魔 2-副本 $X \otimes X = +1$ Bell 放大）。**
对一切 $\eta := \eta(\psi) \in (0, 1/32)$，先以 Clifford $C_0$ 将最近稳定子旋至 $|0\rangle$（$C_0|\psi\rangle = a|0\rangle + b|1\rangle$，$a = \sqrt{1-\eta}, |b|^2 = \eta$）。对两份测 $X \otimes X$（$+1$ 接受，$-1$ 拒绝丢空），施 $U_{\mathrm{Bell}} := \mathrm{SWAP}(H \otimes I)\mathrm{CNOT}_{1\to 2}$ 并以 $Z$ 丢弃第 2 比特。接受分支上第 2 比特确定为 $|0\rangle$，概率 $p = \frac{1+\langle X\rangle^2}{2} \in [\frac{1}{2}, \frac{1}{2}+2\eta(1-\eta)] \subset [\frac{1}{2}, \frac{9}{16})$，输出纯态 $|\psi'\rangle$ 的唯一最近稳定子仍为 $|0\rangle$，且 $\eta' := \eta(\psi') = \frac{2\eta(1-\eta)}{p} \in (3\eta, 4\eta) \subset (0, \frac{1}{8})$。记 $h(u) := u(1+u)$，则 $\frac{p}{2}h(\eta') - h(\eta) \ge \eta^2(1 - 3\eta) > 0$。

*证明。* 直接展开得 $U_{\mathrm{Bell}}\Pi_{XX}(C_0|\psi\rangle)^{\otimes 2} = \bigl(\frac{a^2+b^2}{\sqrt{2}}|0\rangle + \sqrt{2}ab|1\rangle\bigr)\otimes|0\rangle$，其模平方为 $p = \frac{1+\langle X\rangle^2}{2} \in [\frac{1}{2}, \frac{9}{16})$。先记 $|1\rangle$ 权重为候选失真 $\eta_{\mathrm{cand}} := \frac{2\eta(1-\eta)}{p}$，由 $p \in [1/2, 9/16)$ 与 $\eta < 1/32$ 得 $\frac{31}{9}\eta < \eta_{\mathrm{cand}} \le 4\eta(1-\eta) < \frac{1}{8}$，于是 $r_z' = 1 - 2\eta_{\mathrm{cand}} > \frac{3}{4} \implies (r_z')^2 > \frac{9}{16} > 1 - (r_z')^2$，锁定 $|0\rangle$ 为唯一最近稳定子，从而识别 $\eta' = \eta_{\mathrm{cand}}$。最后 $\frac{p}{2}h(\eta') - h(\eta) = \eta((1-\eta)(1+\eta') - (1+\eta)) = \eta(\eta'(1-\eta) - 2\eta) \ge \eta^2(1-3\eta) > 0$。 $\square$

**定理 1（带显式常数 $d_0 = 2^{-23}$ 的普适单比特乘法保真度界）。**
承接 Labib–Russo 定理 1（$c_T = 0.003403$），令 $d_0 := 2^{-23} \approx 1.192 \times 10^{-7}$。对一切 $m \ge 1$、一切异质单比特纯态序列 $|\psi_1\rangle,\dots,|\psi_m\rangle$、一切 $R \ge 1$ 及 $\sigma \in \mathcal{C}_R$，
$$F\!\left(\bigotimes_{j=1}^m |\psi_j\rangle\langle\psi_j|,\,\sigma\right) \le R \prod_{j=1}^m \bigl(1 - d_0\,\eta(\psi_j)(1 + \eta(\psi_j))\bigr) \le R \exp\!\left(-d_0 \sum_{j=1}^m \eta(\psi_j)\right). \tag{4}$$
从而对一切 $\delta \in [0, 1)$，$\log_2 \chi_\delta(\bigotimes_{j=1}^m |\psi_j\rangle) \ge \frac{2^{-23}}{\ln 2}\sum_{j=1}^m \eta(\psi_j) - \log_2\frac{1}{1-\delta^2}$。

*实用尺度说明：* 由于 $d_0 = 2^{-23}$，定理 1 的秩下界仅在 $\sum_{j=1}^m \eta(\psi_j) \gtrsim 2^{23}\ln 2 \approx 5.8 \times 10^6$ 时才给出非平凡下界（$\chi_\delta > 1$）；本文重点在于提供初等、免编码、无门槛的普适指数率，而将 $d_0$ 收紧至接近 $c_T$ 留作第 8 节开放问题。

*证明。* 依引理 3(2) 逐层构造：(0) $\mathcal{F}_0$（$u \le u_3 = 25\times 10^{-8}$，$d_T = 1/750$）；(1–3) 取检查点 $u_0 = \frac{92}{1000} \to u_1 = \frac{365}{10000} \to u_2 = \frac{192}{100000} \to u_3 = \frac{25}{10^8}$，精确有理校验 $u_{\mathrm{out}}(u_0) \approx 0.036440 \le u_1$、$u_{\mathrm{out}}(u_1) \approx 0.001912 \le u_2$、$u_{\mathrm{out}}(u_2) \approx 2.492\times 10^{-7} \le u_3$，且三轮接受概率 $p_1 := p_{\mathrm{acc}}(u_0) > 0.24678$、$p_2 := p_{\mathrm{acc}}(u_1) > 0.57372$、$p_3 := p_{\mathrm{acc}}(u_2) > 0.97158$；三轮 $b=15$ 借引理 5 单调性与 `(R)`–`(G)` 得 $\mathcal{F}_3$ 上一致缺口至少 $d_* := d_T \frac{p_1 p_2 p_3}{15^3} \approx 5.4346\times 10^{-8} > 2^{-25}$；(4) 先将 $\mathcal{F}_3$ 全体缺口放宽至 $d_*$，令 $\mathcal{W}_0 = \{|\psi\rangle\langle\psi| : \eta(\psi) \ge 1/32\}$、$\mathcal{F}_4 := \mathcal{F}_3 \cup (\mathcal{W}_0 \setminus \mathcal{F}_3)$（交点 $|T\rangle\langle T| = \tau(0)$ 已有缺口 $d_*$），由引理 6 获 $d_*$，且因一切单比特纯态均有 $\eta < 1/4 \implies h(\eta) < 5/16 < 1/3$，故 $d_* > 3 d_* h(\eta)$；($4+t$) 弱魔壳层 $\mathcal{W}_t = \{3^{-t}/32 \le \eta < 3^{-(t-1)}/32\}$ 借引理 7（$b=2$）归纳保持 $d(\psi) \ge 3 d_* h(\eta)$。先偏迹丢弃所有 $\eta_j = 0$ 的稳定子因子，余下有限项落入某个有限 $\mathcal{F}_{4+T}$，由精确检验 $3 d_* \approx 1.6304\times 10^{-7} > 2^{-23} = d_0$ 即得 (4)。 $\square$

**注 3（$\eta$ 线性阶最优性、混态延拓与目标稳健性）。**
(1) 小 $\eta$ 线性阶不可改进为在零点附近渐近大于线性的 $\eta^\beta$（$\beta < 1$），因最近稳定子直积已在 $R=1$ 达 $\prod(1-\eta_j) = \exp(-\Theta(\sum\eta_j))$。(2) 凡两最大 Bloch 模长之和 $A_j + B_j > 1$ 的单比特**混态**（经 $O_{24}$ 对齐与 $H$-twirl 化为 $(x, 0, x)$，$x = (A+B)/2 > 1/2$），均可经有限轮 Reichardt 的 Steane $[[7,1,3]]$ $H$-型蒸馏（[27], `arXiv:quant-ph/0411036v1`；$p_{\mathrm{acc}} = (1+14x^4)/64$，$x_{\mathrm{out}} = f(x) = x^3(7+8x^4)/(1+14x^4)$，在 $(1/2, 1/\sqrt{2})$ 上 $f'(x) > 0$ 且 $f(x) > x$，单调收敛至吸引不动点 $1/\sqrt{2}$，该处 $f'(1/\sqrt{2}) = 7/9 < 1$）在有限轮内送入 $x \ge 1/\sqrt{3}$，随后施单个 Clifford $C_T = H S^\dagger H$ 将 $(x, 0, x)$ 对齐至 $\mathcal{F}_3$（$(x, x, 0)$ 轴）；按所需 Steane 轮数分层逐层施用 $b=7$ 闭包（衔接 $b=1$ 的 $C_T$），再以 $b=1$ 添入原混态，即给严格正缺口 $1 - w(\rho) > 0$（注意该缺口随 $x \downarrow 1/2$ 趋零，非一致正下界）。与之相对，落于 $T$-型楔区 $A+B \le 1 < A+B+C$ 的混态处于或低于 Steane 阈值 $A+B = 1$（例如 $(1/2, 1/2, 1/4)$ 恰在阈值 $x = 1/2$ 处有 $f(x) = x$）：楔区内 $(2/5, 2/5, 2/5)$ 在 Bravyi–Kitaev 的 5-to-1 $T$-型蒸馏映射下扩张（[4], `arXiv:quant-ph/0403025`；$x' = (10x^3 - 6x^5)/(1+15x^4) = 1808/4325 > 2/5$），而 $(9/25, 9/25, 9/25)$ 亦在楔区却收缩（$x' = 1050489/3056500 < 9/25$，映照 Campbell–Browne [6] 研究的束缚魔态边界），楔区完整刻画仍开放；另 $1 - \max_s \langle s|\rho|s\rangle$ 非合法混态魔性度量（$I/2$ 取值 $1/2$）。(3) 若 $F(\rho_{\mathrm{act}}, \rho_{\mathrm{id}}) \ge 1 - \varepsilon$，则 $\sqrt{F(\rho_{\mathrm{act}}, \sigma)} \le \sqrt{F(\rho_{\mathrm{id}}, \sigma)} + \sqrt{\varepsilon}$；但以常数权重 $\varepsilon > 0$ 掺混稳定子态（如 $(1-\varepsilon)\rho_{\mathrm{id}} + \varepsilon|0^n\rangle\langle 0^n|$）与 $\mathcal{C}_1$ 重叠至少 $\varepsilon$，会破坏指数保真度界。

---

## 4. 有界块宽纯乘积态的精确充要刻画与相图

**引理 8（块到单比特稳定子提取）。**
对任意 $r$-比特纯态 $|\phi\rangle$（$r \ge 1$，$\Delta := 1 - F_{\mathrm{stab}}(\phi) > 0$），存在 $b = 1$ 物理带旗稳定子仪器，以正概率 $p$ 接受并输出单比特纯态 $|\tilde\psi\rangle$（拒绝丢空）满足 $p\,\eta(\tilde\psi) \ge \Delta / (2^r - 1)$。

*证明。* 以 Clifford $C$ 将最近稳定子旋至 $|0^r\rangle$，展开 $C|\phi\rangle = \sum_x c_x|x\rangle$，在**非零下标** $y \in \mathbb{F}_2^r \setminus \{0\}$ 中取最大质量 $|c_y|^2 \ge \Delta/(2^r - 1)$，以可逆 $\mathbb{F}_2$-线性 CNOT/SWAP $L_y$ 将 $0 \mapsto 0$、$y \mapsto 1 0^{r-1}$（$r=1$ 取 $I$），测第 $2..r$ 比特全 $0$（概率 $p = |c_0|^2 + |c_y|^2$）。若存在更优单比特稳定子 $|s_1\rangle$，将其张量 $|0^{r-1}\rangle$ 后逆变换即推翻 $F_{\mathrm{stab}}(\phi)$ 极值性。故 $\eta(\tilde\psi) = |c_y|^2/p$，$p\eta = |c_y|^2 \ge \Delta/(2^r - 1)$。 $\square$

**定理 2（有界块宽纯乘积态的相图与精确充要刻画）。**
承接 Labib–Russo 定理 1，令 $d_0 := 2^{-23}$：
1. *非渐近普适下界：* 对一切 $m \ge 1$、块宽 $r_j \ge 1$ 的纯块 $|\phi_j\rangle$（$\Delta_j := 1 - F_{\mathrm{stab}}(\phi_j)$）、$R \ge 1$ 与 $\sigma \in \mathcal{C}_R$，
   $$F\!\left(\bigotimes_{j=1}^m |\phi_j\rangle\langle\phi_j|,\,\sigma\right) \le R \exp\!\left(-d_0 \sum_{j=1}^m \frac{\Delta_j}{2^{r_j} - 1}\right), \tag{5}$$
   进而对一切 $\delta \in [0, 1)$，$\log_2 \chi_\delta(\bigotimes_j |\phi_j\rangle) \ge \frac{d_0}{\ln 2}\sum_j \frac{\Delta_j}{2^{r_j}-1} - \log_2\frac{1}{1-\delta^2}$。
2. *Markov 截断上界（匹配指数性判据）：* 若 $r_j \le r$ 且 $A := \sum_{j=1}^m \Delta_j$，对一切 $\delta \in (0, 1)$ 取 $k := \lfloor A/\delta^2 \rfloor$，
   $$\chi_\delta\!\left(\bigotimes_{j=1}^m |\phi_j\rangle\right) \le \sum_{i=0}^{\min(k, m)} \binom{m}{i}(2^r - 1)^i. \tag{6}$$
   当 $k \le m/2$ 时 $\log_2 \chi_\delta \le m\bigl(H_2(k/m) + (k/m)\log_2(2^r - 1)\bigr)$，其中 $H_2(p) := -p\log_2 p - (1-p)\log_2(1-p)$ 且约定 $H_2(0) := 0$。
3. *精确充要二分与相图：* 固定 $r \ge 1$ 与 $\delta \in (0, 1)$，对任意块宽 $\le r$ 的纯乘积序列 $|\Psi_m\rangle = \bigotimes_{j=1}^m |\phi_{m,j}\rangle$（$A_m := \sum_{j=1}^m \Delta(\phi_{m,j})$）：
   - $\limsup \frac{\log_2\chi_\delta(\Psi_m)}{m} > 0 \iff \limsup \frac{A_m}{m} > 0$，且 $\liminf \frac{\log_2\chi_\delta(\Psi_m)}{m} > 0 \iff \liminf \frac{A_m}{m} > 0$；特别地，$\log_2 \chi_\delta(\Psi_m) = \Theta(m) \iff A_m = \Theta(m)$。
   - $A_m = O(1) \implies \chi_\delta(\Psi_m) = \operatorname{poly}(m)$；$A_m = \omega(\log m) \implies \chi_\delta(\Psi_m) = m^{\omega(1)}$。

*拉伸区边界说明：* 定理 2(3) 在指数阈值 $\Theta(m)$ 处给出精确充要刻画；而在中间拉伸区 $\log m \ll A_m \ll m$ 中，下界 $\log_2 \chi_\delta(\Psi_m) = \Omega_r(A_m)$ 与 Markov 上界 $\log_2 \chi_\delta(\Psi_m) = O_r\bigl((A_m/\delta^2)\log(m/A_m)\bigr)$ 之间仍留有 $\log(m/A_m)$ 与 $\delta^{-2}$ 间隙。

*证明。* (1) 对 $S_+ := \{j : \Delta_j > 0\}$ 各块独立施引理 8（$\Delta_j = 0$ 块偏迹丢弃），结合 `(F)` 与定理 1 即得 (5)。(2) 将每块最近稳定子旋至 $|0^{r_j}\rangle$，计算基分布下非零块数 $N_{\mathrm{nz}}$ 满足 $\mathbb{E}[N_{\mathrm{nz}}] = A$，截断保留 $N_{\mathrm{nz}} \le k = \lfloor A/\delta^2\rfloor$ 丢弃平方范数 $\mathbb{P}[N_{\mathrm{nz}} \ge k+1] \le A/(k+1) < \delta^2$，得 (6)；由 $1 = (p+(1-p))^m \ge p^k(1-p)^{m-k}\sum_{i=0}^k\binom{m}{i}$ 得二元熵上界。(3) 由 (1)–(2) 及 $k/m \to 0 \implies H_2(k/m) + (k/m)\log_2(2^r-1) \to 0$（配平凡上界 $rm$）立得。 $\square$

**注 4（与精确秩 $\delta = 0$ 的本质差异）。**
定理 2(3) 的逆命题专属于固定误差 $\delta > 0$；在 $\delta = 0$ 时，Liu–Zhou（`2612.02236v1` Theorems B–C 与 Prop. A.1）证明即使 $\Delta_{m,j} = 2^{-m}$（$m \ge 3, A_m \to 0$）精确秩仍 $\ge 2^{0.0656 m}$。即便不依赖该文，简单的多项式零集论证也表明在 $|0^m\rangle$ 邻域选一般 $|z_j| < 2^{-m}$ 的归一化乘积已达 $\chi_0 = 2^m$ 而 $A_m \le m 4^{-m} \to 0$（亦见 Lovitz–Steffan [19], `arXiv:2110.07781`）。

**命题 1（严格局域仅 $X/Z$ 测量魔性提取）。**
对一切 $r \ge 1$ 与一切 $r$-比特纯非稳定子态 $|\phi\rangle$，存在某比特 $q$ 及对其余 $r-1$ 比特仅用单比特 $\{X, Z\}$ 测量的正概率结果（$r=1$ 为空测量恒等映射），使第 $q$ 比特条件态为单比特纯非稳定子态（零 $Y$ 测量）。

*证明。* 对 $r \ge 1$ 归纳（$r=1$ 平凡）。设 $r \ge 2$ 且反设全部非零 $\{X, Z\}$ 测量结果皆为稳定子态，写 $|\phi\rangle = |0\rangle_1|\psi_0\rangle + |1\rangle_1|\psi_1\rangle$，由归纳假设 $|\psi_0\rangle, |\psi_1\rangle, |\psi_0\rangle \pm |\psi_1\rangle$ 中凡非零者皆为稳定子倍数。若 $|\psi_0\rangle, |\psi_1\rangle$ 线性相关，则 $|\phi\rangle = (c_0|0\rangle + c_1|1\rangle)\otimes|\psi_*\rangle$，在后部支撑点上测 $Z$ 迫使第 1 比特为稳定子，矛盾。若线性独立，则四者皆非零，分析中取 $(r-1)$-比特 Clifford $U$ 令 $U|\psi_0\rangle = \alpha|0^{r-1}\rangle$（$\alpha > 0$）、$U|\psi_1\rangle = \sum_{x \in V} \gamma_x|x\rangle$（$|\gamma_x| = \gamma > 0, |V| = 2^k$）：若 $0 \in V = \operatorname{supp}(U|\psi_1\rangle)$，取非零 $y \in V$，由 $U(|\psi_0\rangle \pm |\psi_1\rangle)$ 平坦性得 $|\alpha \pm \gamma_0| \in \{0, \gamma\}$，与平行四边形恒等式 $\frac{1}{2}(|\alpha+\gamma_0|^2 + |\alpha-\gamma_0|^2) = \alpha^2 + \gamma^2 > \gamma^2$ 矛盾；若 $0 \notin V$，则 $1 + 2^k$ 为 2 幂迫使 $k = 0$、$V = \{y\}$，结合平坦性与 Pauli 交换四次单位根推出 $(I\otimes U)|\phi\rangle = \frac{1}{\sqrt{2}}(|0,0^{r-1}\rangle + \lambda|1,y\rangle)$ 为稳定子态（由 $Z$ 检及 $\lambda X_1\prod_{y_j=1} X_j$ 或 $(-i\lambda)Y_1\prod_{y_j=1} X_j$ 生成），矛盾。 $\square$

---

## 5. 连续时间物理多体淬火与有能隙 1D 基态

**引理 9（2-比特任意纵场 Ising $X/Y$ 提取）。**
对 $|\phi(J, \alpha, \beta)\rangle = e^{-i J Z_1 Z_2 - i \alpha Z_1 - i \beta Z_2}|++\rangle$（$J, \alpha, \beta \in \mathbb{R}$，$\tau := \operatorname{dist}(J, \frac{\pi}{4}\mathbb{Z}) \in [0, \pi/8]$），在比特 1 选 $\{X, Y\}$ 中恰当基与指定结果（概率 $p \ge 1/2$），输出态 $|\tilde\psi\rangle$ 满足
$$p\,\eta(\tilde\psi) \ge \frac{2 - \sqrt{2}}{16}\sin^2(2\tau) \qquad\text{与}\qquad \eta(\tilde\psi) \ge \frac{3 - 2\sqrt{2}}{4}\sin^2(2\tau), \tag{7}$$
且就该单比特 $X/Y$ 测量提取而言，两界在 $J = \tau \downarrow 0, \alpha = \pi/8, \beta = 0$ 时对一切 $p \ge 1/2$ 候选的渐近比值均趋于 $1$。

*证明。* 在比特 1 投影至 $\frac{|0\rangle + e^{i\gamma}|1\rangle}{\sqrt{2}}$（$\gamma \in \{0, -\pi/2, \pi, \pi/2\}$），令 $\varphi := 2\alpha - \gamma \pmod{2\pi}$，得 $p = \frac{1+\cos\varphi\cos 2J}{2}$ 与 $p r_z = -\frac{\sin\varphi\sin 2J}{2}$。在 $\{2\alpha, 2\alpha+\pi/2\}$ 中选使 $s_\varphi := |\sin\varphi| \ge 1/\sqrt{2} \ge c_\varphi := |\cos\varphi|$ 者，必要时加 $\pi$ 使 $\cos\varphi\cos 2J \ge 0$，保证 $p = (1 + c_\varphi v)/2 \ge 1/2$（$u := |\sin 2J|, v := |\cos 2J|$）。令 $s := \sin(2\tau) \in [0, 1/\sqrt{2}]$，偶奇倍 $\frac{\pi}{4}$ 均有 $s \le u \le \sqrt{1-s^2}, v \le 1$，故 $(\sqrt{2}-1)s \le |r_z| \le \sqrt{1-s^2}$，立刻给出 $\eta(\tilde\psi) \ge \min(r_z^2/4, s^2/4) \ge \frac{3-2\sqrt{2}}{4}s^2$。对锐化乘积界按主导轴分情况：若横轴主导（$\max(|r_x|, |r_y|) \ge |r_z|$），则 $\eta(\tilde\psi) \ge r_z^2/4$，故 $p\eta \ge \frac{p r_z^2}{4} = \frac{s_\varphi^2 u^2}{8(1 + c_\varphi v)} \ge \frac{s^2}{8}\cdot\frac{1-c_\varphi^2}{1+c_\varphi} \ge \frac{s^2}{8}\cdot\frac{1/2}{1+1/\sqrt{2}} = \frac{2-\sqrt{2}}{16}s^2$；若 $Z$ 轴主导，则 $\eta = (1-|r_z|)/2 \ge s^2/4$ 且 $p \ge 1/2$，故 $p\eta \ge s^2/8 \ge \frac{2-\sqrt{2}}{16}s^2$（一切 $\tau > 0$ 时严格；在 Clifford 端点 $\tau = 0$ 如 $J = \pi/4, \alpha = 0$ 处 $p = 1/2, |r_z| = 1, \eta = 0$，两侧同为零）。在 $J = \tau \downarrow 0, \alpha = \pi/8, \beta = 0$ 处 $p \to \frac{2+\sqrt{2}}{4}$、$r_y = 0$、$\eta \sim \frac{3-2\sqrt{2}}{4}s^2$，两比值皆趋于 $1$。 $\square$

**定理 3（带权连续多体淬火与有能隙 1D 面积律基态）。**
承接 Labib–Russo 定理 1，令 $d_0 := 2^{-23}$：
1. **(A) 非均匀 2-体对角 Ising 淬火：** 对任意**有限简单图** $G=(V,E)$（多重边先按支撑合并）、耦合 $\{J_e\} \subset \mathbb{R}$ 与纵场 $\{h_v\} \subset \mathbb{R}$，定义演化态 $|\Psi_{\mathrm{Ising}}(G, J, h)\rangle := \exp\bigl(-i\sum_{e=\{u,v\} \in E} J_e Z_u Z_v - i\sum_{v \in V} h_v Z_v\bigr)|+\rangle^{\otimes |V|}$，删去 Clifford 边（$J_e \in \frac{\pi}{4}\mathbb{Z}$）后任取非共振子图 $(V, E_{\mathrm{nr}})$ 的诱导匹配 $M_{\mathrm{im}}$，对一切 $R \ge 1, \sigma \in \mathcal{C}_R$ 有
   $$F(|\Psi_{\mathrm{Ising}}\rangle\langle\Psi_{\mathrm{Ising}}|,\,\sigma) \le R \exp\!\left(-d_0\,\frac{2 - \sqrt{2}}{16}\sum_{e \in M_{\mathrm{im}}} \sin^2\!\left(2\operatorname{dist}\!\left(J_e,\,\frac{\pi}{4}\mathbb{Z}\right)\right)\right). \tag{8}$$
   当非共振子图 $(V, E_{\mathrm{nr}})$ 为开链 $P_N$（存在 $\lfloor(N+1)/3\rfloor$）、环 $C_N$（$\lfloor N/3\rfloor$）、大 2D 方格/砖墙蜂窝（$N/4 - O(\partial)$，含周长边界损失）或最大度 $\Delta$ 子图（$\Omega(|E_{\mathrm{nr}}|/\max(1, \Delta)^2)$）时，对**任意固定 $\delta \in [0, 1)$**（或满足 $-\log_2(1 - \delta_N^2) = o(N)$ 的误差序列），当诱导匹配权和 $\sum_{e\in M_{\mathrm{im}}} \sin^2(2\operatorname{dist}(J_e, \frac{\pi}{4}\mathbb{Z})) = \Omega(N)$（例如有界度图上 $|E_{\mathrm{nr}}| = \Omega(N)$ 且具统一非共振间隔 $\tau_{\min} > 0$）时，给出体积律 $\log_2 \chi_\delta = \Omega(N)$。
   *普通匹配反例与时间一致性红线：* 偶完全图 $K_{2k}$（$J=\pi/8, h=0$）具完美匹配却有周期 4 汉明权相位，精确展开为至多 4 项 $(S^j|+\rangle)^{\otimes N}$（$\chi_0 \le 4$），反驳将任意普通匹配代入同一普适下界（但不宣称诱导匹配是指数秩的必要条件，如无边全场 $\pi/8$ 即得 $|T\rangle^{\otimes N}$）；对时间演化 $J_e = t J_e^{\mathrm{phys}}$，非公度耦合无共同**非零**全共振时刻（均共享 $t=0$），而零场、单位耦合、$m$ 条不交边配固定 $\delta \in (0, 1)$ 时 $t_m = 1/m$ 满足 $\cos^{2m}(1/m)\to 1$ 终致 $\chi_\delta=1$（故**仅就 (8) 右端所提供的统一正指数率而言**须匹配权和保持线性），且 (8) 仅适用对角 Ising 而非一般非对易横场 Ising。
2. **(B) 任意 $r$-体连续时间超图淬火（$r \ge 3$）：** 对 $H = \sum_{S\subseteq V,\, |S|\le r} J_S Z_S$（$Z_\emptyset := I$，同支撑合并），定义 $|\Psi_{\mathrm{hyp}}\rangle := e^{-iH}|+\rangle^{\otimes |V|}$，对任意强匹配 $M_{\mathrm{sm}}$（互不相交 $r$-超边，且无其他 $|S|\ge 1$ 非零项同时交两选块），对一切 $R \ge 1, \sigma \in \mathcal{C}_R$ 有
   $$F(|\Psi_{\mathrm{hyp}}\rangle\langle\Psi_{\mathrm{hyp}}|,\,\sigma) \le R \exp\!\left(-\frac{d_0}{(2^r - 1)\,2^{2r-1}}\sum_{e \in M_{\mathrm{sm}}} \sin^2(2^{r-1} J_e)\right). \tag{9}$$
   仅知顶阶耦合 $J_e$（允许任意调低阶项）时的精确共振障碍为 $\frac{\pi}{2^{r-1}}\mathbb{Z}$：对任意 $r \ge 3$ 与 $J \in \frac{\pi}{2^{r-1}}\mathbb{Z}$，$H = (-1)^r J\prod_{j=1}^r(I - Z_j)$ 顶阶系数为 $J$ 却仅具 $\{0, (-1)^r 2^r J\} \subset 2\pi\mathbb{Z}$ 本征值，致 $e^{-iH} = I$（如 $r=4, J=\pi/8$）。
3. **(C) 有能隙 1D 面积律基态（与乘积态 Clifford 等价）：** 对一切 $N \ge 3$ 与 $\theta \in \mathbb{R}$，$H_N(\theta) = U_N(\theta)(-\sum_{j=1}^N X_j)U_N(\theta)^\dagger$（$U_N(\theta) = (\prod_{j=1}^N e^{-i\theta Z_j})(\prod_{j=1}^N \mathrm{CZ}_{j,j+1})$，指标模 $N$）3-局域、无阻挫、精确能隙 $\Delta_{\mathrm{gap}} = 2$，其唯一基态 $|\Psi_N(\theta)\rangle = U_N(\theta)|+\rangle^{\otimes N}$ 经深度 2 的 $\mathrm{CZ}$ 层与单比特乘积态 $(e^{-i\theta Z}|+\rangle)^{\otimes N}$ Clifford 等价，因而为定理 1 的直接推论（亦见多体与 MPS 非稳定子性研究 [17, 14]），满足：对一切 $R \ge 1$ 与 $\sigma \in \mathcal{C}_R$，直接逆掉 $\prod\mathrm{CZ}$ 保留全部 $N$ 比特得 $F \le R\exp(-d_0 N (1 - \max(|\cos 2\theta|,|\sin 2\theta|))/2)$，特别对固定 $\theta \notin \frac{\pi}{4}\mathbb{Z}$（或一致远离 $\frac{\pi}{4}\mathbb{Z}$）与固定 $\delta \in [0, 1)$ 有 $\log_2 \chi_\delta = \Theta(N)$（而 $\theta \in \frac{\pi}{4}\mathbb{Z}$ 时为稳定子态）。其具有精确键维 $D=2$ 周期 MPS $A^x_{ab} = 2^{-1/2} e^{-i\theta(-1)^x}\delta_{a,x}(-1)^{xb}$，一切**连续区间**纠缠熵 $\le 2$ bits（经典易收缩，指数稳定子秩不蕴含经典模拟困难），但 $N=2\ell$ 偶环交错奇偶二分由 $I_\ell + \mathrm{shift}_\ell$ 得精确纠缠熵 $\ell - 1$ bits（$N=8$ 为 $3$ bits）。任意**有界度图**上的局域对角酉共轭母哈密顿量 $H_J = U_{\mathrm{Ising}}(J)(-\sum_v X_v)U_{\mathrm{Ising}}(J)^\dagger$ 同理给出有界局域性、无阻挫、能隙为 $2$ 且唯一基态继承 (8) 的模型。

*证明。* **(A)** 先以 Clifford 逆掉所有 Clifford 边，构造单个复合带旗仪器：在 $V(M_{\mathrm{im}})$ 外部测 $Z$（得 $z$）后在每条边上条件独立运行引理 9，因诱导性隔离各块，单次套用 `(F)` 与定理 1 即得 (8)；$K_{2k}$ 中 $w \mapsto w+4$ 使 $((N-2w)^2 - N)/2$ 平移 $16(w-k+2) \equiv 0 \pmod{16}$，4 点 DFT 得 $\chi_0 \le 4$。**(B)** 外测 $Z$ 后每块得平坦相位态 $|\phi_{e,z}\rangle = 2^{-r/2}\sum_x u_x|x\rangle$，交替立方体相位积 $\Phi(\phi) := \prod_x u_x^{(-1)^{|x|}} = e^{-i 2^r J_e}$ 消去一切真子集低阶项；对任意全支撑稳定子态 $|s\rangle = 2^{-r/2}\sum_x v_x|x\rangle$（$r \ge 3$，$|v_x| = 1$），其稳定子群由 $r$ 个对易厄米 $X$-生成元 $P_j = \epsilon_j X_j Z^{b^{(j)}}$ 唯一生成（$B_{jk} := b^{(j)}_k = B_{kj}$，$\bar\epsilon_j(-1)^{B_{jj}} = \epsilon_j$），唯一锁定次数 $\le 2$ 的相位多项式 $v_x = v_0\,i^{\ell(x) + 2 q(x)}$，其中 $\ell(x) = \sum_j a_j x_j$（$i^{a_j} = \epsilon_j$）、$q(x) = \sum_{j < k} B_{jk} x_j x_k$（对应 $|+\rangle^{\otimes r}$ 上对角 $\{Z, S, \mathrm{CZ}\}$ 标准形）；因 $r \ge 3$，每个一次或二次单项式均至少漏掉一个坐标 $m$，将 $x$ 与 $x \oplus e_m$ 配对使 $r$-阶交替立方体和恒为零，故 $\Phi(|s\rangle) = i^0 = 1$。取极大化 $F = |\langle s|\phi_{e,z}\rangle|^2 = 1 - \Delta$ 的最优稳定子 $|s\rangle$：若非满支撑则 Cauchy–Schwarz 给 $F \le 1/2 \implies \Delta \ge 1/2$；若满支撑，先调全局相位使 $\langle s|\phi_{e,z}\rangle = \sqrt{F} \ge 0$，则 $\sum_x |u_x - v_x|^2 = 2^{r+1}(1-\sqrt{F}) \le 2^{r+1}\Delta$，望远镜与 Cauchy–Schwarz 给 $2|\sin(2^{r-1}J_e)| = |\Phi(\phi_{e,z}) - \Phi(s)| \le 2^r\sqrt{2\Delta} \implies \Delta \ge \sin^2(2^{r-1}J_e)/2^{2r-1}$。将外测与逐块提取（对 $\Delta(\phi_{e,z}) > 0$ 块用引理 8，对 $\Delta(\phi_{e,z}) = 0$ 块直接偏迹丢弃，其因子 $1$ 与此时 $\sin(2^{r-1} J_e) = 0$ 匹配）合成单个 `(F)` 仪器即得 (9)。**(C)** 逆 $\prod\mathrm{CZ}$ 得 $(e^{-i\theta Z}|+\rangle)^{\otimes N}$，Bloch 向量为 $(\cos 2\theta, +\sin 2\theta, 0)$（$\theta=\pi/4$ 即 $|+i\rangle$）；直接矩阵求迹验证 MPS 振幅；$I_\ell + \mathrm{shift}_\ell$ 核为一维 $\langle\mathbf{1}_\ell\rangle$，得 $\mathbb{F}_2$-秩 $\ell - 1$。 $\square$

---

## 6. 自适应后选择非 Clifford 门数下界与 Haar 平均 Choi 定理

### 6.1 运行模型与由秩导出的门数下界

考虑干净稳定子起步（或经典混合）、任意干净稳定子辅助、Clifford 门、自适应 Pauli 测量、离散或连续可测经典随机、丢线/重置、非 Clifford 门族 $\mathcal{G} \in \{\{T\}, \{R_Z(\theta)\}, \{R_P(\theta)\}, \mathcal{U}_1, \mathcal{U}_r\}$（$R_Z(\theta) = e^{-i\theta Z}$、$R_P(\theta) = e^{-i\theta P}$ 为任意多比特 Pauli 旋转、$\mathcal{U}_1/\mathcal{U}_r$ 为全体 1-比特/固定 $r$-比特酉门）及任意正概率可测后选择 $\mathbb{P}(A) > 0$（含几乎必然有限终止 RUS 与有界成本输出迹范数极限）。在每条终止接受轨迹 $y \in A$（将丢弃量子线虚拟按 $Z$-基投影但不对虚拟结果额外后选）作 $t(y)$ 次 $\mathcal{G}$ 调用时，由 $2|T\rangle^{\otimes 2} = (|00\rangle + i|11\rangle) + \zeta(|01\rangle + |10\rangle)$ 及 Pauli 展开（$2, 2, 4, 4^r$ 项），记 $\mathbf{1}_T := \mathbf{1}[\mathcal{G} = \{T\}]$ 且依次取 $\kappa_{\mathcal{G}} = 1/2, 1, 1, 2, 2r$ 对应 $\mathcal{G} = \{T\}, \{R_Z(\theta)\}, \{R_P(\theta)\}, \mathcal{U}_1, \mathcal{U}_r$，每条轨迹满足 $\chi(\phi_y) \le 2^{\kappa_{\mathcal{G}} t(y) + \mathbf{1}_T/2}$。

**推论 1（由秩导出的自适应后选择门数下界）。**
设 $|\Psi\rangle$ 对**一切** $R \ge 1$ 与**一切** $\sigma \in \mathcal{C}_R$ 满足 $F(|\Psi\rangle\langle\Psi|, \sigma) \le R\,2^{-B}$，若 $\mathbb{P}(A) > 0$ 的自适应后选择 $\mathcal{G}$-协议输出 $\rho_{\mathrm{acc}}$ 达成条件保真度 $F(|\Psi\rangle\langle\Psi|, \rho_{\mathrm{acc}}) \ge F_0 > 0$（特别地，迹距 $D_{\mathrm{tr}} \le 1 - F_0$ 充分但不等价，因 $F = 1/2$ 纯态有 $D_{\mathrm{tr}} = 1/\sqrt{2} > 1/2$）：(1) 若 $\mathbb{P}$-几乎处处 $t(y) \le t_{\max}$，则 $\kappa_{\mathcal{G}} t_{\max} \ge B - \log_2(1/F_0) - \mathbf{1}_T/2$；(2) 无一致上界时，令 $t_0 := (B - \log_2(2/F_0) - \mathbf{1}_T/2)/\kappa_{\mathcal{G}} > 0$，条件期望满足 $\mathbb{E}[t \mid A] \ge \frac{F_0}{2 - F_0} t_0$（无成本变量的状态极限情形按实现序列下极限 $\liminf$ 理解）。

*证明。* (1) $\rho_{\mathrm{acc}} \in \mathcal{C}_{R_{\max}}$（$R_{\max} := 2^{\kappa_{\mathcal{G}} t_{\max} + \mathbf{1}_T/2}$，有限维紧集），故 $F_0 \le R_{\max} 2^{-B}$。(2) 按 $t(y) \le t_0$ 与 $> t_0$ 切分 $A$（后者条件概率记 $\alpha := \mathbb{P}(A_{>})/\mathbb{P}(A)$），得 $F_0 \le (1-\alpha)(F_0/2) + \alpha \implies \alpha \ge F_0/(2-F_0)$ 与 $\mathbb{E}[t \mid A] \ge \alpha t_0$。 $\square$

### 6.2 完全免除 Labib–Russo 的稳定子零度证明

自适应后选择门数下界完全不依赖 Labib–Russo（但零度绝不能反推近似稳定子秩，因两项稳定子叠加即可满零度）。

**定理 4（自洽免 LR 的零度自适应后选择门数界）。**
记纯态稳定子零度 $\nu(\phi) := n - \dim_{\mathbb{F}_2} S(\phi)$，依次令 $a_{\mathcal{G}} = 1, 1, 1, 2, 2r$ 对应 $\mathcal{G} = \{T\}, \{R_Z(\theta)\}, \{R_P(\theta)\}, \mathcal{U}_1, \mathcal{U}_r$：
1. 沿任意终止轨迹 $y$（含虚拟 $Z$-丢线），$\nu(\phi_y) \le a_{\mathcal{G}} t(y)$。
2. 对 $\ell$ 个至多 $r$-比特纯块（每块非恒等 Pauli 期望模 $\le \mu < 1$）与具 $s = n - \nu(\phi)$ 独立稳定子的比较态 $|\phi\rangle$，有
   $$|\langle\Psi|\phi\rangle|^2 \le 2^{-s}\sum_{h=0}^s \binom{s}{h}\mu^{h/(2r)} = \left(\frac{1 + \mu^{1/(2r)}}{2}\right)^s. \tag{10}$$
3. 对任意固定 $r$-比特纯态 $|\xi\rangle$（$\nu(\xi) > 0$），令 $L := m\nu(\xi)$、$\mu := \max_{P\ne I}|\langle\xi'|P|\xi'\rangle| < 1$（$|\xi'\rangle$ 为其 $\nu(\xi)$-比特无稳定子核）及 $q := \frac{1 + \mu^{1/(2\nu(\xi))}}{2} \in (1/2, 1)$，制备 $|\xi\rangle^{\otimes m}$ 至条件保真度 $F_0 > 0$ 满足：
   - *最坏接受代价：* $a_{\mathcal{G}} t_{\max} \ge L - \frac{\log(1/F_0)}{\log(1/q)} = m\nu(\xi) - O_{\xi, F_0}(1)$。
   - *条件期望代价（首项最优弦界）：* 对固定 $F_0 > 0$，有 $a_{\mathcal{G}}\mathbb{E}[t \mid A] \ge L\,\frac{(F_0 - q^L)_+}{1 - q^L} = F_0\,m\nu(\xi) - o_{\xi, F_0}(1)$。系数 $F_0$ 一般不可去：抛偏置硬币以概率 $F_0$ 精确制备 $|T\rangle^{\otimes m}$（$m$ 门）、概率 $1 - F_0$ 输出 $|0^m\rangle$（$0$ 门），即达保真度 $\ge F_0$ 而 $\mathbb{E}[t \mid A] = F_0 m$。

   配合引理 8–9 带旗提取（旗中保留完整成功子集 $W$ 与必要外测结果 $z$，在好旗 $|W| \ge M := \lfloor p_{\min} m/2\rfloor$ 上选前 $M$ 个成功块、按旗做 Cauchy–Schwarz），同样完全免 LR 证得具一致 $p_{\min}, \eta_{\min} > 0$ 且有 $m$ 个可独立提取块的乘积、Ising 与旋转团簇族的 $\Omega(m)$ 最坏与期望门数下界。

*证明。* (1) 辅助、Clifford、Pauli 测量与虚拟 $Z$-丢线均不增 $\nu$；任何 $R_P(\theta)$ 对易子群是单个辛线性泛函核（余维 $\le 1$），一般 $g$-比特门保持支撑上全 $I$ 子群（余维 $\le 2g$）。(2) 由 $\Pi_G = 2^{-s}\sum_{g\in G} g$ 及 $G$（对应 $\mathbb{F}_2^{2n}$ 中 $s$ 维各向同性标签子空间）在 $s$ 个主元位上均匀独立，汉明权 $h$ 至少触及 $h/(2r)$ 块，得 (10)。(3) 逐块 Clifford 剥离 $r - \nu(\xi)$ 干净位得每条细轨迹 $F_y \le q^{(L - a_{\mathcal{G}} t_y)_+}$，直接给最坏界；在 $[0, L]$ 上凸函数 $x \mapsto q^{L-x}$ 不超端点弦 $q^L + (1-q^L)x/L$（在 $x > L$ 弦已 $> 1 \ge F_y$），故 $F_y \le q^L + (1-q^L)\frac{a_{\mathcal{G}} t_y}{L}$，取条件期望得弦界。

*异质带旗延拓（免 LR）：* 涵盖有界块乘积、Ising、固定 $r$-体强匹配超图与旋转团簇（固定 $F_0 > 0$ 且对每个正概率外测结果 $z$ 具一致下限 $p_{\min}, \eta_{\min} > 0$，超图在条件于 $z$ 后逐块用引理 8），保留完整旗 $f := (z, W)$ 并设 $M := \lfloor p_{\min} m/2\rfloor$（设 $M \ge 1$；$M = 0$ 时退回平凡界 $0$）。好旗（$|W| \ge M$）留前 $M$ 块（$q_1 = \frac{1+\sqrt{1-2\eta_{\min}}}{2} < 1$），坏旗（$|W| < M$）丢弃其余比特并以 $F_f \le 1$ 上界。条件于每个固定 $z$，各块接受示性变量 $\mathbf{1}[j \in W]$（$j = 1,\dots,m$）相互独立且成功概率 $\ge p_{\min}$，故可对每个 $z$ 独立施用 Hoeffding 不等式得 $\mathbb{P}[|W| < M \mid z] \le e^{-m p_{\min}^2/2}$，平均后 $\sum_{f\text{ 坏}} p_f \le e^{-m p_{\min}^2/2} =: \varepsilon$。由于比较态条件于旗 $f$ 的各纯态分量均保持零度 $\le a_{\mathcal{G}} t_y$，由引理 2(2)–(3) 与跨旗 Cauchy–Schwarz 得
$$F_y \le \left(\sum_f \sqrt{p_f q_f F_f}\right)^2 \le \left(\sum_f q_f\right)\left(\sum_f p_f F_f\right) = \sum_{f\text{ 好}} p_f F_f + \sum_{f\text{ 坏}} p_f F_f \le q_1^{(M - a_{\mathcal{G}} t_y)_+} + \varepsilon,$$
完全独立于 `LR26` 同步推出最坏与期望 $\Omega(m)$ 界。 $\square$

### 6.3 自洽见证引理与未加权 Haar 平均 Choi 酉合成下界

因输入依赖后选择导致归一化通道通常非线性（如滤波 $\operatorname{diag}(1, 1/2)$ 固定 $|0\rangle, |1\rangle$ 却把 $I/2$ 映至 $\operatorname{diag}(4/5, 1/5)$），本文直接针对线性保迹不增 CP 成功子通道 $\mathcal{A}(\rho) = \sum_i A_i \rho A_i^\dagger$（$M = \sum A_i^\dagger A_i \le I$，$\bar{p} = \operatorname{Tr}(M)/d > 0$）立论。

稳定子理论中“保持稳定子态集合的酉算符必为 Clifford”属经典常识（folklore）；为求自洽完整，此处给出简短直接证明。

**引理 10（自洽非 Clifford 酉见证引理）。**
任意非 Clifford $r$-比特酉算符 $V \in U(2^r)$ 必将某个 $r$-比特稳定子态映成非稳定子态，从而其归一化 Choi 态 $|\Phi_V\rangle = (I \otimes V)|\Phi^+\rangle^{\otimes r}$ 亦为非稳定子态。

*证明。* 反设 $V$ 保稳定子态，左乘 Clifford 化为 $W|0^r\rangle = |0^r\rangle$。由 $|0^r\rangle + W|x\rangle$ 支撑大小 $1 + 2^k$ 迫使 $W|x\rangle = \lambda_x|\pi(x)\rangle$（$\lambda_x \in \{\pm 1, \pm i\}$），再由四点态迫使 $\pi \in \mathrm{GL}(r, \mathbb{F}_2)$；消去 $C_\pi^{-1}$ 得对角酉 $U = \operatorname{diag}(\lambda_x)$，满支撑稳定子态 $U|+\rangle^{\otimes r}$ 的唯一 $X$-生成元 $P_j$ 满足 $U X_j U^\dagger = P_j, U Z_j U^\dagger = Z_j$，故 $V$ 为 Clifford，矛盾。若 $|\Phi_V\rangle$ 为稳定子，因系统侧与参考侧约化边缘态**均全混**（排除纯系统或纯参考稳定子），其 $2r$ 个生成元将任意参考 Pauli $P^T$ 映至唯一系统 Pauli $Q$，迫使 $V P V^\dagger \propto Q$，亦矛盾。 $\square$

**定理 5（未加权 Haar 平均 Choi 酉合成下界）。**
设目标酉 $W \in U(d)$（$d = 2^n \ge 2$），成功子通道 $\mathcal{A}$ 满足 $M = \sum_i A_i^\dagger A_i \le I$、$\bar{p} = \operatorname{Tr}(M)/d > 0$。对满足 $\langle\psi|M|\psi\rangle > 0$ 的纯输入 $|\psi\rangle$（在 Haar 零测集 $\ker M$ 上补定义 $f = 0$），记 $f(\psi) := \langle W\psi|\mathcal{A}(|\psi\rangle\langle\psi|)|W\psi\rangle/\langle\psi|M|\psi\rangle$、$X(\psi) := \langle\psi|M|\psi\rangle/\bar{p}$ 与归一化 Choi 平方保真度 $F_e := \frac{1}{d^2\bar{p}}\sum_i |\operatorname{Tr}(W^\dagger A_i)|^2$：
1. *精确 Haar 2-设计恒等式：*
   $$\mathbb{E}_{\psi\sim\mathrm{Haar}}[X(\psi)\,f(\psi)] = \frac{1 + d F_e}{d + 1}. \tag{11}$$
   *（式 (11) 是 Horodecki–Horodecki–Horodecki [13] 与 Nielsen [24] 经典保迹平均门保真度恒等式 $F_{\mathrm{avg}} = (d F_e + 1)/(d + 1)$ 在输入依赖后选择下的接受率加权推广，$M = I$ 时自动还原。）*
2. *未加权 Haar 平均界（无均匀成功率假设）：* 若 $\mathbb{E}_{\psi\sim\mathrm{Haar}}[f(\psi)] \ge F_0 > 0$，则
   $$\frac{1 + d F_e}{d + 1} \ge \frac{F_0^2}{2}, \qquad\text{故对一切 } d \ge \frac{4}{F_0^2},\quad F_e \ge \frac{F_0^2}{4}. \tag{12}$$
3. *酉合成推论（在线性 Choi 资源前提下）：* 固定与 $m$ 无关的 $F_0 > 0$ 且设 $d = 2^n \ge 4/F_0^2$。向 $\mathrm{id} \otimes \mathcal{A}$ 输入免费稳定子态 $|\Phi^+\rangle^{\otimes n}$ 可制得保真度 $F_e \ge F_0^2/4$ 的归一化 Choi 态。因此，只要目标 Choi 态满足下列线性资源前提之一，任何达成未加权 Haar 平均保真度 $F_0 > 0$ 的自适应后选择 $\mathcal{G}$-协议均须 $\Omega(m)$ 非 Clifford 门——按最坏接受轨迹代价 $t_{\max}$ 或**在最大纠缠 Bell 输入 $|\Phi^+\rangle^{\otimes n}$ 上的条件期望代价**计量（非不加权的逐输入条件期望），由推论 1 或免 LR 定理 4 即得：
   - *(a)* $W = \bigotimes_{j=1}^m V_j$ 为有界块宽乘积酉（$r_j \le r = O(1)$，每块 Choi 态 $|\Phi_{V_j}\rangle$ 宽 $2r_j \le 2r$ 比特）且 $\sum_{j=1}^m \Delta(\Phi_{V_j}) = \Omega(m)$（特别地，任意固定非 Clifford 门 $V \in U(2^r)$ 的重复幂 $V^{\otimes m}$ 由引理 10 满足）；或
   - *(b)* $W = W_{\mathrm{diag}}$ 为对角 Ising 或固定 $r$-体超图演化，具备 $m$ 块诱导匹配（如 (8)）或强 $r$-匹配（如 (9)）使其加权资源和为 $\Omega(m)$（因 $|\Phi_{W_{\mathrm{diag}}}\rangle$ 经逐对 CNOT Clifford 等价于 $W_{\mathrm{diag}}|+\rangle^{\otimes n}\otimes|0\rangle^{\otimes n}$）。

   *仅逐块非 Clifford 不足（以及线性资源和的充分非必要性）：* 仅要求每块 $V_j$ 非 Clifford 并不蕴含 $\Omega(m)$ 门——取 $V_{m,j} = e^{-i\theta_m Z}$、$\theta_m = 2\arctan(1/(2m^2))$，零门恒等协议即可达 $F_e = \cos^{2m}\theta_m > 1 - m^{-3}$ 且 Haar 平均保真度趋于 $1$。反之，条件 (a)–(b) 对线性门数下界是**充分而非必要**的：取 $F_0 = 1/2$、$m \ge 64$ 及 $W_m = V_m^{\otimes m}$（$V_m = e^{-i(3/\sqrt{m})Z}$），其总 Choi 失真 $\sum_{j=1}^m \Delta(\Phi_{V_m}) = m\sin^2(3/\sqrt{m}) \to 9 = O(1)$（故定理 2(2) 对固定正误差仅给多项式近似秩上界），但在剥离稳定子腿后直接套用有限 $m$ 零度弦界 (10) 得 $\mu_m = \cos(6/\sqrt{m})$、$q_m = (1 + \sqrt{\mu_m})/2$ 且 $q_m^m \to e^{-9/2} < 1/16 \le F_e$，仍证出线性门数下界 $\liminf_m \frac{a_{\mathcal{G}}\mathbb{E}[t \mid A, \mathrm{Bell}]}{m} \ge \frac{1/16 - e^{-9/2}}{1 - e^{-9/2}} > 0.0519$（展示出固定正误差亚指数秩与线性自适应门数之间的真实分离）。

*证明。* (1) 将 $\mathbb{E}[|\psi\rangle\langle\psi|^{\otimes 2}] = \frac{I+\mathrm{SWAP}}{d(d+1)}$ 与 $W^\dagger A_i \otimes A_i^\dagger W$ 收缩立得 (11)。(2) 对角化 $M/(d\bar{p}) = \sum_j \lambda_j |e_j\rangle\langle e_j|$ 将 $X = \sum_j \lambda_j Y_j$ 写为 $Y_j := d|\langle e_j|\psi\rangle|^2$（其中 $Y_j/d \sim \mathrm{Beta}(1, d-1)$，缩放边缘密度 $g_d(y) = \frac{d-1}{d}(1-y/d)^{d-2} \le 1$）之凸组合，由凸性 $\mathbb{E}[(u-X)_+] \le \mathbb{E}[(u-Y)_+] = u - 1 + (1-u/d)^d \le u^2/2$，在 $Xf \ge uf - (u-X)_+$ 取 $u = F_0$ 求期望即得 (12)。(3) 对 $|\Phi_W\rangle$ 套推论 1 或定理 4（免 LR 证明中由有界性 $\Delta \le 1$ 从线性总和中抽出线性比例一致离零子列；情形 (b) 用逐对 CNOT 剥离 $|0\rangle^{\otimes n}$）。 $\square$

**注 5（紧性诚实边界）。**
普遍紧性不成立：在 $m$ 条不交非共振 Ising 边外另加 $m^2$ 个场强 $\pi/8$ 的孤立比特，最大诱导匹配仍为 $m$，却需 $\Omega(m^2)$ 门；且 $F_0 = 1$ 时一般（几乎所有）连续角在有限 Clifford+$T$ 下不可达（离散角如 $\pi/8$ 当然可达）。以下子族可证紧性 $\Theta_r(m)$：固定正误差 $\varepsilon > 0$（足以保证正保真度 $F_0 > 0$）的有界重复族 $|\xi\rangle^{\otimes m}$、$V^{\otimes m}$（固定非稳定子/非 Clifford）在连续门集 $\{R_Z(\theta)\}, \{R_P(\theta)\}, \mathcal{U}_1, \mathcal{U}_r$ 下平凡具 $O_r(m)$ 上界，而在离散 Clifford+$T$ 下亦由 Gosset–Kothari–Wu [10]（*Quantum* **10**, 2168 (2026), Theorem 1.4）匹配：对任意固定单比特酉 $U$，借辅助比特可将 $U^{\otimes m}$ 以 $O(m + \log(1/\varepsilon))$ 个 $T$ 门合成为误差 $\varepsilon$（经 Euler 分解成相同单比特对角层并按 Hamming 权重集体合成，严格超越逐份 $O(m\log(m/\varepsilon))$；将任意固定 $r$-比特 $V$ 拆成 $O_r(1)$ 层相同单比特酉与 CNOT 即给 $V^{\otimes m}$ 与 $|\xi\rangle^{\otimes m}$ 的 $O_r(m + \log(1/\varepsilon))$ 上界）；此外，配以相应 $\Omega(m)$ 下界的稀疏（$|V|+|E|=O(m)$）连续 $R_Z$ 电路同样为紧 $\Theta(m)$。

---

## 7. 零依赖纯精确计算验证与可复现性

下文明确列出的有限实例、有理检查点、分圆环反例与指定代数子式（且**仅限**这些列出的有限实例；所有解析推论、普遍性量词、输入建模与未列特例由第 2–6 节正文证明负责）均由冻结零第三方依赖脚本 `code/verify_paper5_approximate_rank.py`（`SHA-256: 71976ca698767276b1719ec6dc60e1dacd3c6de4adace07f1f277c676617710e`）独立复核：仅用 Python 3.10+ 标准库全程精确 `int`/`Fraction`/分圆环运算，内置静态 AST 语法/导入护栏（禁 `float`/`complex`/`Decimal` 字面量、禁名、第三方导入，直接拦截两侧均由整数/布尔字面量经一元 `+`、`-`、`~` 与二元 `+`、`-`、`*`、`//`、`%`、`<<`、`>>`、`|`、`&`、`^`、`**` 构成的常量真除 `/`，以及右子树指数属该语法且求值为负或在右子树求值期间超出有界求值限额［内部移位/幂指数超出 $[0, 64]$、中间位宽 $> 1024$ 含内部乘幂保守位宽预估、或除零/模零；不限制最终非负外层指数为 $64$］的 `**`；仅匹配上述语法常量形态而非完整静态类型证明，并在端点与统一级数终值处辅以运行期 `Fraction` 类型校验），`-O` 拒绝运行，精确锁定 `550` 项覆盖键（`audit_log == required_keys`），在 Python 3.12.3 `python3 -B -W error` 下约 `0.2s` 全绿通过（涵盖：$O_{24}$ 24/24 与 $4107 > 4096$；BK-15 缩短 $\mathrm{RM}(1,4)$ 32,768 错串/16 独立插值点/8 例独立表传态/完全平方导数/锁定检查点 $u_0=23/250 \to u_1=73/2000 \to u_2=6/3125 \to u_3=1/4000000$/紧指数夹界 $2^{16}$ 败而 $2^{17}$ 成/$8388608\,d_0=1$ 与 $8388608\cdot 3 p_1 p_2 p_3 > 750\cdot 15^3$；Steane 64 对与判别式 $-15228$ 及 5-比特码有理检查点 $2/5 \mapsto 1808/4325 > 2/5, 9/25 \mapsto 1050489/3056500 < 9/25$；弱魔 188 独特有理点；512 独特 8-维全支撑 3-比特稳定子射线 $\Phi = 1$［直接由实际坐标验模 4 偶二阶差分与零三阶交替差分独立锁定稳定子成员资格］及共用同一交替积求值器的 8-维 3-比特非稳定子 $\Phi=-1$［普通积 $+1$］负对照、Walsh $r=3,4,5$、$r \in \{3,4,5,6\}$ 格点恒等反例、$K_{4,6,8}$ 逐边独立求和秩 $\le 4$、$\theta=\pi/8$ 的 $N=4,6$ $D=2$ MPS 与交错切 $\mathbb{F}_2$-秩；Ising 锐化 $(2-\sqrt{2})/16$ 288 独特配置、$J=\pi/4, \alpha=0$ 端点及 $\mathbb{Q}[\sqrt{2}]$ 锐性比值恒等式；从 2-/3-比特输入态向量直接投影且显式锁定全部输入坐标［含 $|\mathrm{CCZ}\rangle$ 全部 8 个振幅及逐项收缩检验］与有符号 Bloch 向量的 $X/Z$ 局域提取含 $\mathrm{GHZ}_3$ 全部 16 组唯一有序实 $\{Z_\pm, X_\pm\}$ 对 14 非零+2 零结果；由独立单比特 $|T\rangle$ 相位构造的 $2|T\rangle^{\otimes 2}$ 稳定子检验；有限矩阵 Haar-Choi 二阶矩收缩与直接由原 $W, A$ 计算 $\operatorname{Tr}(W^\dagger A)$、边缘多项式铰链积分，以及定理 5(3) 两个标度例：$m \in \{8,32,128\}$ 上精确 $F_e = \cos^{2m}\theta_m = (1-\sin^2\theta_m)^m$，与 $m \in \{64,256,4096\}$ 经完全平方上界 $\cos x < (1-x^2/4)^2$ 及附独立反向 Horner 求值与精确有理倒数锁的全 $m \ge 64$ 统一级数证书）。

---

## 8. 局限与开放问题

1. **非对易多体动力学与热态：** 定理 3(A)–(B) 涵括对角 Ising 与超图演化，定理 3(C) 涵括局域对角酉共轭母哈密顿量；将指数级近似稳定子秩延拓至非对易横场 Ising 淬火及有限温 Gibbs 态仍为开放问题。
2. **进一步收紧常数 $d_0$：** 将注 2 的 Hölder–Rényi 基层与更高码率 $[[n, k, d]]$ 蒸馏结合进规则 `(R)`，有望显著缩小 $d_0 = 2^{-23}$ 与 $c_T = 0.003403$ 间的常数间隙。
3. **混态完整充要刻画：** 将定理 2 推广至稳定子八面体外部（特别是 $T$-型楔区 $A+B \le 1 < A+B+C$ 及其束缚魔态边界 [6]）的一切异质混态乘积，并厘清其与魔性稳健度（robustness of magic [12]）及混态稳定子延展（stabilizer extent [1, 30]）的精确关系。

---

## 参考文献

[1] S. Bravyi, D. Browne, P. Calpin, E. Campbell, D. Gosset, M. Howard, *Simulation of quantum circuits by low-rank stabilizer decompositions*, *Quantum* **3**, 181 (2019), `arXiv:1808.00128`.  
[2] M. Beverland, E. Campbell, M. Howard, V. Kliuchnikov, *Lower bounds on the non-Clifford resources for quantum computations*, *Quantum Sci. Technol.* **5**, 035009 (2020), `arXiv:1904.01124`.  
[3] S. Bravyi, D. Gosset, *Improved classical simulation of quantum circuits dominated by Clifford gates*, *Phys. Rev. Lett.* **116**, 250501 (2016), `arXiv:1601.07601`.  
[4] S. Bravyi, A. Kitaev, *Universal quantum computation with ideal Clifford gates and noisy ancillas*, *Phys. Rev. A* **71**, 022316 (2005), `arXiv:quant-ph/0403025`.  
[5] S. Bravyi, G. Smith, J. A. Smolin, *Trading classical and quantum computational resources*, *Phys. Rev. X* **6**, 021043 (2016), `arXiv:1506.01396`.  
[6] E. T. Campbell, D. E. Browne, *Bound states for magic state distillation in fault-tolerant quantum computation*, *Phys. Rev. Lett.* **104**, 030503 (2010), `arXiv:0908.0836`.  
[7] Coglib Research Group, *Exact Thermodynamic-Limit 2-Adic Floquet Complexity and Volume-Law Approximate Stabilizer Rank of Interacting Spin Systems* (Paper I) 与 *Symplectic Lagrangian Degree, Coisotropic Reduction, Universal Degree-3 Short-Word Exclusion, and Dual-Embedding Minor Bounds for Clifford+T Synthesis* (Paper II), 公开技术记录 (2026), Zenodo Concept DOI `10.5281/zenodo.25321646`.  
[8] Coglib Research Group, *Exact Graph-Bicycle Complexity, Dimensional Parity Transitions, and All-Time Ballistic Magic in Pure Two-Body Kicked Ising Dynamics* (Paper III) 与 *Unconditional Arbitrary-Dimension Finite-Fidelity Crossing-Entanglement Lower Bounds and the Exact $3 \to \sqrt{5} \to 2 \to \sqrt{3}$ Branch-Count Hierarchy* (Paper IV), 公开技术记录 (2026), Zenodo Concept DOI `10.5281/zenodo.25333295`, GitHub `Hamiogian/kicked-ising-bicycle-crossing-entanglement`.  
[9] L. Golowich, V. Guruswami, *Asymptotically good quantum codes with transversal non-Clifford gates*, 预印本 (2024), `arXiv:2408.09254v1`.  
[10] D. Gosset, R. Kothari, K. Wu, *Quantum state preparation with optimal $T$-count*, *Quantum* **10**, 2168 (2026), DOI `10.22331/q-2026-07-22-2168`, `arXiv:2411.04790v3`.  
[11] D. Gosset, R. Kothari, C. Zhang, *Multi-qubit Toffoli with exponentially fewer $T$ gates*, 预印本 (2025), `arXiv:2510.07223`.  
[12] M. Howard, E. T. Campbell, *Application of a resource theory for magic states to fault-tolerant quantum computing*, *Phys. Rev. Lett.* **118**, 090501 (2017), `arXiv:1609.07488`.  
[13] M. Horodecki, P. Horodecki, R. Horodecki, *General teleportation channel, singlet fraction, and quasidistillation*, *Phys. Rev. A* **60**, 1888 (1999), `arXiv:quant-ph/9807091`.  
[14] T. Haug, L. Piroli, *Quantifying nonstabilizerness of matrix product states*, *Phys. Rev. B* **107**, 035148 (2023), `arXiv:2207.13076`.  
[15] Y. Lu, X. Ding, *An exponential lower bound on the approximate stabilizer rank of $T$-state powers*, 预印本 (2026), Hexagon `2612.01599v1`.  
[16] Z. Liu, T. Haug, Z. Cai, L. Aolita, I. Roth, *Extensive robust magic cost of controlled-Clifford gates*, 预印本 (2026), `arXiv:2612.16497v1`.  
[17] L. Leone, S. F. E. Oliviero, A. Hamma, *Stabilizer Rényi entropy*, *Phys. Rev. Lett.* **128**, 050402 (2022), `arXiv:2106.12587`.  
[18] F. Labib, V. Russo, *Exponential lower bounds on approximate stabilizer rank from planar tensor stability*, 预印本 (2026), `arXiv:2612.22763v1`.  
[19] B. Lovitz, V. Steffan, *New techniques for bounding stabilizer rank*, *Quantum* **6**, 692 (2022), `arXiv:2110.07781`.  
[20] Y. Liu, H. Zhou, *Exponential lower bounds on exact stabilizer rank of magic states*, 预印本 (2026), `arXiv:2612.02236v1`.  
[21] Y. Liu, H. Zhou, *Exponential lower bounds on approximate stabilizer rank of $T$ states*, 预印本 (2026), Hexagon `2612.01733v1`.  
[22] S. Mehraban, M. Tahmasbi, *Quadratic lower bounds on the approximate stabilizer rank: A probabilistic approach*, Proc. 56th ACM STOC, pp. 608–619 (2024), `arXiv:2305.10277`.  
[23] Q. T. Nguyen, *Good binary quantum codes with transversal CCZ gate*, 预印本 (2024), `arXiv:2408.10140v2`.  
[24] M. A. Nielsen, *A simple formula for the average gate fidelity of a quantum dynamical operation*, *Phys. Lett. A* **303**, 249–252 (2002), `arXiv:quant-ph/0205035`.  
[25] OpenAI, *Euclidean geometry in the asymptotic spectrum of tensors*, OpenAI Math 预印本 (2026 年 11 月 24 日).  
[26] OpenAI, *Arithmetic tensor geometry*, OpenAI Math 预印本 (2026 年 12 月 11 日).  
[27] B. W. Reichardt, *Improved magic states distillation for quantum universality*, *Quantum Inf. Process.* **4**, 251–264 (2005), `arXiv:quant-ph/0411036v1`.  
[28] J. Ryan, *Exponential exact stabilizer rank and lower bounds for approximate stabilizer rank*, 预印本 (2026), Hexagon `2612.01669v1`.  
[29] P. Sinha, B. Lovitz, *Improved bounds on stabilizer extent and Clifford rank*, 预印本 (2026), `arXiv:2610.06819v1`.  
[30] J. R. Seddon, B. Regula, H. Pashayan, Y. Ouyang, E. T. Campbell, *Quantifying quantum speedups: improved classical simulation from tighter magic monotones*, *PRX Quantum* **2**, 010345 (2021), `arXiv:2002.06181`.  
[31] A. Wills, M.-H. Hsieh, H. Yamasaki, *Constant-overhead magic state distillation*, 预印本 (2024), `arXiv:2408.07764v2`.
