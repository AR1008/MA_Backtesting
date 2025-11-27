import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from src.strategies import run_strategy
from src.backtest import fetch_data

# ============================================
# REGIME DETECTION ALGORITHMS
# ============================================

def detect_regime_sma_slope(data, window=50, threshold=0.0001):
    """
    Detect regime based on SMA slope.
    
    Concept: 
    - Bull market: Price trending up (positive slope)
    - Bear market: Price trending down (negative slope)
    - Sideways: Flat slope
    
    Your task:
    1. Calculate SMA
    2. Calculate slope of SMA (change over time)
    3. Classify regime based on slope
    
    Think about:
    - Why SMA instead of price? (Smoother, less noise)
    - What's a good threshold? (Too small = too sensitive)
    """
    
    # Calculate SMA
    data['SMA'] = data['Close'].rolling(window).mean()
    
    # Calculate slope (rate of change)
    data['SMA_slope'] = data['SMA'].pct_change(periods=window)
    
    # Classify regime
    data['regime'] = 'Sideways'
    data.loc[data['SMA_slope'] > threshold, 'regime'] = 'Bull'
    data.loc[data['SMA_slope'] < -threshold, 'regime'] = 'Bear'
    
    return data


def detect_regime_volatility(data, window=30, high_vol_threshold=0.20, low_vol_threshold=0.10):
    """
    Detect regime based on volatility.
    
    Concept:
    - High volatility: Crisis/panic (VIX-like)
    - Low volatility: Calm markets
    - Medium volatility: Normal
    
    Your task:
    1. Calculate rolling volatility
    2. Classify based on thresholds
    
    Think about:
    - High vol usually means bear markets
    - Low vol usually means bull markets
    - But not always! (2017 = low vol bull)
    """
    
    # Calculate rolling volatility (annualized)
    returns = data['Close'].pct_change()
    data['volatility'] = returns.rolling(window).std() * np.sqrt(252)
    
    # Classify regime
    data['vol_regime'] = 'Medium'
    data.loc[data['volatility'] > high_vol_threshold, 'vol_regime'] = 'High Volatility'
    data.loc[data['volatility'] < low_vol_threshold, 'vol_regime'] = 'Low Volatility'
    
    return data


def detect_regime_trend_strength(data, window=50):
    """
    Detect regime using ADX-like trend strength.
    
    Concept:
    - Strong trend: Price moving consistently in one direction
    - Weak trend: Choppy, sideways movement
    
    Your task:
    1. Calculate how far price is from moving average
    2. Strong deviation = strong trend
    3. Weak deviation = sideways
    
    Simplified version of ADX indicator
    """
    
    # Calculate SMA
    data['SMA'] = data['Close'].rolling(window).mean()
    
    # Calculate distance from SMA (normalized)
    close_vals = data['Close'].squeeze()  # Convert DataFrame to Series
    sma_vals = data['SMA'].squeeze()
    data['distance_from_sma'] = ((close_vals - sma_vals) / sma_vals).abs()
        
    # Classify trend strength
    data['trend_strength'] = 'Weak Trend'
    data.loc[data['distance_from_sma'] > 0.03, 'trend_strength'] = 'Strong Trend'
    
    return data


# ============================================
# STRATEGY PERFORMANCE BY REGIME
# ============================================

