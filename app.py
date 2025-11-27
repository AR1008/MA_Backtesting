import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
from src.backtest import fetch_data
from src.strategies import run_strategy
from src.comparison import comprehensive_strategy_comparison
from src.factor_attribution import analyze_strategy_factors
from src.monte_carlo import monte_carlo_simulation
# ============================================
# PAGE CONFIGURATION
# ============================================

st.set_page_config(
    page_title="Quantitative Trading Strategy Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================
# SESSION STATE INITIALIZATION
# ============================================

if 'backtest_run' not in st.session_state:
    st.session_state.backtest_run = False
if 'data' not in st.session_state:
    st.session_state.data = None
if 'strategy_data' not in st.session_state:
    st.session_state.strategy_data = None
if 'metrics' not in st.session_state:
    st.session_state.metrics = None
if 'benchmark_return' not in st.session_state:
    st.session_state.benchmark_return = None

# ============================================
# SIDEBAR CONTROLS
# ============================================

st.sidebar.title("📊 Strategy Configuration")

ticker = st.sidebar.selectbox(
    "Select Ticker",
    ['SPY', 'QQQ', 'DIA', 'IWM', 'AAPL', 'TSLA']
)

start_date = st.sidebar.date_input("Start Date", datetime(2018, 1, 1))
end_date = st.sidebar.date_input("End Date", datetime(2024, 1, 1))

strategy_name = st.sidebar.selectbox(
    "Select Strategy",
    ['Moving Average', 'MACD', 'RSI', 'Bollinger Bands']
)

# Conditional parameter inputs based on strategy
if strategy_name == 'Moving Average':
    short_window = st.sidebar.slider("Short MA Window", 5, 100, 50)
    long_window = st.sidebar.slider("Long MA Window", 20, 200, 200)
    params = {'short': short_window, 'long': long_window}
    strategy_type = 'MA'
elif strategy_name == 'MACD':
    params = {
        'fast_period': st.sidebar.slider("Fast Period", 5, 50, 12),
        'slow_period': st.sidebar.slider("Slow Period", 20, 100, 26),
        'signal_period': st.sidebar.slider("Signal Period", 5, 30, 9)
    }
    strategy_type = 'MACD'
elif strategy_name == 'RSI': 
    params = {
        'period': st.sidebar.slider("RSI Period", 5, 30, 14),
        'oversold': st.sidebar.slider("Oversold Level", 10, 50, 30),
        'overbought': st.sidebar.slider("Overbought Level", 50, 90, 70)
    }
    strategy_type = 'RSI'
elif strategy_name == 'Bollinger Bands':
    params = {
        'window': st.sidebar.slider("BB Window", 10, 50, 20),
        'num_std_dev': st.sidebar.slider("Number of Std Dev", 1, 4, 2)
    }
    strategy_type = 'BB'
else:
    params = {}
    strategy_type = ''

if st.sidebar.button("Run Backtest", type="primary"):
    st.session_state.backtest_run = True
    # Clear cached data to force re-run
    st.session_state.data = None

# ============================================
# MAIN DASHBOARD
# ============================================

st.title("📈 Quantitative Trading Strategy Dashboard")
st.markdown("---")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Performance", 
    "📉 Risk Analysis", 
    "🎲 Monte Carlo",
    "🔄 Strategy Comparison",
    "🧬 Factor Attribution"
])

# ============================================
# TAB 1: PERFORMANCE
# ============================================

