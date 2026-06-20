# Stage 2 Study Guide: ARCH and GARCH from Zero

**Project:** crypto-quant-analysis-v2 — Stage 2
**Your fitted model (the running example throughout):** GARCH(1,1) on BTC daily log returns ×100, 2020–2026
ω = 0.3629, α = 0.1195, β = 0.8600, persistence = 0.9795

Read this whole document before we test. Every section ends with the one sentence you should be able to say from memory.

---

## 1. The problem: why your Stage 1 model was incomplete

In Stage 1 you ran OLS and the Breusch-Pagan test rejected homoskedasticity (p = 0.001). Homoskedasticity means the variance of the errors is constant over time — the same on a quiet Tuesday in 2023 as during the March 2020 COVID crash. Your data said: no, it is not constant.

This matters because variance *is risk*. In finance, the variance of returns is not a statistical nuisance term — it is the thing risk managers, options traders, and exchanges are actually paid to measure. An OLS model that assumes constant variance is a model that assumes BTC is exactly as risky every single day. You proved with your own data that this is false.

So Stage 2 asks a new question. Stage 1 asked: *what is the expected return?* (the mean equation). Stage 2 asks: *what is today's risk?* (the variance equation). GARCH is a model of variance itself.

**One-sentence takeaway:** Stage 1 modeled the mean of returns; Stage 2 models the variance of returns, because my own Breusch-Pagan test proved variance is not constant.

---

## 2. The empirical fact GARCH is built on: volatility clustering

Look at any chart of BTC daily returns. You will not see big moves scattered randomly through time. You will see them bunched: weeks of calm, then a burst of violent days, then calm again. Mandelbrot described this in 1963: *"large changes tend to be followed by large changes, of either sign, and small changes tend to be followed by small changes."*

Two precise facts hide in that sentence:

1. **Returns themselves are nearly unpredictable.** Yesterday's return tells you almost nothing about the *direction* of today's return. (Your Stage 1 R² came from the contemporaneous BTC→ETH relationship, not from predicting tomorrow.)
2. **Squared returns are highly predictable.** Yesterday's return tells you a lot about the *size* of today's return. A ±8% day is far more likely to be followed by another big day than by a ±0.5% day.

The economics behind this: information does not arrive at a constant rate. News comes in clusters — a regulatory crackdown triggers reactions, repositioning, liquidations, margin calls, more reactions. Market microstructure amplifies it: leveraged crypto positions get forcibly liquidated on big moves, and those liquidations are themselves big moves. Calm persists for the mirror-image reason — no news, no forced flows, low volume.

**One-sentence takeaway:** Return direction is unpredictable but return magnitude is predictable, because information and forced trading arrive in clusters — and GARCH is the model of that predictable magnitude.

---

## 3. The key philosophical distinction: conditional vs. unconditional variance

This is the deepest idea in Stage 2. Everything else is mechanics.

- **Unconditional variance** is the long-run average variance, computed over the whole sample. One number for 2020–2026. It answers: "how risky is BTC *in general*?"
- **Conditional variance**, written σ²ₜ, is the variance of today's return *given everything we knew as of yesterday*. It changes every day. It answers: "how risky is BTC *today, right now, given what just happened*?"

An analogy from economics: unconditional variance is like a country's average inflation over 50 years; conditional variance is the inflation forecast for next quarter given the current money supply and energy prices. Both are "inflation," but only one is useful for a decision you must make today.

Before Robert Engle's 1982 paper introducing ARCH (he won the 2003 Nobel Prize for it), econometric models treated variance as one fixed unconditional number. Engle's insight was to make variance itself a dependent variable with its own equation, updated daily as new information arrives. Tim Bollerslev generalized it to GARCH in 1986.

Notation you must be comfortable with:

- **rₜ** — today's return.
- **εₜ** — today's **shock**: the surprise part of today's return, the part the mean equation didn't predict. For near-zero-mean daily crypto returns, εₜ is essentially the return itself.
- **ε²ₜ** — the squared shock. Squaring kills the sign (a −8% crash and an +8% rally are equally "big news") and makes it a measure of *magnitude*.
- **σ²ₜ** — today's **conditional variance**: the model's estimate, made using information up to yesterday, of how large today's squared shock is expected to be.
- **σₜ** — conditional **volatility**, the square root, in the same units as returns (% per day). This is what you plot.

The relationship: εₜ is what *actually happened* today; σ²ₜ is what the model *expected* the magnitude to be. The shock is realized; the variance is a forecast.

