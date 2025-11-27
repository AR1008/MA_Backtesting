import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime

# ============================================
# SECTION 1: DATA ACQUISITION
# ============================================

def fetch_data(ticker, start_date, end_date):
    """
    Fetch historical price data from Yahoo Finance.
    
    Your task:
    1. Use yf.download() to get data
    2. Make sure you get the 'Close' prices
    3. Handle any missing values (hint: dropna() or fillna())
    
    Parameters:
    - ticker: Stock symbol (e.g., 'SPY')
    - start_date: Start date string 'YYYY-MM-DD'
    - end_date: End date string 'YYYY-MM-DD'
    
    Returns:
    - DataFrame with datetime index and Close prices
    """
    data=yf.download(ticker, start=start_date, end=end_date)
    data=data[['Close']]
    data=data.dropna()
    return data
    pass



# ============================================
# SECTION 2: CALCULATE INDICATORS
# ============================================

def calculate_moving_averages(data, short_window, long_window):
    """
    Calculate short and long simple moving averages.
    
    Your task:
    1. Calculate SMA using pandas rolling() function
    2. Think about: what window size should you use?
    3. Add these as new columns to the dataframe
    
    Key concept: rolling(window=N).mean() gives you the average
    of the last N periods
    
    Parameters:
    - data: DataFrame with Close prices
    - short_window: Period for short MA (e.g., 50)
    - long_window: Period for long MA (e.g., 200)
    
    Returns:
    - DataFrame with added 'SMA_short' and 'SMA_long' columns
    """
    # YOUR CODE HERE
    # Hint: data['SMA_short'] = ???
    data['SMA_short']=data['Close'].rolling(window=short_window).mean()
    data['SMA_long']=data['Close'].rolling(window=long_window).mean()
    return data
    pass



# ============================================
# SECTION 3: GENERATE SIGNALS
# ============================================

def generate_signals(data):
    """
    Generate buy/sell signals based on MA crossover.
    
    Your task:
    1. Create a 'Signal' column: 1 when short MA > long MA, 0 otherwise
    2. Create a 'Position' column showing when we hold the stock
    3. CRITICAL: Use shift() to avoid look-ahead bias
    
    Key concept: When fast MA crosses above slow MA = BUY signal
    When fast MA crosses below slow MA = SELL signal
    
    Think about:
    - What does it mean when SMA_short > SMA_long?
    - How do you detect the crossover moment?
    - Why must you shift the signal?
    
    Returns:
    - DataFrame with added 'Signal' and 'Position' columns
    """
    # YOUR CODE HERE
    data['Signal']=0.0
    data.loc[data['SMA_short'] > data['SMA_long'], 'Signal'] = 1.0
    data['position']=data['Signal'].shift(1)
    return data
    pass


# ============================================
# SECTION 4: CALCULATE RETURNS
# ============================================

def calculate_returns(data):
    """
    Calculate strategy returns and buy-and-hold returns.
    
    Your task:
    1. Calculate daily returns from Close prices
    2. Calculate strategy returns (position * returns)
    3. Calculate cumulative returns for both
    
    Key concept: Returns = (Price_today - Price_yesterday) / Price_yesterday
    This can be done with: pct_change()
    
    Think about:
    - Why do we multiply position by returns?
    - Why shift the position by 1 day?
    - What's the difference between daily and cumulative returns?
    
    Returns:
    - DataFrame with returns columns added
    """
    # YOUR CODE HERE
    data['market_return']=data['Close'].pct_change()
    data['strategy_return']=data['market_return']*data['position']
    data['cumulative_market_return']=(1+data['market_return']).cumprod()-1
    data['cumulative_strategy_return']=(1+data['strategy_return']).cumprod()-1
    return data
    pass


# ============================================
# SECTION 5: PERFORMANCE METRICS
# ============================================

def calculate_metrics(returns):
    """
    Calculate key performance metrics.
    Your task:
    1. Total return (final cumulative return)
    2. Annualized return
    3. Annualized volatility (std dev of returns)
    4. Sharpe Ratio
    5. Maximum drawdown
    
    Formulas to implement:
    - Annualized return = (1 + total_return)^(252/num_days) - 1
    - Annualized volatility = daily_std * sqrt(252)
    - Sharpe = (annual_return - risk_free_rate) / annual_volatility
    - Max drawdown = max(peak - trough) / peak
    
    Think about:
    - Why 252? (trading days in a year)
    - What's a reasonable risk-free rate? (try 0.02 for 2%)
    - How do you find the maximum drawdown?
    
    Returns:
    - Dictionary with all metrics
    """
    # YOUR CODE HERE
    total_return=returns['cumulative_strategy_return'].iloc[-1]
    num_days=returns.shape[0]
    annualized_return=(1+total_return)**(252/num_days)-1
    daily_std=returns['strategy_return'].std()
    annualized_volatility=daily_std*(252**0.5)
    risk_free_rate=0.02
    sharpe_ratio=(annualized_return-risk_free_rate)/annualized_volatility
    cumulative_wealth = (1 + returns['cumulative_strategy_return'])
    running_max = cumulative_wealth.cummax()
    drawdown = (running_max - cumulative_wealth) / running_max
    max_drawdown = drawdown.max()
    metrics={
        'Total Return': total_return,
        'Annualized Return': annualized_return,
        'Annualized Volatility': annualized_volatility,
        'Sharpe Ratio': sharpe_ratio,
        'Max Drawdown': max_drawdown
    }
    return metrics

    pass