with tab1:
    if st.session_state.backtest_run:
        # Only fetch data if not already cached or parameters changed
        if (st.session_state.data is None or 
            st.session_state.get('last_ticker') != ticker or
            st.session_state.get('last_start') != start_date or
            st.session_state.get('last_end') != end_date or
            st.session_state.get('last_strategy') != strategy_type or
            st.session_state.get('last_params') != str(params)):
            
            with st.spinner('Running backtest...'):
                st.session_state.data = fetch_data(ticker, start_date, end_date)
                st.session_state.strategy_data, st.session_state.metrics = run_strategy(
                    st.session_state.data, strategy_type, **params
                )
                # Calculate benchmark return and convert to float properly
                benchmark_series = st.session_state.data['Close'].pct_change().cumsum()
                st.session_state.benchmark_return = benchmark_series.iloc[-1]
                
                # Cache parameters
                st.session_state.last_ticker = ticker
                st.session_state.last_start = start_date
                st.session_state.last_end = end_date
                st.session_state.last_strategy = strategy_type
                st.session_state.last_params = str(params)
        
        # Use cached data
        data = st.session_state.data
        strategy_data = st.session_state.strategy_data
        metrics = st.session_state.metrics
        benchmark_return = st.session_state.benchmark_return
        
        # Display metrics in columns
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="Total Return",
                value=f"{metrics['Total Return']:.2%}",
                delta=f"vs {float(benchmark_return):.2%} benchmark"
            )
        
        with col2:
            st.metric(
                label="Sharpe Ratio",
                value=f"{metrics['Sharpe Ratio']:.2f}"
            )
        with col3:
            st.metric(
                label="Max Drawdown",
                value=f"{metrics['Max Drawdown']:.2%}"
            )
        with col4: 
            st.metric(
                label="Annualized Volatility",
                value=f"{metrics['Annualized Volatility']:.2%}"
            )
        
        st.markdown("---")
        
        # Cumulative returns chart
        st.subheader("Cumulative Returns")
        fig1, ax1 = plt.subplots(figsize=(10, 5))
        ax1.plot(strategy_data.index, strategy_data['cumulative_strategy_return'], label='Strategy', linewidth=2)
        ax1.plot(data.index, data['Close'].pct_change().cumsum(), label='Benchmark', alpha=0.7, linewidth=2)
        ax1.set_title('Cumulative Returns')
        ax1.set_xlabel('Date')
        ax1.set_ylabel('Cumulative Return')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        st.pyplot(fig1)
        plt.close()
        
        # Drawdown chart
        st.subheader("Drawdown Analysis")
        cumulative_wealth = 1 + strategy_data['cumulative_strategy_return']
        running_max = cumulative_wealth.cummax()
        drawdown = (running_max - cumulative_wealth) / running_max
        
        fig2, ax2 = plt.subplots(figsize=(10, 5))
        ax2.fill_between(drawdown.index, 0, -drawdown, color='red', alpha=0.3)
        ax2.plot(drawdown.index, -drawdown, color='red', linewidth=2)
        ax2.set_title('Drawdown Over Time')
        ax2.set_xlabel('Date')
        ax2.set_ylabel('Drawdown')
        ax2.grid(True, alpha=0.3)
        st.pyplot(fig2)
        plt.close()

# ============================================
# TAB 2: RISK ANALYSIS
# ============================================

with tab2:
    if st.session_state.backtest_run:
        strategy_data = st.session_state.strategy_data
        
        st.subheader("Risk Metrics")
        
        # Rolling Sharpe chart
        rolling_sharpe = (strategy_data['strategy_return'].rolling(window=30).mean() / 
                         strategy_data['strategy_return'].rolling(window=30).std() * np.sqrt(252))
        
        fig3, ax3 = plt.subplots(figsize=(10, 5))
        ax3.plot(rolling_sharpe.index, rolling_sharpe, label='Rolling Sharpe Ratio (30 days)', color='green', linewidth=2)
        ax3.axhline(y=0, color='black', linestyle='--', alpha=0.5)
        ax3.set_title('Rolling Sharpe Ratio (30 days)')
        ax3.set_xlabel('Date')
        ax3.set_ylabel('Sharpe Ratio')
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        st.pyplot(fig3)
        plt.close()
        
        # Rolling volatility
        st.subheader("Rolling Volatility")
        rolling_vol = strategy_data['strategy_return'].rolling(window=30).std() * np.sqrt(252)
        
        fig4, ax4 = plt.subplots(figsize=(10, 5))
        ax4.plot(rolling_vol.index, rolling_vol, label='Rolling Volatility (30 days)', color='orange', linewidth=2)
        ax4.set_title('Rolling Volatility (30 days, Annualized)')
        ax4.set_xlabel('Date')
        ax4.set_ylabel('Volatility')
        ax4.legend()
        ax4.grid(True, alpha=0.3)
        st.pyplot(fig4)
        plt.close()
        
        # Returns distribution
        st.subheader("Returns Distribution")
        fig5, ax5 = plt.subplots(figsize=(10, 5))
        ax5.hist(strategy_data['strategy_return'].dropna(), bins=50, alpha=0.7, color='skyblue', edgecolor='black')
        ax5.axvline(strategy_data['strategy_return'].mean(), color='red', linestyle='--', linewidth=2, label='Mean')
        ax5.set_title('Distribution of Daily Returns')
        ax5.set_xlabel('Return')
        ax5.set_ylabel('Frequency')
        ax5.legend()
        ax5.grid(True, alpha=0.3)
        st.pyplot(fig5)
        plt.close()

# ============================================
# TAB 3: MONTE CARLO
# ============================================