**One-sentence takeaway:** GARCH replaces one fixed variance number with a daily-updated forecast σ²ₜ — the variance of today's return conditional on yesterday's information.

---

## 4. ARCH first: the simpler ancestor

ARCH stands for **A**uto**R**egressive **C**onditional **H**eteroskedasticity. Decode the name and you've understood the model:

- *Heteroskedasticity* — variance changes over time (your Breusch-Pagan finding).
- *Conditional* — today's variance depends on past information.
- *AutoRegressive* — it depends on past values of the process itself (past shocks), the same way an AR model of returns depends on past returns.

The ARCH(1) equation:

> **σ²ₜ = ω + α · ε²ₜ₋₁**

In words: today's expected variance = a baseline (ω) + a reaction (α) to the size of yesterday's surprise (ε²ₜ₋₁). If yesterday was a violent day, ε²ₜ₋₁ is large, so today's forecast variance is high. That is volatility clustering, written as an equation.

ARCH(q) just adds more lags: σ²ₜ = ω + α₁ε²ₜ₋₁ + ... + α_q ε²ₜ₋_q.

**The problem with ARCH:** in real financial data, volatility decays slowly — a crash elevates risk for weeks. To capture that, ARCH needs many lags (ARCH(10), ARCH(20)…), which means many parameters, which means imprecise estimates. There is a long memory in volatility that pure ARCH handles clumsily.

**One-sentence takeaway:** ARCH makes today's variance a function of yesterday's squared shock, but needs impractically many lags to capture how slowly volatility actually fades.

---

## 5. GARCH(1,1): the fix, and the equation you must know cold

**First, where does the shock ε actually come from?** Every GARCH model is really *two equations working together*, and ε is the bridge between them:

- **Mean equation:** rₜ = μ + εₜ, so **εₜ = rₜ − μ**. The shock is just today's return minus its average — the *surprise* part, the bit the mean couldn't predict. This is exactly the no-easy-money residual from section 3: anything predictable is already priced in, so what's left (εₜ) is genuine surprise.
- **Variance equation:** σ²ₜ = ω + α·ε²ₜ₋₁ + β·σ²ₜ₋₁ — models how *big* those surprises tend to be.

So ε is not a mystery input. It's the leftover from the mean equation, fed into the variance equation. The mean equation asks *which way*; the variance equation asks *how big*. (For near-zero-mean daily crypto returns, μ ≈ 0, so εₜ is essentially the return itself.)

GARCH = **G**eneralized ARCH. Bollerslev's fix was elegant: instead of adding more lagged shocks, add *yesterday's variance itself* to the equation. Yesterday's σ²ₜ₋₁ already summarizes the entire history of past shocks, compressed into one number. One extra term replaces dozens of ARCH lags.

> ## σ²ₜ = ω + α · ε²ₜ₋₁ + β · σ²ₜ₋₁

The **(1,1)** means: one lag of the squared shock (the ARCH term, governed by α) and one lag of the conditional variance (the GARCH term, governed by β). GARCH(p,q) generalizes to more lags, but in practice GARCH(1,1) wins almost every horse race on financial data — it is the industry default.

Now the three parameters, each with its mechanical meaning and its economic meaning. **The mnemonic that organizes everything: ω is the floor, α is the news, β is the memory.**

### ω (omega) — the floor

Mechanically: the constant term. If α and β were both zero, σ²ₜ = ω every day — variance would be constant and you'd be back in the homoskedastic world your Breusch-Pagan test rejected.

Economically: ω anchors the **long-run level** of variance. Volatility can spike and fade, but it is always being pulled back toward a baseline determined by ω (jointly with α and β — see §7). ω > 0 is required so variance can never be forecast to be zero or negative.

Your number: ω = 0.3629. On its own this is small and hard to interpret — its meaning comes from the long-run variance formula in §7.

### α (alpha) — the news / reaction parameter

Mechanically: the coefficient on **ε²ₜ₋₁**, yesterday's squared shock.

Economically: how violently the market's risk level *reacts to new information*. A big surprise yesterday — a hack, an ETF decision, a liquidation cascade — produces a large ε²ₜ₋₁, and α determines how much of that surprise gets passed into today's risk forecast. High α = jumpy, news-sensitive volatility.

Your number: α = 0.1195. About 12% of yesterday's squared surprise feeds directly into today's variance forecast. A typical, healthy value for daily financial data (usually 0.05–0.15).

### β (beta) — the memory / persistence parameter

Mechanically: the coefficient on **σ²ₜ₋₁**, yesterday's conditional variance.

