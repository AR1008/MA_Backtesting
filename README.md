# Quantitative Trading Strategy Analysis Platform

A comprehensive backtesting and analysis framework for systematic trading strategies, featuring walk-forward optimization, factor attribution, regime detection, and Monte Carlo simulation.

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.29%2B-red)](https://streamlit.io/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

![Dashboard Preview](results/figures/dashboard_MACD.png)

---

## 🎯 Project Overview

This project demonstrates professional-grade quantitative finance techniques applied to algorithmic trading strategy development. It goes beyond simple backtesting to include sophisticated risk management, statistical analysis, and real-world considerations that institutional traders use.

**Key Achievement:** Developed a MACD strategy that generated **70.5% returns** (2018-2024) with **4.13% annualized alpha** after controlling for Fama-French factors, achieving an Information Ratio of 0.44.

---

## ✨ Key Features

### 1. **Walk-Forward Optimization**
- Prevents overfitting through proper in-sample/out-of-sample testing
- Rolling window parameter optimization (252-day training, 63-day validation)
- Validates strategy robustness across different market conditions

### 2. **Four Trading Strategies**
- **Moving Average Crossover:** Trend-following with customizable periods
- **MACD:** Momentum-based with signal line crossovers
- **RSI:** Mean-reversion using overbought/oversold levels
- **Bollinger Bands:** Volatility-based breakout strategy

### 3. **Risk Management Techniques**
- **Volatility-based position sizing:** Target 15% annualized volatility
- **Stop-loss implementation:** 5% threshold protection
- **Drawdown control:** Dynamic position scaling at 10% threshold

### 4. **Market Regime Detection**
- SMA slope-based trend classification (Bull/Bear/Sideways)
- Volatility-based regime identification
- Strategy performance analysis by regime
- **Key Insight:** RSI excels in bear markets (Sharpe 1.11), MACD dominates sideways markets (Sharpe 1.60)

### 5. **Monte Carlo Simulation**
- 1,000-10,000 simulation paths using bootstrap resampling
- Confidence interval calculation (5th, 50th, 95th percentiles)
- Risk of ruin analysis (30% and 50% drawdown thresholds)
- Probabilistic outcome visualization

### 6. **Factor Attribution Analysis** ⭐
- **Fama-French 4-factor model** regression (Market, SMB, HML, UMD)
- Decomposition of returns into **alpha vs. factor exposures**
- Information Ratio calculation (alpha/tracking error)
- Statistical significance testing of factor loadings
- **Shows what % of returns come from skill vs. market exposure**

### 7. **Interactive Web Dashboard**
- Real-time parameter tuning with sliders
- Live backtesting and visualization
- Comparative strategy analysis
- Deployed with Streamlit

---

## 📊 Key Results

### Strategy Performance Summary (SPY 2018-2024)

| Strategy | Total Return | Sharpe Ratio | Max Drawdown | Win Rate |
|----------|--------------|--------------|--------------|----------|
| **MACD** | **70.5%** | **0.62** | 15.0% | 52.3% |
| RSI | 68.3% | 0.58 | 17.2% | 54.1% |
| MA (10/50) | 52.1% | 0.51 | 12.8% | 49.8% |
| Bollinger Bands | 48.7% | 0.49 | 14.3% | 51.2% |
| **Buy & Hold** | **62.4%** | **0.45** | 33.7% | N/A |

**Insight:** MACD outperformed buy-and-hold with 38% better Sharpe ratio and 56% lower drawdown.

---

### Factor Attribution Analysis (MACD Strategy)

**Alpha Decomposition:**
- **Alpha:** 4.13% annualized (54% of total returns)
- **Market Beta:** 44% of returns from market exposure
- **Size (SMB):** -0.2% contribution
- **Value (HML):** +2.7% contribution  
- **Momentum (UMD):** -0.9% contribution

**Statistical Quality:**
- **Information Ratio:** 0.44 (Good - measures skill per unit of risk)
- **R-Squared:** 0.372 (63% of returns are idiosyncratic/strategy-specific)
- **Tracking Error:** 9.34% (active risk taken)

**Key Insight:** Strategy generates genuine alpha beyond market exposure. Most returns come from timing skill rather than factor tilts.

---

### Regime-Based Performance

| Regime | Days | MA Sharpe | MACD Sharpe | RSI Sharpe | BB Sharpe |
|--------|------|-----------|-------------|------------|-----------|
| **Bull** | 1029 (68%) | 0.55 | 0.39 | 0.31 | 0.31 |
| **Bear** | 381 (25%) | **0.91** | **0.95** | **1.11** | **1.11** |
| **Sideways** | 99 (7%) | -2.92 | **1.60** | 1.18 | 0.68 |

**Key Insights:**
- Mean-reversion strategies (RSI, BB) dominate bear markets
- MACD excels in sideways/choppy markets
- Trend-following struggles in sideways markets
- **No single strategy wins everywhere** → diversification is key

---

### Risk Management Impact (MACD Base Strategy)

| Technique | Total Return | Sharpe Ratio | Max DD | Improvement |
|-----------|--------------|--------------|--------|-------------|
| **Base Strategy** | 70.5% | 0.62 | 15.0% | - |
| **Vol Sizing** | 68.5% | **0.76** | **10.5%** | **+23% Sharpe, -30% DD** |
| Stop-Loss (5%) | 76.2% | 0.67 | 16.2% | +8% Sharpe |
| DD Control (10%) | 71.8% | 0.64 | 14.6% | +3% Sharpe |

**Key Insight:** Volatility-based position sizing improved risk-adjusted returns by 23% while cutting max drawdown by 30%. **Risk management adds real value.**

---

## 🛠️ Installation & Quick Start

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Installation
```bash
# Clone the repository
git clone https://github.com/AR1008/MA_Backtesting
cd MA_Backtesting

# Install dependencies
pip install -r requirements.txt
```

### Quick Start

**Option 1: Launch Interactive Dashboard** (Recommended)
```bash
streamlit run app.py
```
Then open http://localhost:8501 in your browser.

**Option 2: Run Command-Line Analysis**
```bash
# Run single strategy
python src/strategies.py

# Compare all strategies
python src/comparison.py

# Run factor attribution
python src/factor_attribution.py

# Run Monte Carlo simulation
python src/monte_carlo.py
```

---

## 📁 Project Structure
```
ma_backtest/
├── README.md                      # This file
├── requirements.txt               # Python dependencies
├── app.py                        # Streamlit dashboard (main entry point)
│
├── src/                          # Source code modules
│   ├── backtest.py              # Core backtesting engine
│   ├── strategies.py            # Strategy implementations (MA, MACD, RSI, BB)
│   ├── optimization.py          # Walk-forward optimization
│   ├── comparison.py            # Strategy comparison framework
│   ├── risk_management.py       # Risk management techniques
│   ├── regime_detection.py      # Market regime classification
│   ├── monte_carlo.py           # Monte Carlo simulation
│   ├── factor_attribution.py    # Fama-French factor analysis
│   └── dashboard.py             # Dashboard visualization utilities
│
├── results/                      # Output files and figures
│   └── figures/                 # Generated charts and visualizations
│       ├── dashboard_MACD.png
│       ├── factor_attribution_MACD.png
│       ├── regime_analysis.png
│       └── ...
│
└── docs/                         # Documentation
    └── PROJECT_SUMMARY.md       # One-page executive summary
```

---

## 🎓 Technical Methodology

### Walk-Forward Optimization
- **In-Sample Period:** 252 trading days (1 year) for parameter optimization
- **Out-of-Sample Period:** 63 trading days (3 months) for validation
- **Optimization Metric:** Sharpe Ratio maximization
- **Purpose:** Prevents overfitting by ensuring parameters work on unseen data

### Performance Metrics

**Risk-Adjusted Returns:**
- **Sharpe Ratio:** (Return - Risk-Free Rate) / Volatility
- **Information Ratio:** Alpha / Tracking Error
- **Sortino Ratio:** Return / Downside Deviation (penalizes only negative volatility)

**Risk Metrics:**
- **Maximum Drawdown:** Largest peak-to-trough decline
- **Volatility:** Standard deviation of returns × √252 (annualized)
- **Value at Risk (VaR):** 5th percentile of return distribution

**Trade Analysis:**
- **Win Rate:** % of profitable trades
- **Profit Factor:** Gross profit / Gross loss
- **Average Win/Loss:** Mean return on winning/losing trades

### Statistical Rigor

**Fama-French Factor Model:**
```
R_strategy = α + β₁(Market) + β₂(SMB) + β₃(HML) + β₄(UMD) + ε

Where:
- α = Alpha (skill-based excess return)
- Market = S&P 500 excess return
- SMB = Small Minus Big (size factor)
- HML = High Minus Low (value factor)  
- UMD = Up Minus Down (momentum factor)
- ε = Residual (idiosyncratic risk)
```

**Regression Analysis:**
- OLS regression with heteroskedasticity-robust standard errors
- T-statistics and p-values for significance testing
- R² for explanatory power

**Monte Carlo Simulation:**
- Bootstrap resampling of historical returns (with replacement)
- 1,000+ simulation paths for distribution estimation
- Non-parametric approach (no assumptions about return distribution)

---

## 💡 Key Learnings & Insights

### 1. **Overfitting is the Silent Killer**
Walk-forward optimization revealed that strategies with perfect in-sample performance often failed miserably out-of-sample. **Proper validation is not optional.**

### 2. **Market Regimes Matter Enormously**
No single strategy dominates all conditions:
- Mean-reversion thrives in bear markets (fear-driven reversals)
- Momentum struggles in sideways markets (whipsaws)
- Trend-following needs clear directional moves

**Takeaway:** Build regime-adaptive systems or diversify across strategies.

### 3. **Risk Management is Not Optional**
The volatility-sizing technique improved Sharpe by 23% while reducing drawdown by 30%. **Professional traders focus as much on risk as on returns.**

### 4. **Transaction Costs are Strategy Killers** (Future Work)
Real-world trading involves:
- Bid-ask spreads (0.01-0.05%)
- Slippage (0.02-0.10% depending on volume)
- Commissions ($0.005/share or 0.1% notional)

High-frequency strategies can see 30-50% performance degradation after costs.

### 5. **Alpha is Hard - Most Returns Come From Beta**
Factor attribution revealed 54% alpha, 44% market beta. This is common: **true skill is rare**, most hedge funds struggle to beat beta-adjusted benchmarks.

### 6. **Sharpe Ratio > Total Return**
A 45% return with 0.8 Sharpe beats 70% return with 0.4 Sharpe. Why? **Leverage is cheap**, volatility is expensive. Professional allocators prefer lower-volatility strategies.

---

## 🚀 Future Enhancements

### High Priority
- [ ] **Transaction Cost Modeling:** Bid-ask spread, slippage, commission simulation
- [ ] **Portfolio Optimization:** Combine strategies using mean-variance optimization (Markowitz)
- [ ] **Live Paper Trading:** Connect to broker API (Alpaca, Interactive Brokers)

### Medium Priority
- [ ] **Machine Learning Integration:**
  - LSTM for price prediction
  - Random Forest for regime classification
  - Reinforcement Learning for adaptive position sizing

- [ ] **Advanced Risk:**
  - Conditional VaR (CVaR/Expected Shortfall)
  - Stress testing (2008, 2020 scenarios)
  - Tail risk hedging strategies

### Future Research
- [ ] **Options Strategies:** Covered calls, protective puts, spreads
- [ ] **Sentiment Analysis:** News sentiment as strategy filter/signal
- [ ] **Multi-Asset:** Extend to bonds, commodities, FX
- [ ] **High-Frequency:** Microsecond-level data and execution

---

## 🔧 Technologies Used

**Core Libraries:**
- **Python 3.12:** Primary language
- **pandas:** Time-series data manipulation
- **numpy:** Numerical computing
- **scipy:** Scientific computing & statistics

**Financial Data:**
- **yfinance:** Historical market data (Yahoo Finance)
- **pandas_datareader:** Fama-French factors (Ken French Data Library)

**Statistical Analysis:**
- **statsmodels:** Regression analysis (OLS)
- **scikit-learn:** Optimization algorithms

**Visualization:**
- **matplotlib:** Static plotting
- **seaborn:** Statistical visualizations
- **streamlit:** Interactive web dashboard

**Development:**
- **Git:** Version control
- **VS Code:** IDE


---

## 📚 Learning Resources

**Books:**
- *Advances in Financial Machine Learning* by Marcos López de Prado
- *Quantitative Trading* by Ernest Chan
- *Evidence-Based Technical Analysis* by David Aronson

**Papers:**
- Fama & French (1993) - Common Risk Factors in Stock Returns
- Carhart (1997) - On Persistence in Mutual Fund Performance
- Bailey et al. (2014) - The Probability of Backtest Overfitting

**Online:**
- [QuantConnect](https://www.quantconnect.com/) - Algorithmic trading platform
- [Quantopian Lectures](https://github.com/quantopian/research_public) - Quant finance tutorials
- [Ken French Data Library](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html)

---

## 👤 Author
**Ashutosh Rajesh**

*Aspiring Quantitative Trader | Computer Science Student*

This project demonstrates:
- ✅ Statistical rigor in strategy development
- ✅ Understanding of factor models and risk attribution
- ✅ Professional risk management techniques
- ✅ Clean code architecture and documentation
- ✅ Full-stack development (dashboard)
- ✅ Communication of complex quantitative concepts


---

## 📄 License

This project is for educational and portfolio demonstration purposes. Feel free to use and modify for learning, but please provide attribution.

---

## 🙏 Acknowledgments

- **Ken French Data Library** for Fama-French factor data
- **Yahoo Finance** for historical market data
- **Anthropic Claude** for development assistance and architectural guidance
- **Quantopian Community** for educational resources

---





---

**⭐ If you found this project interesting or useful, please consider starring the repository!**

---

### Main Dashboard
![Dashboard](results/figures/dashboard_MACD.png)

### Factor Attribution Analysis
![Factor Attribution](results/figures/factor_attribution_MACD.png)

### Regime Detection Results
![Regime Analysis](results/figures/regime_analysis.png)

### Monte Carlo Simulation
![Monte Carlo](results/figures/monte_carlo_MACD.png)