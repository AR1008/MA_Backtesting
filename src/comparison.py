import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from src.backtest import fetch_data
from src.strategies import run_strategy

def comprehensive_strategy_comparison(ticker='SPY', start='2018-01-01', end='2024-01-01'):
    """
    Run comprehensive comparison of all strategies.
    
    Your task:
    1. Test all strategies
    2. Calculate extended metrics
    3. Create comparison visualizations
    4. Save results to CSV
    """
    
    print(f"Fetching data for {ticker}...")
    data = fetch_data(ticker, start, end)
    
    # Define all strategies to test
    strategies_config = {
        'Buy & Hold': None,  # Benchmark
        'MA (10/50)': ('MA', {'short': 10, 'long': 50}),
        'MA (50/200)': ('MA', {'short': 50, 'long': 200}),
        'MACD': ('MACD', {}),
        'RSI': ('RSI', {}),
        'Bollinger Bands': ('BB', {}),
    }
    
    results = []
    strategy_data = {}
    
    # Calculate buy & hold benchmark first
    benchmark_return = (data['Close'].iloc[-1] / data['Close'].iloc[0]) - 1
    
    for name, config in strategies_config.items():
        print(f"\nTesting {name}...")
        
        if name == 'Buy & Hold':
            # Benchmark metrics
            returns = data['Close'].pct_change()
            cum_returns = (1 + returns).cumprod() - 1
            
            # Calculate drawdown
            wealth = 1 + cum_returns
            running_max = wealth.cummax()
            drawdown = (running_max - wealth) / running_max
            
            # Calculate metrics
            ann_return = float((1 + benchmark_return)**(252/len(data)) - 1)
            ann_vol = float(returns.std() * np.sqrt(252))
            sharpe = float((ann_return - 0.02) / ann_vol)
            max_dd_value = float(drawdown.max())

            # Calculate Calmar ratio
            calmar = float(ann_return / max_dd_value if max_dd_value > 0 else 0)

            metrics = {
                'Strategy': name,
                'Total Return': float(benchmark_return),
                'Annualized Return': ann_return,
                'Annualized Volatility': ann_vol,
                'Sharpe Ratio': sharpe,
                'Max Drawdown': max_dd_value,  # Use the scalar version
                'Calmar Ratio': calmar,
                'Win Rate': None,
                'Num Trades': 0
            }
            
            strategy_data[name] = {
                'data': data.copy(),
                'cum_returns': cum_returns
            }
            
        else:
            strategy_type, params = config
            test_data, test_metrics = run_strategy(data.copy(), strategy_type, **params)
            
            if test_metrics:
                # Calculate additional metrics
                
                # YOUR TASK: Calculate Win Rate
                # Hint: What percentage of trades were profitable?
                # trades = test_data[test_data['position'].diff() != 0]
                # winning_trades = ???
                # win_rate = ???
                trades = test_data[test_data['position'].diff() != 0]
                winning_trades = trades[trades['strategy_return'] > 0]
                win_rate = len(winning_trades) / len(trades) if len(trades) > 0 else 0
                # YOUR TASK: Count number of trades
                # Hint: How many times did position change?
                # num_trades = ???
                num_trades = len(trades)

                
                # YOUR TASK: Calculate Calmar Ratio
                # Calmar = Annualized Return / Max Drawdown
                # calmar_ratio = ???
                Calmar_ratio=test_metrics['Annualized Return'] / test_metrics['Max Drawdown'] if test_metrics['Max Drawdown'] > 0 else 0
                metrics = {
                    'Strategy': name,
                    'Total Return': test_metrics['Total Return'],
                    'Annualized Return': test_metrics['Annualized Return'],
                    'Annualized Volatility': test_metrics['Annualized Volatility'],
                    'Sharpe Ratio': test_metrics['Sharpe Ratio'],
                    'Max Drawdown': test_metrics['Max Drawdown'],
                    'Calmar Ratio': Calmar_ratio,  # YOUR CODE: Fill this in
                    'Win Rate': win_rate,  # YOUR CODE: Fill this in
                    'Num Trades': num_trades  # YOUR CODE: Fill this in
                }
                
                strategy_data[name] = {
                    'data': test_data,
                    'cum_returns': test_data['cumulative_strategy_return']
                }
        
        results.append(metrics)
    
    # Create comprehensive comparison DataFrame
    comparison_df = pd.DataFrame(results)
    
    # Save to CSV
    comparison_df.to_csv('results/strategy_comparison.csv', index=False)
    print("\n✅ Saved comparison to results/strategy_comparison.csv")
    
    return comparison_df, strategy_data