Economically: how much of yesterday's risk level *carries over* on its own, even if nothing happens today. This is the market's memory. After a crisis, β is why volatility stays elevated for weeks rather than resetting overnight: each day, 86% of yesterday's variance level rolls forward.

Your number: β = 0.8600. The day after a calm day, you expect another calm day; the day after a turbulent day — even a turbulent day with no follow-up news — you still expect turbulence, at 86% strength.

⚠️ **Naming collision warning:** this β has *nothing* to do with the β = 1.1124 from your Stage 1 OLS regression. Same Greek letter, completely different objects. Stage 1's β is the sensitivity of ETH returns to BTC returns. Stage 2's β is the autoregressive coefficient on lagged variance. An interviewer may deliberately probe whether you confuse them.

**One-sentence takeaway:** σ²ₜ = ω + α·ε²ₜ₋₁ + β·σ²ₜ₋₁ — today's risk is a floor (ω), plus a reaction to yesterday's news (α), plus the memory of yesterday's risk level (β).

### How to *read* the equation (not as algebra)

Read it left to right as a **recipe for tomorrow's risk forecast**, mixing three ingredients:

> today's risk = a permanent floor + a reaction to yesterday's surprise + the carried-over memory of yesterday's risk

The β·σ²ₜ₋₁ term is the model feeding its *own previous output* back into itself — that is what "autoregressive" means and it is the source of the long memory. Don't parse the symbols; speak the sentence.

### Validity constraints (the checklist an interviewer may ask for)

For a GARCH(1,1) to be a valid model, three conditions must hold together:

1. **ω > 0** — so forecast variance can never be zero or negative.
2. **α ≥ 0 and β ≥ 0** — a past shock or past variance can't *reduce* today's risk; they can only add to it.
3. **α + β < 1** — stationarity: the long-run variance exists and the model mean-reverts (section 6 covers the consequence of this).

Your fit passes all three: 0.3629 > 0; α = 0.1195 and β = 0.8600 both positive; α + β = 0.9795 < 1 (only just). If you ever fit a model and get α + β ≥ 1, the model isn't broken code — it's telling you the variance is non-stationary (section 6).

---

## 6. Persistence: α + β, and why 0.9795 is the headline number

Suppose a one-off shock hits the market today and nothing else happens afterward. How fast does its effect on volatility die out? Answer: each day, the elevated variance is multiplied by (α + β). That sum is called **persistence**.

- α + β close to 0 → shocks vanish in a day or two.
- α + β close to 1 → shocks fade extremely slowly; volatility has long memory.
- α + β ≥ 1 → variance is non-stationary: shocks never fully die out and the long-run variance is undefined. (The boundary case α + β = 1 is called IGARCH, "integrated GARCH.")

Your persistence: **0.9795**. The effect of a shock decays only ~2% per day. The standard way to express this is the **half-life** — the number of days for half of a shock's effect on variance to dissipate:

> half-life = ln(0.5) / ln(α + β) = ln(0.5) / ln(0.9795) ≈ **33–34 days**

A volatility shock to BTC takes over a month to lose just half its force. This is the single most interview-quotable number in your Stage 2: it converts an abstract coefficient into a concrete statement — *"when BTC has a volatility event, elevated risk lingers for weeks, with a half-life of roughly a month."*

Why so high? Crypto trades 24/7 with heavy leverage; liquidation cascades create follow-on volatility; and uncertainty about fundamentals (regulation, adoption) resolves slowly. High persistence (0.95–0.99) is also typical of equity indices, so BTC is behaving like a normal — if violently scaled — financial asset.

One caveat worth knowing: persistence very close to 1 can be partly a *measurement artifact* of structural breaks. If the sample contains regime changes (COVID 2020, the 2022 collapses, ETF-era 2024+), a GARCH model without break adjustments tends to push α + β toward 1 to accommodate them. Mentioning this caveat in an interview signals depth.

**One-sentence takeaway:** Persistence α + β = 0.9795 means volatility shocks decay ~2% per day, a half-life of about a month — BTC risk has long memory.

---

## 7. The long-run (unconditional) variance: tying it together

If α + β < 1, the model implies a long-run average variance that volatility always mean-reverts toward:

> **Long-run variance = ω / (1 − α − β)**

Your numbers: 0.3629 / (1 − 0.9795) = 0.3629 / 0.0205 ≈ **17.7** (in %²-per-day units, since you scaled returns ×100).

Take the square root: long-run daily volatility ≈ √17.7 ≈ **4.2% per day**. Annualize for a 365-day asset (crypto never closes): 4.2 × √365 ≈ **80% annualized volatility**. For comparison, the S&P 500 sits around 15–20% annualized. Your model says: in the long run, BTC is roughly four times as volatile as the US equity market. That is the economic punchline of ω.

