import yfinance as yf
import pandas as pd
import numpy as np
from itertools import product
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns
from src.backtest import calculate_metrics, calculate_moving_averages,generate_signals,calculate_returns


# Import your existing backtest function
# We'll modify your code to be reusable

# ============================================
# STEP 1: Make Your Backtest Reusable
# ============================================

def run_ma_backtest(data, short_window, long_window):
    """
    Run a complete MA backtest and return metrics.
    
    Your task: Take your existing code and wrap it in this function
    so we can call it with different parameters easily.
    
    Hint: Copy your calculate_moving_averages, generate_signals,
    calculate_returns, and calculate_metrics functions here.
    
    Returns:
    - Dictionary with all performance metrics
    """
    data_copy = data.copy()  # CRITICAL: Don't modify original data
    
    data_copy=calculate_moving_averages(data_copy, short_window, long_window)
    data_copy=generate_signals(data_copy)
    data_copy=calculate_returns(data_copy)
    data_copy = data_copy.dropna()
    metrics = calculate_metrics(data_copy)

    return metrics
    pass


# ============================================
# STEP 2: Parameter Grid Generator
# ============================================

def generate_parameter_grid():
    """
    Create all combinations of MA parameters to test.
    
    Your task:
    1. Define ranges for short and long windows
    2. Create all valid combinations (short < long)
    3. Return list of (short, long) tuples
    
    Think about:
    - What's a reasonable range? (5-100 days?)
    - How many combinations is too many? (start with ~50-100)
    - Should you test every number or skip some? (e.g., every 5 days)
    
    Hint: Use range(start, stop, step) to create sequences
    Hint: Use nested loops or itertools.product()
    """
    short_windows = range(5,51,5)
    long_windows = range(20,201,10)
    
    combinations = []
    # YOUR CODE: Create list of (short, long) where short < long
    for short in short_windows:
        for long in long_windows:
            if short < long:
                combinations.append((short,long))
    return combinations
    pass
# ============================================
# STEP 3: Walk-Forward Optimization Engine
# ============================================

def walk_forward_optimization(ticker, start_date, end_date, train_years=3, test_months=12):
    """Perform walk-forward optimization."""
    
    # Fetch all data once
    print(f"Fetching data for {ticker}...")
    data = yf.download(ticker, start=start_date, end=end_date, progress=False)
    data = data[['Close']].copy()
    data = data.dropna()
    
    # Generate all parameter combinations to test
    param_grid = generate_parameter_grid()
    print(f"Testing {len(param_grid)} parameter combinations per window...")
    
    # Define walk-forward windows more explicitly
    walks = [
        ('2018-01-01', '2020-12-31', '2021-01-01', '2021-12-31'),
        ('2019-01-01', '2021-12-31', '2022-01-01', '2022-12-31'),
        ('2020-01-01', '2022-12-31', '2023-01-01', '2023-12-31'),
    ]
    
    walk_forward_results = []
    
    for window_num, (train_start, train_end, test_start, test_end) in enumerate(walks):
        print(f"\nWindow {window_num + 1}/{len(walks)}")
        print(f"  Training: {train_start} to {train_end}")
        print(f"  Testing:  {test_start} to {test_end}")
        
        # Split data
        train_data = data[train_start:train_end].copy()
        test_data = data[test_start:test_end].copy()
        
        if len(train_data) < 200:
            print(f"  Skipping - insufficient training data")
            continue
        
        # Test all parameters on training data
        train_results = []
        print(f"  Testing {len(param_grid)} combinations on training data...")
        
        for short, long in param_grid:
            try:
                metrics = run_ma_backtest(train_data.copy(), short, long)
                if metrics is None:
                    continue
                train_results.append({
                    'short': short,
                    'long': long,
                    'sharpe': metrics['Sharpe Ratio'],
                    'return': metrics['Total Return']
                })
            except Exception as e:
                # Skip if this combination fails (e.g., not enough data)
                continue
        
        if not train_results:
            print(f"  No valid results for this window")
            continue
        
        # Find best parameters (highest Sharpe on training data)
        best_params = max(train_results, key=lambda x: x['sharpe'])
        print(f"  Best params: {best_params['short']}/{best_params['long']} (Train Sharpe: {best_params['sharpe']:.3f})")
        
        # Test best parameters on out-of-sample test data
        test_metrics = run_ma_backtest(test_data.copy(), best_params['short'], best_params['long'])
        if test_metrics is None:
            print("  Test failed — skipping this window")
            continue
        print(f"  Test Sharpe: {test_metrics['Sharpe Ratio']:.3f} (Degradation: {best_params['sharpe'] - test_metrics['Sharpe Ratio']:.3f})")
        
        # Store results
        walk_forward_results.append({
            'window': window_num + 1,
            'train_period': f"{train_start} to {train_end}",
            'test_period': f"{test_start} to {test_end}",
            'best_short': best_params['short'],
            'best_long': best_params['long'],
            'train_sharpe': best_params['sharpe'],
            'test_sharpe': test_metrics['Sharpe Ratio'],
            'test_return': test_metrics['Total Return'],
            'test_drawdown': test_metrics['Max Drawdown']
        })
    
    return pd.DataFrame(walk_forward_results)



