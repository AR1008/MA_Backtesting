import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from src.strategies import run_strategy
from src.backtest import fetch_data

# ============================================
# RISK MANAGEMENT TECHNIQUE 1: VOLATILITY SIZING
# ============================================

def apply_volatility_position_sizing(data, target_volatility=0.15, lookback=20):
    """
    Adjust position size based on recent volatility.
    
    Concept: When volatility is high, reduce position size.
    When volatility is low, increase position size.
    This keeps risk constant regardless of market conditions.
    
    Your task:
    1. Calculate rolling volatility
    2. Calculate position multiplier = target_vol / current_vol
    3. Apply to strategy returns
    
    Think about:
    - Why does this help? (Reduces exposure during volatile periods)
    - What's a reasonable target volatility? (10-20% annualized)
    - Should there be min/max limits? (Yes! Don't go 0% or 300%)
    """
    
    # Calculate rolling volatility (annualized)
    rolling_vol = data['market_return'].rolling(lookback).std() * np.sqrt(252)
    # Calculate position multiplier
    # YOUR TASK: position_multiplier = target_volatility / rolling_vol
    # But cap it between 0.5 and 2.0 to avoid extremes
    position_multiplier = target_volatility / rolling_vol
    position_multiplier = position_multiplier.clip(0.5, 2.0)  # Limit range
    
    # Apply to position
    data['vol_adjusted_position'] = data['position'] * position_multiplier
    
    # Calculate adjusted returns
    data['vol_adjusted_return'] = data['market_return'] * data['vol_adjusted_position']
    data['cumulative_vol_adjusted_return'] = (1 + data['vol_adjusted_return']).cumprod() - 1
    
    return data


# ============================================
# RISK MANAGEMENT TECHNIQUE 2: STOP-LOSS
# ============================================

def apply_stop_loss(data, stop_loss_pct=0.05):
    """
    Exit position if loss exceeds threshold.
    
    Concept: Cut losses short. If a trade goes against you by X%,
    exit immediately to prevent larger losses.
    
    Your task:
    1. Track entry price for each position
    2. Calculate current P&L from entry
    3. Exit if loss exceeds stop_loss_pct
    
    Think about:
    - Does this always improve performance? (No! Can exit early)
    - When is stop-loss helpful? (Trending markets with clear direction)
    - What's the downside? (Whipsawed out of positions that recover)
    """
    data['stop_loss_position'] = 0.0
    data['entry_price'] = np.nan
    
    in_position = False
    entry_price = 0
    
    for i in range(1, len(data)):
        # Check if we should enter
        if data['position'].iloc[i] == 1 and not in_position:
            # Enter position
            in_position = True
            entry_price = float(data['Close'].iloc[i])  # Convert to float
            data.loc[data.index[i], 'entry_price'] = entry_price
            data.loc[data.index[i], 'stop_loss_position'] = 1.0
            
        elif in_position:
            # Check stop-loss
            current_price = float(data['Close'].iloc[i])  # Convert to float
            pnl = (current_price - entry_price) / entry_price
            
            if pnl < -stop_loss_pct:
                # Stop-loss triggered
                in_position = False
                data.loc[data.index[i], 'stop_loss_position'] = 0.0
            elif data['position'].iloc[i] == 0:
                # Strategy exit signal
                in_position = False
                data.loc[data.index[i], 'stop_loss_position'] = 0.0
            else:
                # Hold position
                data.loc[data.index[i], 'stop_loss_position'] = 1.0
    
    # Calculate returns with stop-loss
    data['stop_loss_return'] = data['market_return'] * data['stop_loss_position'].shift(1)
    data['cumulative_stop_loss_return'] = (1 + data['stop_loss_return']).cumprod() - 1
    
    return data


# ============================================
# RISK MANAGEMENT TECHNIQUE 3: DRAWDOWN CONTROL
# ============================================