with tab3:
    if st.session_state.backtest_run:
        strategy_data = st.session_state.strategy_data
        
        st.subheader("Monte Carlo Simulation")
        
        num_sims = st.slider("Number of Simulations", 100, 5000, 1000)
        time_horizon = st.slider("Time Horizon (days)", 30, 500, 252)
        
        if st.button("Run Monte Carlo"):
            with st.spinner('Running simulations...'):

                mc_results = monte_carlo_simulation(strategy_data, num_sims, time_horizon)
            
            st.success("✅ Simulation Complete!")
            
            # Display key statistics
            st.subheader("Simulation Results")
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Mean Return", f"{mc_results['mean_return']:.2%}")
            with col2:
                st.metric("Median Return", f"{mc_results['median_return']:.2%}")
            with col3:
                st.metric("Std Dev", f"{mc_results['std_return']:.2%}")
            with col4:
                # Calculate probability of profit
                prob_profit = (mc_results['final_returns'] > 0).sum() / len(mc_results['final_returns']) * 100
                st.metric("P(Profit)", f"{prob_profit:.1f}%")
            
            st.markdown("---")
            
            # Confidence intervals
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("5th Percentile", f"{mc_results['percentile_5']:.2%}", 
                         help="Worst case scenario (95% confidence)")
            with col2:
                st.metric("50th Percentile", f"{mc_results['median_return']:.2%}",
                         help="Median outcome")
            with col3:
                st.metric("95th Percentile", f"{mc_results['percentile_95']:.2%}",
                         help="Best case scenario (95% confidence)")
            
            st.markdown("---")
            
            # Histogram of final returns
            st.subheader("Distribution of Possible Outcomes")
            fig6, ax6 = plt.subplots(figsize=(12, 6))
            ax6.hist(mc_results['final_returns'], bins=50, alpha=0.7, color='skyblue', edgecolor='black')
            ax6.axvline(mc_results['percentile_5'], color='red', linestyle='--', linewidth=2, label='5th Percentile')
            ax6.axvline(mc_results['median_return'], color='green', linestyle='--', linewidth=2, label='Median')
            ax6.axvline(mc_results['percentile_95'], color='blue', linestyle='--', linewidth=2, label='95th Percentile')
            ax6.set_title('Monte Carlo Simulation - Distribution of Returns')
            ax6.set_xlabel('Final Return')
            ax6.set_ylabel('Frequency')
            ax6.legend()
            ax6.grid(True, alpha=0.3)
            st.pyplot(fig6)
            plt.close()
            
            # Sample paths
            st.subheader("Sample Simulation Paths (100 shown)")
            fig7, ax7 = plt.subplots(figsize=(12, 6))
            for i in range(min(100, num_sims)):
                ax7.plot(mc_results['simulation_paths'][i], alpha=0.1, color='blue')
            ax7.plot(mc_results['simulation_paths'][0], alpha=0.1, color='blue', label='Individual Paths')
            ax7.set_title('Sample Monte Carlo Simulation Paths')
            ax7.set_xlabel('Days')
            ax7.set_ylabel('Cumulative Return')
            ax7.legend()
            ax7.grid(True, alpha=0.3)
            st.pyplot(fig7)
            plt.close()
            
            # Interpretation
            st.info("""
            **Interpretation:**
            - The Monte Carlo simulation shows the range of possible future outcomes based on historical performance
            - The median return represents the most likely outcome
            - The 5th/95th percentiles show the confidence interval (90% of outcomes fall between these values)
            - Remember: Past performance does not guarantee future results
            """)

# ============================================
# TAB 4: STRATEGY COMPARISON
# ============================================