# ============================================
# STEP 4: Heatmap Visualization
# ============================================

def plot_parameter_heatmap(data, param_grid):
    """
    Create a heatmap showing Sharpe ratio for all parameter combinations.
    
    This visualization shows:
    - X-axis: Short MA window
    - Y-axis: Long MA window  
    - Color: Sharpe ratio (darker = better)
    
    Your task:
    1. Test all parameter combinations on full dataset
    2. Create 2D grid of results
    3. Plot heatmap using seaborn
    
    Think about:
    - This tests on FULL dataset (shows overfitting risk)
    - Compare this to walk-forward results to see the difference
    """
    # YOUR CODE HERE
    short_windows = sorted(set([short for short, long in param_grid]))
    long_windows = sorted(set([long for short, long in param_grid]))
    
    # Create empty DataFrame with proper structure
    heatmap_data = pd.DataFrame(index=long_windows, columns=short_windows, dtype=float)

    for short, long in param_grid:
        if short < long:
            metrics = run_ma_backtest(data, short, long)
            heatmap_data.at[long, short] = metrics['Sharpe Ratio']

    plt.figure(figsize=(12,8))
    sns.heatmap(heatmap_data.astype(float), annot=True, fmt=".2f", cmap="YlGnBu")
    plt.title('Parameter Heatmap: Sharpe Ratio')
    plt.xlabel('Short MA Window')
    plt.ylabel('Long MA Window')
    plt.show()  
    pass


# ============================================
# STEP 5: Main Execution
# ============================================

if __name__ == "__main__":
    
    # Run walk-forward optimization
    print("Starting walk-forward optimization...")
    print("This will take 2-5 minutes depending on parameter grid size...")
    
    results = walk_forward_optimization(
        ticker='SPY',
        start_date='2018-01-01',
        end_date='2024-01-01'
    )
    
    # Print results
    print("\n=== WALK-FORWARD OPTIMIZATION RESULTS ===")
    print(results)
    
    # Calculate average out-of-sample performance
    print("\n=== AVERAGE OUT-OF-SAMPLE PERFORMANCE ===")
    print(f"Mean Test Sharpe: {results['test_sharpe'].mean():.3f}")
    print(f"Mean Test Return: {results['test_return'].mean():.2%}")
    print(f"Mean Test Drawdown: {results['test_drawdown'].mean():.2%}")
    
    # Show the danger of in-sample optimization
    print("\n=== OVERFITTING WARNING ===")
    print(f"Average In-Sample Sharpe: {results['train_sharpe'].mean():.3f}")
    print(f"Average Out-of-Sample Sharpe: {results['test_sharpe'].mean():.3f}")
    print(f"Degradation: {(results['train_sharpe'].mean() - results['test_sharpe'].mean()):.3f}")
    print("\nThis degradation shows why walk-forward validation matters!")
    
    # Create visualizations
    # YOUR CODE: Add parameter heatmap
    data = yf.download('SPY', start='2018-01-01', end='2024-01-01')
    data = data[['Close']]
    data = data.dropna()
    data.index = pd.to_datetime(data.index)
    data.sort_index(inplace=True)
    param_grid = generate_parameter_grid()
    plot_parameter_heatmap(data, param_grid)    

    # YOUR CODE: Add walk-forward results bar chart
    bar_data = results[['window', 'test_sharpe']]
    plt.figure(figsize=(10,6))
    sns.barplot(x='window', y='test_sharpe', data=bar_data)
    plt.title('Walk-Forward Test Sharpe Ratios by Window')
    plt.xlabel('Window Number')
    plt.ylabel('Test Sharpe Ratio')
    plt.show()
    pass