def analyze_strategy_by_regime(ticker='SPY', start='2018-01-01', end='2024-01-01'):
    """
    Test all strategies across different market regimes.
    """
    
    print("Analyzing strategy performance by market regime...\n")
    
    # Fetch data
    data = fetch_data(ticker, start, end)
    
    # Detect regimes
    data = detect_regime_sma_slope(data)
    data = detect_regime_volatility(data)
    data = detect_regime_trend_strength(data)
    
    # Test strategies
    # Test strategies
    strategies_to_test = {
        'MA (10/50)': ('MA', {'short': 10, 'long': 50}),
        'MACD': ('MACD', {}),
        'RSI': ('RSI', {}),
        'BB': ('BB', {})
    }

    results = []

    # Keep CLEAN data for strategies
    clean_data = fetch_data(ticker, start, end)

    for strategy_name, (strat_type, params) in strategies_to_test.items():
        print(f"Testing {strategy_name}...")
        
        # Run strategy on CLEAN data
        strat_data, metrics = run_strategy(clean_data.copy(), strat_type, **params)
        
        if strat_data is None:
            print(f"  ❌ Strategy returned None")
            continue
        
        # Simple alignment - just copy regime column matching by index
        strat_data['regime'] = data.loc[strat_data.index, 'regime']
        
        # Drop any rows where regime is NaN (didn't align)
        strat_data = strat_data[strat_data['regime'].notna()]
        
        print(f"  ✅ {len(strat_data)} days with regime data")
        
        # Calculate returns by regime
        for regime in ['Bull', 'Bear', 'Sideways']:
            regime_mask = strat_data['regime'] == regime
            if regime_mask.sum() > 0:
                regime_returns = strat_data.loc[regime_mask, 'strategy_return']
                
                # Calculate metrics for this regime
                total_days = regime_mask.sum()
                avg_return = regime_returns.mean() * 252  # Annualized
                volatility = regime_returns.std() * np.sqrt(252)
                sharpe = (avg_return - 0.02) / volatility if volatility > 0 else 0
                
                results.append({
                    'Strategy': strategy_name,
                    'Regime': regime,
                    'Days': total_days,
                    'Avg Annual Return': avg_return,
                    'Volatility': volatility,
                    'Sharpe Ratio': sharpe
                })
        
    results_df = pd.DataFrame(results)
    
    # ADD THIS CHECK:
    if len(results_df) == 0:
        print("\n❌ ERROR: No results generated!")
        print("This usually means:")
        print("  - Regime detection created NaN values")
        print("  - Strategy data didn't align with regime data")
        print("\nDebugging info:")
        print(f"Total data points: {len(data)}")
        print(f"Regime distribution:\n{data['regime'].value_counts()}")
        return None, data
    
    print(f"\n✅ Generated {len(results_df)} regime-strategy combinations")
    
    # Create visualizations
    plot_regime_analysis(data, results_df)
    
    return results_df, data