with tab4:
    st.subheader("Compare All Strategies")
    
    if st.button("Run Comparison"):
        with st.spinner('Testing all strategies...'):
            # Convert dates to string format
            comparison_df, strategy_data_dict = comprehensive_strategy_comparison(
                ticker, 
                start_date.strftime('%Y-%m-%d'), 
                end_date.strftime('%Y-%m-%d')
            )
        
        st.success("✅ Comparison Complete!")
        
        # Display comparison table
        st.subheader("Performance Metrics Comparison")
        st.dataframe(comparison_df.style.highlight_max(axis=0, color='lightgreen'), use_container_width=True)
        
        st.markdown("---")
        
        # Sharpe ratio comparison
        st.subheader("Sharpe Ratio Comparison")
        fig8, ax8 = plt.subplots(figsize=(10, 5))
        strategies = comparison_df['Strategy'].values
        sharpe_ratios = comparison_df['Sharpe Ratio'].values
        colors = ['green' if x > 0 else 'red' for x in sharpe_ratios]
        ax8.bar(range(len(strategies)), sharpe_ratios, color=colors, alpha=0.7)
        ax8.set_xticks(range(len(strategies)))
        ax8.set_xticklabels(strategies, rotation=45, ha='right')
        ax8.set_title('Sharpe Ratio Comparison')
        ax8.set_ylabel('Sharpe Ratio')
        ax8.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
        ax8.grid(True, alpha=0.3, axis='y')
        st.pyplot(fig8)
        plt.close()
        
        # Returns vs Risk scatter
        st.subheader("Returns vs Risk")
        fig9, ax9 = plt.subplots(figsize=(10, 6))
        ax9.scatter(comparison_df['Annualized Volatility'], 
                   comparison_df['Total Return'], 
                   s=200, alpha=0.6, c=range(len(comparison_df)), cmap='viridis')
        for idx, row in comparison_df.iterrows():
            ax9.annotate(row['Strategy'], 
                        (row['Annualized Volatility'], row['Total Return']),
                        fontsize=10, ha='center')
        ax9.set_xlabel('Annualized Volatility (Risk)')
        ax9.set_ylabel('Total Return')
        ax9.set_title('Risk-Return Profile')
        ax9.grid(True, alpha=0.3)
        st.pyplot(fig9)
        plt.close()
        
        # Max Drawdown comparison
        st.subheader("Maximum Drawdown Comparison")
        fig10, ax10 = plt.subplots(figsize=(10, 5))
        drawdowns = comparison_df['Max Drawdown'].values
        ax10.bar(range(len(strategies)), drawdowns, color='red', alpha=0.7)
        ax10.set_xticks(range(len(strategies)))
        ax10.set_xticklabels(strategies, rotation=45, ha='right')
        ax10.set_title('Maximum Drawdown Comparison (Lower is Better)')
        ax10.set_ylabel('Max Drawdown')
        ax10.grid(True, alpha=0.3, axis='y')
        st.pyplot(fig10)
        plt.close()
# ============================================
# TAB 5: FACTOR ATTRIBUTION
# ============================================