# ============================================
# SECTION 6: VISUALIZATION
# ============================================

def plot_results(data, strategy_metrics, benchmark_metrics):
    """
    Create visualizations for your backtest.
    Includes:
    - Cumulative returns comparison
    - Metrics displayed on the chart
    """

    market_return = data['cumulative_market_return']
    strategy_return = data['cumulative_strategy_return']

    plt.figure(figsize=(14, 7))
    plt.plot(market_return, label='Buy & Hold (Benchmark)')
    plt.plot(strategy_return, label='MA Strategy')

    plt.title('Cumulative Returns: Strategy vs Benchmark')
    plt.xlabel('Date')
    plt.ylabel('Cumulative Return')
    plt.legend()

    # ==== ADD METRICS TEXT BOX ====
    textstr = (
        f"Strategy:\n"
        f"  Total Return: {strategy_metrics['Total Return']:.2%}\n"
        f"  Annualized Return: {strategy_metrics['Annualized Return']:.2%}\n"
        f"  Volatility: {strategy_metrics['Annualized Volatility']:.2%}\n"
        f"  Sharpe: {strategy_metrics['Sharpe Ratio']:.2f}\n"
        f"  Max Drawdown: {strategy_metrics['Max Drawdown']:.2%}\n\n"
        f"Benchmark:\n"
        f"  Total Return: {benchmark_metrics['Benchmark Total Return']:.2%}\n"
        f"  Annualized Return: {benchmark_metrics['Benchmark Annualized Return']:.2%}\n"
        f"  Volatility: {benchmark_metrics['Benchmark Annualized Volatility']:.2%}\n"
        f"  Sharpe: {benchmark_metrics['Benchmark Sharpe Ratio']:.2f}\n"
        f"  Max Drawdown: {benchmark_metrics['Benchmark Max Drawdown']:.2%}"
    )

    plt.gcf().text(
        0.75, 0.3, textstr,
        fontsize=10,
        bbox=dict(facecolor='white', alpha=0.7)
    )

    # Ensure output folder exists
    import os
    os.makedirs("results/figures", exist_ok=True)

    # Save image before displaying
    plt.savefig("results/figures/cumulative_returns.png", dpi=300)
    plt.show()


# ============================================
# MAIN EXECUTION
# ============================================

if __name__ == "__main__":
    # Parameters - YOU CHOOSE THESE
    TICKER = 'SPY'  # S&P 500 ETF
    START_DATE ='2018-01-01' 
    END_DATE = '2024-01-01' 
    SHORT_WINDOW = 10 # What short MA period? (suggest: 50)
    LONG_WINDOW = 50 # What long MA period? (suggest: 200)
    
    print(f"Starting backtest for {TICKER}...")
    print(f"Period: {START_DATE} to {END_DATE}")
    print(f"MA Windows: {SHORT_WINDOW}/{LONG_WINDOW}")
    # Execute the backtest pipeline
    # YOUR CODE HERE - call each function in sequence
    data=fetch_data(TICKER, START_DATE, END_DATE)
    data = calculate_moving_averages(data, SHORT_WINDOW, LONG_WINDOW)
    data = generate_signals(data)
    data=calculate_returns(data)
    data = data.dropna()
    strategy_metrics=calculate_metrics(data)
    # --- Benchmark Total Return ---
    benchmark_total_return = data['cumulative_market_return'].iloc[-1]

    # --- Benchmark Annualized Return ---
    benchmark_annualized_return = (1 + benchmark_total_return)**(252/len(data)) - 1

    # --- Benchmark Annualized Volatility ---
    data['benchmark_return'] = data['Close'].pct_change()
    benchmark_annualized_volatility = data['benchmark_return'].std() * (252**0.5)

    # --- Benchmark Sharpe Ratio ---
    risk_free_rate = 0.02
    benchmark_sharpe_ratio = (benchmark_annualized_return - risk_free_rate) / benchmark_annualized_volatility

    # --- Benchmark Max Drawdown (FIXED) ---
    data['cumulative_benchmark_return'] = (1 + data['benchmark_return']).cumprod() - 1
    benchmark_wealth = 1 + data['cumulative_benchmark_return']
    benchmark_running_max = benchmark_wealth.cummax()
    benchmark_drawdown = (benchmark_running_max - benchmark_wealth) / benchmark_running_max
    benchmark_max_drawdown = benchmark_drawdown.max()

    # --- Store Final Metrics ---
    benchmark_metrics = {
        "Benchmark Total Return": benchmark_total_return,
        "Benchmark Annualized Return": benchmark_annualized_return,
        "Benchmark Annualized Volatility": benchmark_annualized_volatility,
        "Benchmark Sharpe Ratio": benchmark_sharpe_ratio,
        "Benchmark Max Drawdown": benchmark_max_drawdown
    }

    print("Strategy Metrics:", strategy_metrics)
    print("-------------------------")
    print("-------------------------")
    print("Benchmark Metrics:", benchmark_metrics)
    plot_results(data, strategy_metrics, benchmark_metrics)
    # 1. Fetch data
    # 2. Calculate moving averages
    # 3. Generate signals
    # 4. Calculate returns
    # 5. Calculate metrics for both strategy and benchmark
    # 6. Print results
    # 7. Create visualizations