Notice the mechanics: the denominator (1 − α − β) = 0.0205 is tiny because persistence is huge. A small floor ω divided by a tiny mean-reversion force produces a high long-run risk level. The three parameters only make full sense *together*.

This is also why α + β < 1 matters: at α + β ≥ 1 the denominator hits zero or goes negative, the long-run variance is undefined, and the model stops mean-reverting. Your 0.9795 is uncomfortably close to 1 but on the right side of it.

**One-sentence takeaway:** Long-run variance = ω/(1−α−β) ≈ 17.7, i.e. ~4.2% daily / ~80% annualized volatility — the baseline BTC always mean-reverts toward, slowly.

---

## 8. What GARCH is actually used for (the "so what" an interviewer wants)

1. **Risk management / Value-at-Risk.** A bank or exchange asking "how much could we lose tomorrow with 99% confidence?" needs *today's* σₜ, not the 6-year average. GARCH supplies it. This is the direct bridge to your Stage 5 (risk metrics).
2. **Volatility forecasting.** Because variance is predictable (unlike returns), GARCH gives genuine multi-day-ahead risk forecasts, fading toward the long-run level at rate α + β per day.
3. **Option pricing.** Volatility is the key input to option prices; time-varying volatility models feed pricing and hedging.
4. **Position sizing.** Volatility targeting: scale positions down when σₜ is high, up when low, to hold portfolio risk constant. (Your earlier interregnum-rubicon ML work implicitly fought this problem; GARCH names it.)
5. **Fixing Stage 1's inference problem.** Heteroskedasticity didn't bias your OLS β, but it invalidated its standard errors. Modeling the variance explicitly is the rigorous answer to the problem Breusch-Pagan exposed — this is the narrative thread of your whole portfolio.

**One-sentence takeaway:** GARCH turns the one thing that IS predictable in financial markets — risk — into a daily forecast used for VaR, option pricing, and position sizing.

---

## 9. The model interview answer (study this structure, then make it yours)

> "GARCH(1,1) is a model of time-varying risk. In financial returns, the direction of tomorrow's move is nearly unpredictable, but its *size* is predictable, because volatility clusters — calm follows calm, turbulence follows turbulence. I confirmed this in my own data: a Breusch-Pagan test on my BTC/ETH regression rejected constant variance at p = 0.001.
>
> GARCH models today's conditional variance as σ²ₜ = ω + α·ε²ₜ₋₁ + β·σ²ₜ₋₁ — three parts: ω is the floor, α is the news, β is the memory. ω anchors the long-run variance level. α, the ARCH term, measures how strongly risk reacts to yesterday's surprise — in my BTC fit, about 12% of yesterday's squared shock passes into today's variance. β, the GARCH term, measures how much of yesterday's risk level carries forward on its own — 86% in my fit. The (1,1) means one lag of each.
>
> The sum α + β is persistence. I got 0.9795, so volatility shocks decay only about 2% a day — a half-life of roughly a month. Economically, when BTC has a volatility event, elevated risk lingers for weeks, which is consistent with leveraged liquidation cascades and 24/7 trading. The implied long-run volatility is about 4% daily, roughly 80% annualized — about four times the S&P 500."

Do **not** memorize this verbatim. Memorize the skeleton: *problem (clustering, my BP test) → equation → floor/news/memory with my numbers → persistence + half-life → economic meaning.*

---

## 10. Self-test (close the document before answering)

You'll be tested on these. Target: answer each in 2–4 spoken sentences without notes.

1. What's the difference between conditional and unconditional variance, and which one does GARCH model?
2. Write the GARCH(1,1) equation from memory and say what each of the three right-hand-side terms is.
3. What is the difference between εₜ and σₜ?
4. "ω is the floor, α is the news, β is the memory" — unpack each phrase in one sentence using your fitted numbers.
5. What does α + β measure? What does your 0.9795 imply, in days?
6. Why did ARCH need to be generalized into GARCH?
7. What happens to the model if α + β ≥ 1?
8. Compute the long-run daily volatility implied by your fit and compare it to equities.
9. Trap question: "Your Stage 1 β was 1.11 and your Stage 2 β is 0.86 — which is right?" How do you respond?
10. How does Stage 2 fix the problem Stage 1 revealed?

When you can do all ten cold, we return to analysis.py for the conditional volatility plot — and at that point you'll understand exactly what the line you're plotting (σₜ) actually is.