with tab5:
    if st.session_state.backtest_run:
        strategy_data = st.session_state.strategy_data
        
        st.subheader("Factor Attribution Analysis")
        st.markdown("""
        Decompose strategy returns using the **Fama-French 4-Factor Model**:
        - **Market Factor:** Overall market exposure (beta)
        - **SMB (Size):** Small cap vs large cap exposure
        - **HML (Value):** Value vs growth exposure
        - **UMD (Momentum):** Momentum factor exposure
        - **Alpha:** Risk-adjusted excess return (skill)
        """)
        
        if st.button("Run Factor Attribution"):
            with st.spinner('Fetching Fama-French factors and running regression...'):
                try:
                    results = analyze_strategy_factors(strategy_data, strategy_type)
                    
                    if results is not None:
                        st.success("✅ Factor Attribution Complete!")
                        
                        # Key Metrics Row
                        st.subheader("Key Metrics")
                        col1, col2, col3, col4 = st.columns(4)
                        
                        with col1:
                            st.metric("Alpha (Annualized)", 
                                     f"{results['regression']['alpha']:.2%}",
                                     help="Risk-adjusted excess return")
                        with col2:
                            st.metric("Information Ratio", 
                                     f"{results['information_ratio']['information_ratio']:.3f}",
                                     help="Alpha per unit of tracking error (0.5+ is good)")
                        with col3:
                            st.metric("R-Squared", 
                                     f"{results['regression']['r_squared']:.3f}",
                                     help="% of variance explained by factors")
                        with col4:
                            st.metric("Tracking Error", 
                                     f"{results['information_ratio']['tracking_error']:.2%}",
                                     help="Standard deviation of residuals")
                        
                        st.markdown("---")
                        
                        # Factor Exposures (Betas)
                        st.subheader("Factor Exposures (Betas)")
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            # Beta values table
                            betas_df = pd.DataFrame({
                                'Factor': ['Market', 'SMB (Size)', 'HML (Value)', 'UMD (Momentum)'],
                                'Beta': [
                                    results['regression']['beta_market'],
                                    results['regression']['beta_smb'],
                                    results['regression']['beta_hml'],
                                    results['regression']['beta_umd']
                                ],
                                'P-Value': [
                                    results['regression']['p_values']['Market'],
                                    results['regression']['p_values']['SMB'],
                                    results['regression']['p_values']['HML'],
                                    results['regression']['p_values']['UMD']
                                ]
                            })
                            
                            # Add significance markers
                            def add_significance(p):
                                if p < 0.01:
                                    return '***'
                                elif p < 0.05:
                                    return '**'
                                elif p < 0.1:
                                    return '*'
                                return ''
                            
                            betas_df['Significance'] = betas_df['P-Value'].apply(add_significance)
                            st.dataframe(betas_df.style.format({
                                'Beta': '{:.3f}',
                                'P-Value': '{:.4f}'
                            }), use_container_width=True)
                            
                            st.caption("Significance: *** p<0.01, ** p<0.05, * p<0.1")
                        
                        with col2:
                            # Beta bar chart
                            fig_beta, ax = plt.subplots(figsize=(8, 5))
                            factors = ['Market', 'SMB', 'HML', 'UMD']
                            beta_values = [
                                results['regression']['beta_market'],
                                results['regression']['beta_smb'],
                                results['regression']['beta_hml'],
                                results['regression']['beta_umd']
                            ]
                            colors = ['green' if b > 0 else 'red' for b in beta_values]
                            
                            ax.bar(factors, beta_values, color=colors, alpha=0.7)
                            ax.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
                            ax.set_title('Factor Exposures')
                            ax.set_ylabel('Beta Coefficient')
                            ax.grid(True, alpha=0.3, axis='y')
                            
                            st.pyplot(fig_beta)
                            plt.close()
                        
                        st.markdown("---")
                        
                        # Factor Contributions
                        st.subheader("Return Attribution")
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.dataframe(
                                results['contributions'].style.format({
                                    'Contribution': '{:.2%}',
                                    'Percentage': '{:.1f}%'
                                }),
                                use_container_width=True
                            )
                        
                        with col2:
                            # Waterfall chart
                            fig_contrib, ax = plt.subplots(figsize=(8, 5))
                            contrib_values = results['contributions']['Contribution'].values
                            factors = results['contributions'].index.tolist()
                            
                            colors_contrib = ['gold' if f == 'Alpha' else 'skyblue' for f in factors]
                            ax.bar(factors, contrib_values, color=colors_contrib, alpha=0.7)
                            
                            for i, v in enumerate(contrib_values):
                                ax.text(i, v, f"{v:.1%}", ha='center', 
                                       va='bottom' if v > 0 else 'top', fontsize=10)
                            
                            ax.set_title('Factor Contribution to Returns')
                            ax.set_ylabel('Annualized Return Contribution')
                            ax.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
                            ax.grid(True, alpha=0.3, axis='y')
                            plt.xticks(rotation=45)
                            
                            st.pyplot(fig_contrib)
                            plt.close()
                        
                        st.markdown("---")
                        
                        # Full visualization (saved figure)
                        st.subheader("Complete Factor Attribution Report")
                        st.image(f'results/figures/factor_attribution_{strategy_type}.png')
                        
                        # Interpretation
                        st.info(f"""
                        **Interpretation:**
                        
                        **Alpha ({results['regression']['alpha']:.2%}):** This is your "skill-based" return after controlling for factor exposures. 
                        {results['contributions'].loc['Alpha', 'Percentage']:.1f}% of your returns come from alpha.
                        
                        **Information Ratio ({results['information_ratio']['information_ratio']:.3f}):** 
                        {'Excellent' if results['information_ratio']['information_ratio'] > 1.0 else 'Good' if results['information_ratio']['information_ratio'] > 0.5 else 'Moderate'} 
                        - measures alpha per unit of active risk.
                        
                        **R² ({results['regression']['r_squared']:.1%}):** {results['regression']['r_squared']*100:.1f}% of your returns are explained by these factors. 
                        The remaining {(1-results['regression']['r_squared'])*100:.1f}% is idiosyncratic (strategy-specific).
                        
                        **Market Beta ({results['regression']['beta_market']:.2f}):** 
                        {'High' if abs(results['regression']['beta_market']) > 1.2 else 'Moderate' if abs(results['regression']['beta_market']) > 0.8 else 'Low'} 
                        market exposure - your strategy moves {abs(results['regression']['beta_market']):.1f}x with the market.
                        """)
                        
                except Exception as e:
                    st.error(f"Error running factor attribution: {str(e)}")
                    st.info("Factor attribution requires historical data from 2018 onwards to fetch Fama-French factors.")
    else:
        st.info("👈 Run a backtest first to enable factor attribution analysis")

# ============================================
# FOOTER
# ============================================

st.markdown("---")
st.markdown("""
### About This Dashboard
Built with Python, Streamlit, and professional quant finance libraries.  
Demonstrates walk-forward optimization, risk management, and Monte Carlo simulation.

**Features:**
- 4 trading strategies (MA, MACD, RSI, Bollinger Bands)
- Real-time parameter tuning
- Comprehensive risk analysis
- Monte Carlo simulation
- Strategy comparison framework

*Developed for quantitative finance portfolio demonstration*
""")