def apply_drawdown_control(data, max_drawdown_threshold=0.10):
    """
    Reduce position size during drawdown periods.
    
    Concept: When strategy is in drawdown, reduce exposure to limit
    further losses. Scale back up as drawdown recovers.
    
    Your task:
    1. Calculate current drawdown
    2. If drawdown > threshold, reduce position proportionally
    3. Scale back to full position as drawdown recovers
    
    Think about:
    - Is this trend-following or mean-reverting? (Trend-following)
    - Could this lock in losses? (Yes, but prevents catastrophic losses)
    - What's a good threshold? (10-15% drawdown)
    """
    
    # Calculate cumulative returns and drawdown
    cum_returns = (1 + data['strategy_return']).cumprod() - 1
    wealth = 1 + cum_returns
    running_max = wealth.cummax()
    drawdown = (running_max - wealth) / running_max
    
    # Calculate position multiplier based on drawdown
    # YOUR TASK: 
    # If drawdown < threshold: full position (multiplier = 1.0)
    # If drawdown > threshold: reduce position proportionally
    # Example: if drawdown = 20% and threshold = 10%, 
    #          multiplier = max(0.5, 1 - (drawdown - threshold))
    
    position_multiplier = np.where(
        drawdown < max_drawdown_threshold,
        1.0,  # Full position
        np.maximum(0.5, 1 - (drawdown - max_drawdown_threshold) * 2)  # Scaled down
    )
    
    # Apply to position
    data['dd_controlled_position'] = data['position'] * position_multiplier
    
    # Calculate adjusted returns
    data['dd_controlled_return'] = data['market_return'] * data['dd_controlled_position']
    data['cumulative_dd_controlled_return'] = (1 + data['dd_controlled_return']).cumprod() - 1
    
    return data


# ============================================
# COMPARISON FRAMEWORK
# ============================================

def compare_risk_management_techniques(ticker='SPY', start='2018-01-01', end='2024-01-01',
                                       strategy_name='MACD', strategy_params={}):
    """
    Compare base strategy with risk management overlays.
    """
    
    print(f"Testing risk management techniques on {strategy_name}...")
    
    # Get base strategy
    data = fetch_data(ticker, start, end)
    strategy_data, base_metrics = run_strategy(data.copy(), strategy_name, **strategy_params)
    
    if strategy_data is None:
        print("Strategy failed")
        return
    
    # Apply each risk management technique
    print("\n1. Applying volatility-based position sizing...")
    vol_data = apply_volatility_position_sizing(strategy_data.copy())
    
    print("2. Applying stop-loss (5%)...")
    stop_data = apply_stop_loss(strategy_data.copy(), stop_loss_pct=0.05)
    
    print("3. Applying drawdown control (10% threshold)...")
    dd_data = apply_drawdown_control(strategy_data.copy(), max_drawdown_threshold=0.10)
    
    # Calculate metrics for each
    results = []
    
    # Base strategy
    results.append({
        'Method': 'Base Strategy',
        'Total Return': base_metrics['Total Return'],
        'Sharpe Ratio': base_metrics['Sharpe Ratio'],
        'Max Drawdown': base_metrics['Max Drawdown']
    })
    
    # Volatility sizing
    vol_metrics = calculate_risk_adjusted_metrics(vol_data, 'vol_adjusted_return')
    results.append({
        'Method': 'Volatility Sizing',
        'Total Return': vol_metrics['Total Return'],
        'Sharpe Ratio': vol_metrics['Sharpe Ratio'],
        'Max Drawdown': vol_metrics['Max Drawdown']
    })
    
    # Stop-loss
    stop_metrics = calculate_risk_adjusted_metrics(stop_data, 'stop_loss_return')
    results.append({
        'Method': 'Stop-Loss (5%)',
        'Total Return': stop_metrics['Total Return'],
        'Sharpe Ratio': stop_metrics['Sharpe Ratio'],
        'Max Drawdown': stop_metrics['Max Drawdown']
    })
    
    # Drawdown control
    dd_metrics = calculate_risk_adjusted_metrics(dd_data, 'dd_controlled_return')
    results.append({
        'Method': 'Drawdown Control',
        'Total Return': dd_metrics['Total Return'],
        'Sharpe Ratio': dd_metrics['Sharpe Ratio'],
        'Max Drawdown': dd_metrics['Max Drawdown']
    })
    
    # Create comparison
    comparison_df = pd.DataFrame(results)
    
    # Visualize
    plot_risk_management_comparison(strategy_data, vol_data, stop_data, dd_data, comparison_df)
    
    return comparison_df