def plot_regime_analysis(data, results_df):
    """Create comprehensive regime analysis visualizations."""
    
    fig = plt.figure(figsize=(20, 12))
    
    # ============================================
    # CHART 1: Price with Regime Coloring
    # ============================================
    ax1 = plt.subplot(3, 2, 1)
    
    # Plot price
    ax1.plot(data.index, data['Close'], linewidth=1, color='black', alpha=0.5)
    
    # Color background by regime
    regime_colors = {'Bull': 'green', 'Bear': 'red', 'Sideways': 'gray'}
    
    current_regime = None
    regime_start = data.index[0]
    
    for i in range(len(data)):
        idx = data.index[i]
        regime_val = data['regime'].iloc[i]  # Use .iloc to get scalar
        if pd.notna(regime_val) and regime_val != current_regime:
            if current_regime is not None:
                ax1.axvspan(regime_start, idx, alpha=0.2, 
                        color=regime_colors.get(current_regime, 'gray'))
            current_regime = regime_val
            regime_start = idx
    
    # Fill last regime
    if current_regime is not None:
        ax1.axvspan(regime_start, data.index[-1], alpha=0.2,
                   color=regime_colors.get(current_regime, 'gray'))
    
    ax1.set_title('Market Regimes Over Time', fontsize=14, fontweight='bold')
    ax1.set_ylabel('Price')
    ax1.grid(True, alpha=0.3)
    
    # Add legend
    from matplotlib.patches import Patch
    legend_elements = [Patch(facecolor='green', alpha=0.3, label='Bull'),
                       Patch(facecolor='red', alpha=0.3, label='Bear'),
                       Patch(facecolor='gray', alpha=0.3, label='Sideways')]
    ax1.legend(handles=legend_elements)
    
    # ============================================
    # CHART 2: Regime Distribution
    # ============================================
    ax2 = plt.subplot(3, 2, 2)
    
    regime_counts = data['regime'].value_counts()
    ax2.pie(regime_counts, labels=regime_counts.index, autopct='%1.1f%%',
            colors=[regime_colors.get(r, 'gray') for r in regime_counts.index])
    ax2.set_title('Market Regime Distribution', fontsize=14, fontweight='bold')
    
    # ============================================
    # CHART 3: Strategy Performance by Regime (Heatmap)
    # ============================================
    ax3 = plt.subplot(3, 2, 3)
    
    # Pivot data for heatmap
    heatmap_data = results_df.pivot(index='Strategy', columns='Regime', values='Sharpe Ratio')
    
    sns.heatmap(heatmap_data, annot=True, fmt='.2f', cmap='RdYlGn', center=0, 
                ax=ax3, cbar_kws={'label': 'Sharpe Ratio'})
    ax3.set_title('Strategy Sharpe Ratio by Regime', fontsize=14, fontweight='bold')
    
    # ============================================
    # CHART 4: Returns by Regime (Bar Chart)
    # ============================================
    ax4 = plt.subplot(3, 2, 4)
    
    # Group by strategy and regime
    regime_order = ['Bull', 'Sideways', 'Bear']
    
    for regime in regime_order:
        regime_data = results_df[results_df['Regime'] == regime]
        x_pos = np.arange(len(regime_data['Strategy'].unique()))
        
        ax4.bar(x_pos + regime_order.index(regime) * 0.25, 
                regime_data['Avg Annual Return'] * 100,
                width=0.25, label=regime, 
                color=regime_colors.get(regime, 'gray'), alpha=0.7)
    
    ax4.set_xlabel('Strategy')
    ax4.set_ylabel('Avg Annual Return (%)')
    ax4.set_title('Strategy Returns by Regime', fontsize=14, fontweight='bold')
    ax4.set_xticks(x_pos + 0.25)
    ax4.set_xticklabels(results_df['Strategy'].unique(), rotation=45, ha='right')
    ax4.legend()
    ax4.grid(True, alpha=0.3, axis='y')
    ax4.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
    
    # ============================================
    # CHART 5: Volatility Regimes
    # ============================================
    ax5 = plt.subplot(3, 2, 5)
    
    ax5.plot(data.index, data['volatility'] * 100, linewidth=1, color='orange')
    ax5.axhline(y=20, color='red', linestyle='--', label='High Vol Threshold', alpha=0.5)
    ax5.axhline(y=10, color='green', linestyle='--', label='Low Vol Threshold', alpha=0.5)
    ax5.fill_between(data.index, 0, data['volatility'] * 100, alpha=0.3, color='orange')
    
    ax5.set_title('Market Volatility Over Time', fontsize=14, fontweight='bold')
    ax5.set_ylabel('Annualized Volatility (%)')
    ax5.legend()
    ax5.grid(True, alpha=0.3)
    
    # ============================================
    # CHART 6: Best Strategy by Regime
    # ============================================
    ax6 = plt.subplot(3, 2, 6)
    ax6.axis('off')
    
    # Find best strategy for each regime
    summary_text = "REGIME-BASED STRATEGY SELECTION\n" + "="*50 + "\n\n"
    
    for regime in ['Bull', 'Bear', 'Sideways']:
        regime_data = results_df[results_df['Regime'] == regime]
        if len(regime_data) > 0:
            best_idx = regime_data['Sharpe Ratio'].idxmax()
            best_strategy = regime_data.loc[best_idx]
            
            summary_text += f"{regime.upper()} MARKET:\n"
            summary_text += f"  Best Strategy: {best_strategy['Strategy']}\n"
            summary_text += f"  Sharpe Ratio:  {best_strategy['Sharpe Ratio']:.3f}\n"
            summary_text += f"  Avg Return:    {best_strategy['Avg Annual Return']:.2%}\n"
            summary_text += f"  Days:          {best_strategy['Days']:.0f}\n\n"
    
    summary_text += "\n" + "="*50 + "\n"
    summary_text += "KEY INSIGHT:\n"
    summary_text += "Different strategies excel in different conditions.\n"
    summary_text += "Adaptive approach > single strategy!"
    
    ax6.text(0.1, 0.5, summary_text, fontsize=11, family='monospace',
             verticalalignment='center', bbox=dict(boxstyle='round',
             facecolor='lightyellow', alpha=0.5))
    
    plt.tight_layout()
    plt.savefig('results/figures/regime_analysis.png', dpi=300, bbox_inches='tight')
    print("\n✅ Saved to results/figures/regime_analysis.png")
    plt.show()


# ============================================
# MAIN EXECUTION
# ============================================

if __name__ == "__main__":
    print("Starting Regime Analysis...\n")
    
    results_df, data = analyze_strategy_by_regime(
        ticker='SPY',
        start='2018-01-01',
        end='2024-01-01'
    )
    
    if results_df is not None:
        print("\n" + "="*80)
        print("REGIME ANALYSIS RESULTS")
        print("="*80)
        print(results_df.to_string(index=False))
        
        print("\n✅ Phase 2.3 Complete!")
        print("\n🎉 PHASE 2 FULLY COMPLETE!")
    else:
        print("\n❌ Regime analysis failed - check debugging output above")