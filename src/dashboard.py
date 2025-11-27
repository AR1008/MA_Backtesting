import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.patches import Rectangle
from datetime import datetime
from src.backtest import fetch_data
from src.strategies import run_strategy

# Set style
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

def create_comprehensive_dashboard(ticker='SPY', start='2018-01-01', end='2024-01-01', 
                                   strategy_name='MACD', strategy_params={}):
    """
    Create an 8-chart professional dashboard for a single strategy.
    
    This showcases your ability to communicate quantitative insights visually.
    """
    
    print(f"Creating comprehensive dashboard for {strategy_name}...")
    
    # Fetch data and run strategy
    data = fetch_data(ticker, start, end)
    strategy_data, metrics = run_strategy(data.copy(), strategy_name, **strategy_params)
    
    if strategy_data is None:
        print("Strategy failed to generate signals")
        return
    
    # Create figure with 8 subplots
    fig = plt.figure(figsize=(20, 16))
    
    # ============================================
    # CHART 1: Cumulative Returns with Recession Shading
    # ============================================
    ax1 = plt.subplot(4, 2, 1)
    
    # YOUR TASK: Plot cumulative returns
    # Hint: strategy_data['cumulative_strategy_return']
    strategy_data['cumulative_market_return'] = (1 + strategy_data['Close'].pct_change().fillna(0)).cumprod() - 1   
    # BONUS: Add recession shading (COVID crash: Feb-Mar 2020)

    # ax1.axvspan(pd.Timestamp('2020-02-15'), pd.Timestamp('2020-04-01'), 
    #             alpha=0.2, color='red', label='COVID Crash')

    ax1.axvspan(pd.Timestamp('2020-02-15'), pd.Timestamp('2020-04-01'), 
                alpha=0.2, color='red', label='COVID Crash')
     # Plot cumulative returns
    ax1.plot(strategy_data.index, strategy_data['cumulative_strategy_return'], 
             linewidth=2, label=f'{strategy_name} Strategy')
    ax1.plot(strategy_data.index, strategy_data['cumulative_market_return'],
             linewidth=2, alpha=0.7, label='Buy & Hold', linestyle='--')
    
    # Add recession shading
    ax1.axvspan(pd.Timestamp('2020-02-15'), pd.Timestamp('2020-04-01'), 
                alpha=0.2, color='red', label='COVID Crash')
    
    ax1.set_title(f'Cumulative Returns: {strategy_name} Strategy', 
                  fontsize=14, fontweight='bold')
    ax1.set_ylabel('Cumulative Return')
    ax1.legend(loc='upper left')
    ax1.grid(True, alpha=0.3)
    
    # ============================================
    # CHART 2: Underwater Chart (Drawdown Over Time)
    # ============================================
    ax2 = plt.subplot(4, 2, 2)
    
    # YOUR TASK: Calculate and plot drawdown over time
    # Hint: 
    # cumulative_wealth = 1 + strategy_data['cumulative_strategy_return']
    # running_max = cumulative_wealth.cummax()
    # drawdown = (cumulative_wealth - running_max) / running_max
    # Plot as negative percentage (multiply by -100)

    cumulative_wealth = 1 + strategy_data['cumulative_strategy_return']
    running_max = cumulative_wealth.cummax()
    drawdown = (cumulative_wealth - running_max) / running_max
    
    ax2.fill_between(strategy_data.index, drawdown * 100, 0, 
                     color='red', alpha=0.3)
    ax2.plot(strategy_data.index, drawdown * 100, color='darkred', linewidth=1.5)
    
    ax2.set_title('Underwater Chart (Drawdown Over Time)', 
                  fontsize=14, fontweight='bold')
    ax2.set_ylabel('Drawdown (%)')
    ax2.set_ylim([drawdown.min() * 110, 5])  # Add some padding
    ax2.grid(True, alpha=0.3)
    ax2.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
    
    # ============================================
    # CHART 3: Rolling Sharpe Ratio (252-day window)
    # ============================================
    ax3 = plt.subplot(4, 2, 3)
    
    # YOUR TASK: Calculate rolling Sharpe ratio
    # Hint:
    # rolling_return = strategy_data['strategy_return'].rolling(252).mean() * 252
    # rolling_std = strategy_data['strategy_return'].rolling(252).std() * np.sqrt(252)
    # rolling_sharpe = (rolling_return - 0.02) / rolling_std
    
    rolling_return = strategy_data['strategy_return'].rolling(252).mean() * 252
    rolling_std = strategy_data['strategy_return'].rolling(252).std() * np.sqrt(252)
    rolling_sharpe = (rolling_return - 0.02) / rolling_std
    
    ax3.plot(strategy_data.index, rolling_sharpe, linewidth=2, color='navy')
    ax3.axhline(y=0, color='red', linestyle='--', linewidth=1, alpha=0.5)
    ax3.axhline(y=1, color='green', linestyle='--', linewidth=1, alpha=0.5, 
                label='Sharpe = 1.0')
    
    ax3.set_title('Rolling Sharpe Ratio (1-Year Window)', 
                  fontsize=14, fontweight='bold')
    ax3.set_ylabel('Sharpe Ratio')
    ax3.legend()
    ax3.grid(True, alpha=0.3)
    
    # ============================================
    # CHART 4: Monthly Returns Heatmap
    # ============================================
    ax4 = plt.subplot(4, 2, 4)
    
    # YOUR TASK: Create monthly returns heatmap
    # This is complex! Here's the structure:
    
    # 1. Resample to monthly returns
    monthly_returns = strategy_data['strategy_return'].resample('ME').apply(
        lambda x: (1 + x).prod() - 1
    )
    
    # 2. Create pivot table (year × month)
    monthly_returns_df = pd.DataFrame({
        'Return': monthly_returns.values,
        'Year': monthly_returns.index.year,
        'Month': monthly_returns.index.month
    })
    
    pivot_table = monthly_returns_df.pivot(index='Year', columns='Month', values='Return')
    
    # 3. Plot heatmap
    sns.heatmap(pivot_table * 100, annot=True, fmt='.1f', cmap='RdYlGn', 
                center=0, ax=ax4, cbar_kws={'label': 'Return (%)'})
    
    ax4.set_title('Monthly Returns Heatmap (%)', fontsize=14, fontweight='bold')
    ax4.set_xlabel('Month')
    ax4.set_ylabel('Year')
    
    # ============================================
    # CHART 5: Returns Distribution
    # ============================================
    ax5 = plt.subplot(4, 2, 5)
    
    # YOUR TASK: Plot histogram of daily returns
    # BONUS: Overlay normal distribution curve
    
    returns = strategy_data['strategy_return'].dropna()
    
    # Plot histogram
    ax5.hist(returns, bins=50, density=True, alpha=0.7, color='skyblue', 
             edgecolor='black', label='Actual Returns')
    
    # Overlay normal distribution
    mu = returns.mean()
    sigma = returns.std()
    x = np.linspace(returns.min(), returns.max(), 100)
    ax5.plot(x, (1/(sigma * np.sqrt(2 * np.pi))) * np.exp(-0.5*((x - mu)/sigma)**2),
             'r-', linewidth=2, label='Normal Distribution')
    
    ax5.set_title('Daily Returns Distribution', fontsize=14, fontweight='bold')
    ax5.set_xlabel('Daily Return')
    ax5.set_ylabel('Density')
    ax5.legend()
    ax5.grid(True, alpha=0.3, axis='y')
    
    # ============================================
    # CHART 6: Trade Analysis (Win/Loss Distribution)
    # ============================================
    ax6 = plt.subplot(4, 2, 6)
    
    # YOUR TASK: Analyze individual trades
    # 1. Find when position changes (entry/exit points)
    # 2. Calculate return for each trade
    # 3. Plot histogram of trade returns
    
    # Detect trades (when position changes)
    position_changes = strategy_data['position'].diff()
    
    # Find entry and exit points
    entries = strategy_data[position_changes == 1].index
    exits = strategy_data[position_changes == -1].index
    
    # Calculate trade returns
    trade_returns = []
    for i in range(min(len(entries), len(exits))):
        if i < len(entries) and i < len(exits) and entries[i] < exits[i]:
            entry_price = float(strategy_data.loc[entries[i], 'Close'])  # Convert to float
            exit_price = float(strategy_data.loc[exits[i], 'Close'])    # Convert to float
            trade_return = (exit_price - entry_price) / entry_price
            trade_returns.append(float(trade_return * 100))  # Convert to plain float # Convert to percentage
    
    if trade_returns:
        # Convert to numpy array to avoid matplotlib interpretation issues
        trade_returns_array = np.array(trade_returns)
        ax6.hist(trade_returns_array, bins=20, color='lightgreen', edgecolor='black', alpha=0.7)
        ax6.axvline(x=0, color='red', linestyle='--', linewidth=2, label='Break-even')
        
        ax6.set_title(f'Trade Returns Distribution ({len(trade_returns)} trades)', 
                    fontsize=14, fontweight='bold')
        ax6.set_xlabel('Trade Return (%)')
        ax6.set_ylabel('Frequency')
        ax6.legend()
        ax6.grid(True, alpha=0.3, axis='y')
    else:
        ax6.text(0.5, 0.5, 'No trades to display', ha='center', va='center')
    
    # ============================================
    # CHART 7: Rolling Volatility (30-day window)
    # ============================================
    ax7 = plt.subplot(4, 2, 7)
    
    # YOUR TASK: Calculate and plot rolling volatility
    # Hint: rolling(30).std() * np.sqrt(252) for annualized volatility
    
    rolling_vol = strategy_data['strategy_return'].rolling(30).std() * np.sqrt(252)
    
    ax7.fill_between(strategy_data.index, 0, rolling_vol * 100, 
                     alpha=0.3, color='orange')
    ax7.plot(strategy_data.index, rolling_vol * 100, 
             color='darkorange', linewidth=1.5)
    
    ax7.set_title('Rolling Volatility (30-Day Window, Annualized)', 
                  fontsize=14, fontweight='bold')
    ax7.set_ylabel('Volatility (%)')
    ax7.grid(True, alpha=0.3)
    
    # ============================================
    # CHART 8: Performance Metrics Summary Box
    # ============================================
    ax8 = plt.subplot(4, 2, 8)
    ax8.axis('off')

    # Calculate trade statistics BEFORE creating the text
    if trade_returns:
        num_trades = len(trade_returns)
        avg_trade = np.mean(trade_returns)
        win_rate = (sum(1 for r in trade_returns if r > 0) / len(trade_returns) * 100)
        best_trade = max(trade_returns)
        worst_trade = min(trade_returns)
    else:
        num_trades = 0
        avg_trade = 0
        win_rate = 0
        best_trade = 0
        worst_trade = 0

    # Create metrics summary
    metrics_text = f"""
    PERFORMANCE METRICS
    {'='*40}

    Total Return:           {metrics['Total Return']:.2%}
    Annualized Return:      {metrics['Annualized Return']:.2%}
    Annualized Volatility:  {metrics['Annualized Volatility']:.2%}

    Sharpe Ratio:           {metrics['Sharpe Ratio']:.3f}
    Maximum Drawdown:       {metrics['Max Drawdown']:.2%}

    {'='*40}

    TRADE STATISTICS
    {'='*40}

    Number of Trades:       {num_trades}
    Avg Trade Return:       {avg_trade:.2f}% if num_trades > 0 else 'N/A'
    Win Rate:               {win_rate:.1f}% if num_trades > 0 else 'N/A'

    Best Trade:             {best_trade:.2f}% if num_trades > 0 else 'N/A'
    Worst Trade:            {worst_trade:.2f}% if num_trades > 0 else 'N/A'
    """

    ax8.text(0.1, 0.5, metrics_text, fontsize=11, family='monospace',
            verticalalignment='center', bbox=dict(boxstyle='round', 
            facecolor='wheat', alpha=0.3))
    
    # Save and show
    plt.tight_layout()
    plt.savefig(f'results/figures/dashboard_{strategy_name}.png', 
                dpi=300, bbox_inches='tight')
    print(f"✅ Saved dashboard to results/figures/dashboard_{strategy_name}.png")
    plt.show()


# ============================================
# MAIN EXECUTION
# ============================================

if __name__ == "__main__":
    print("Creating Professional Dashboard...\n")
    
    # Test with MACD (best Sharpe from Phase 1)
    create_comprehensive_dashboard(
        ticker='SPY',
        start='2018-01-01',
        end='2024-01-01',
        strategy_name='MACD',
        strategy_params={}
    )
    
    print("\n✅ Dashboard Complete!")
    print("\nYou can now create dashboards for other strategies:")
    print("  - create_comprehensive_dashboard(strategy_name='RSI')")
    print("  - create_comprehensive_dashboard(strategy_name='MA', strategy_params={'short': 10, 'long': 50})")