def plot_strategy_comparison(comparison_df, strategy_data):
    """
    Create comprehensive comparison visualizations.
    
    Your task: Create 4 professional charts
    1. Cumulative returns (all strategies)
    2. Risk-Return scatter plot
    3. Metrics comparison bar chart
    4. Drawdown comparison
    """
    
    # Create figure with subplots
    fig = plt.figure(figsize=(16, 12))
    
    # ====================================
    # CHART 1: Cumulative Returns
    # ====================================
    ax1 = plt.subplot(2, 2, 1)
    
    # YOUR TASK: Plot cumulative returns for all strategies
    # Hint: Loop through strategy_data and plot each cum_returns
    # for name, data_dict in strategy_data.items():
    #     ax1.plot(???, label=name)
    for name, data_dict in strategy_data.items():
        ax1.plot(data_dict['cum_returns'], label=name)
    ax1.set_title('Cumulative Returns: All Strategies', fontsize=14, fontweight='bold')
    ax1.set_xlabel('Date')
    ax1.set_ylabel('Cumulative Return')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # ====================================
    # CHART 2: Risk-Return Scatter
    # ====================================
    ax2 = plt.subplot(2, 2, 2)
    
    # YOUR TASK: Create scatter plot
    # X-axis: Annualized Volatility (risk)
    # Y-axis: Annualized Return (reward)
    # Size: Sharpe Ratio (bigger = better)
    # Color: Max Drawdown (darker = worse)
    # Hint:
    # ax2.scatter(comparison_df['Annualized Volatility'],
    #            comparison_df['Annualized Return'],
    #            s=???,  # Size based on Sharpe
    #            c=???,  # Color based on drawdown
    #            alpha=0.6)
    ax2.scatter(comparison_df['Annualized Volatility'],
               comparison_df['Annualized Return'],
               s=comparison_df['Sharpe Ratio'] * 50,  # Size based on Sharpe
               c=comparison_df['Max Drawdown'],  # Color based on drawdown
               cmap='viridis',
               alpha=0.6)
    
    # Add labels for each point
    # for idx, row in comparison_df.iterrows():
    #     ax2.annotate(row['Strategy'], (???, ???))
    for idx, row in comparison_df.iterrows():
        ax2.annotate(row['Strategy'], (row['Annualized Volatility'], row['Annualized Return']))
    
    ax2.set_title('Risk-Return Profile', fontsize=14, fontweight='bold')
    ax2.set_xlabel('Annualized Volatility (Risk)')
    ax2.set_ylabel('Annualized Return')
    ax2.grid(True, alpha=0.3)
    
    # ====================================
    # CHART 3: Sharpe Ratio Comparison
    # ====================================
    ax3 = plt.subplot(2, 2, 3)
    
    # YOUR TASK: Create bar chart of Sharpe ratios
    # Hint: Use comparison_df.plot(kind='bar', ...) or sns.barplot()
    comparison_df_sorted = comparison_df.sort_values(by='Sharpe Ratio', ascending=False)
    sns.barplot(x='Strategy', y='Sharpe Ratio', data=comparison_df_sorted, ax=ax3, palette='Blues_d')

    ax3.set_title('Sharpe Ratio Comparison', fontsize=14, fontweight='bold')
    ax3.set_ylabel('Sharpe Ratio')
    ax3.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
    ax3.grid(True, alpha=0.3, axis='y')
    
    # ====================================
    # CHART 4: Drawdown Comparison
    # ====================================
    ax4 = plt.subplot(2, 2, 4)
    
    # YOUR TASK: Create bar chart of max drawdowns
    # Note: Drawdowns are negative, so plot them as positive for clarity
    comparison_df_sorted_dd = comparison_df.sort_values(by='Max Drawdown', ascending=True)
    sns.barplot(x='Strategy', y='Max Drawdown', data=comparison_df_sorted_dd, ax=ax4, palette='Reds_d')

    ax4.set_title('Maximum Drawdown Comparison', fontsize=14, fontweight='bold')
    ax4.set_ylabel('Maximum Drawdown (%)')
    ax4.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    plt.savefig('results/figures/strategy_comparison.png', dpi=300, bbox_inches='tight')
    print("✅ Saved visualization to results/figures/strategy_comparison.png")
    plt.show()


def print_comparison_table(comparison_df):
    """
    Print a beautiful formatted comparison table.
    
    Your task: Format the table nicely for terminal output
    """
    print("\n" + "="*100)
    print("COMPREHENSIVE STRATEGY COMPARISON")
    print("="*100)
    
    # YOUR TASK: Format and print the comparison
    # Hint: Use string formatting to align columns nicely
    
    # Example structure:
    # print(f"{'Strategy':<20} {'Total Return':>12} {'Sharpe':>8} {'Max DD':>10} {'Trades':>8}")
    # print("-"*100)
    # for idx, row in comparison_df.iterrows():
    #     print(f"{row['Strategy']:<20} {row['Total Return']:>12.2%} ...")
    print(f"{'Strategy':<20} {'Total Return':>15} {'Annualized Return':>20} {'Volatility':>15} {'Sharpe Ratio':>15} {'Max Drawdown':>15} {'Calmar Ratio':>15} {'Win Rate':>10} {'Num Trades':>12}")
    print("-"*130)
    for idx, row in comparison_df.iterrows():   
        print(f"{row['Strategy']:<20} {row['Total Return']:>15.2%} {row['Annualized Return']:>20.2%} {row['Annualized Volatility']:>15.2%} {row['Sharpe Ratio']:>15.2f} {row['Max Drawdown']:>15.2%} {row['Calmar Ratio']:>15.2f} {row['Win Rate']:>10.2%} {row['Num Trades']:>12}")
    pass


# ====================================
# MAIN EXECUTION
# ====================================

if __name__ == "__main__":
    print("Starting comprehensive strategy comparison...\n")
    
    # Run comparison
    comparison_df, strategy_data = comprehensive_strategy_comparison()
    
    # Print formatted table
    print_comparison_table(comparison_df)
    
    # Create visualizations
    plot_strategy_comparison(comparison_df, strategy_data)
    
    print("\n" + "="*100)
    print("✅ Phase 1 Complete!")
    print("="*100)
    print("\nKey Findings:")
    print("1. Best Sharpe Ratio:", comparison_df.loc[comparison_df['Sharpe Ratio'].idxmax(), 'Strategy'])
    print("2. Highest Return:", comparison_df.loc[comparison_df['Total Return'].idxmax(), 'Strategy'])
    print("3. Lowest Drawdown:", comparison_df.loc[comparison_df['Max Drawdown'].idxmin(), 'Strategy'])