def calculate_risk_adjusted_metrics(data, return_column):
    """Calculate metrics for risk-adjusted returns."""
    returns = data[return_column].dropna()
    
    total_return = (1 + returns).prod() - 1
    ann_return = (1 + total_return)**(252/len(returns)) - 1
    ann_vol = returns.std() * np.sqrt(252)
    sharpe = (ann_return - 0.02) / ann_vol if ann_vol > 0 else 0
    
    # Calculate drawdown
    cum_returns = (1 + returns).cumprod()
    running_max = cum_returns.cummax()
    drawdown = (running_max - cum_returns) / running_max
    max_dd = drawdown.max()
    
    return {
        'Total Return': total_return,
        'Annualized Return': ann_return,
        'Sharpe Ratio': sharpe,
        'Max Drawdown': max_dd
    }


def plot_risk_management_comparison(base_data, vol_data, stop_data, dd_data, metrics_df):
    """Create visualization comparing all risk management techniques."""
    
    fig = plt.figure(figsize=(18, 10))
    
    # Chart 1: Cumulative returns comparison
    ax1 = plt.subplot(2, 2, 1)
    ax1.plot(base_data.index, base_data['cumulative_strategy_return'], 
             label='Base Strategy', linewidth=2)
    ax1.plot(vol_data.index, vol_data['cumulative_vol_adjusted_return'],
             label='Volatility Sizing', linewidth=2, alpha=0.8)
    ax1.plot(stop_data.index, stop_data['cumulative_stop_loss_return'],
             label='Stop-Loss', linewidth=2, alpha=0.8)
    ax1.plot(dd_data.index, dd_data['cumulative_dd_controlled_return'],
             label='Drawdown Control', linewidth=2, alpha=0.8)
    
    ax1.set_title('Cumulative Returns: Risk Management Comparison', 
                  fontsize=14, fontweight='bold')
    ax1.set_ylabel('Cumulative Return')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # Chart 2: Sharpe ratio comparison
    ax2 = plt.subplot(2, 2, 2)
    ax2.bar(metrics_df['Method'], metrics_df['Sharpe Ratio'], color='steelblue')
    ax2.set_title('Sharpe Ratio Comparison', fontsize=14, fontweight='bold')
    ax2.set_ylabel('Sharpe Ratio')
    ax2.axhline(y=1.0, color='green', linestyle='--', alpha=0.5, label='Sharpe = 1.0')
    ax2.legend()
    ax2.grid(True, alpha=0.3, axis='y')
    plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45, ha='right')
    
    # Chart 3: Max drawdown comparison
    ax3 = plt.subplot(2, 2, 3)
    ax3.bar(metrics_df['Method'], metrics_df['Max Drawdown'] * 100, color='coral')
    ax3.set_title('Maximum Drawdown Comparison', fontsize=14, fontweight='bold')
    ax3.set_ylabel('Max Drawdown (%)')
    ax3.grid(True, alpha=0.3, axis='y')
    plt.setp(ax3.xaxis.get_majorticklabels(), rotation=45, ha='right')
    
    # Chart 4: Metrics table
    ax4 = plt.subplot(2, 2, 4)
    ax4.axis('off')
    
    table_text = "RISK MANAGEMENT COMPARISON\n" + "="*50 + "\n\n"
    for idx, row in metrics_df.iterrows():
        table_text += f"{row['Method']:<20}\n"
        table_text += f"  Total Return:  {row['Total Return']:>8.2%}\n"
        table_text += f"  Sharpe Ratio:  {row['Sharpe Ratio']:>8.3f}\n"
        table_text += f"  Max Drawdown:  {row['Max Drawdown']:>8.2%}\n\n"
    
    ax4.text(0.1, 0.5, table_text, fontsize=10, family='monospace',
             verticalalignment='center')
    
    plt.tight_layout()
    plt.savefig('results/figures/risk_management_comparison.png', dpi=300, bbox_inches='tight')
    print("\n✅ Saved to results/figures/risk_management_comparison.png")
    plt.show()


# ============================================
# MAIN EXECUTION
# ============================================

if __name__ == "__main__":
    print("Testing Risk Management Techniques...\n")
    
    results = compare_risk_management_techniques(
        ticker='SPY',
        start='2018-01-01',
        end='2024-01-01',
        strategy_name='MACD',
        strategy_params={}
    )
    
    print("\n" + "="*60)
    print("RESULTS SUMMARY")
    print("="*60)
    print(results.to_string(index=False))
    
    print("\n✅ Phase 2.2 Complete!")