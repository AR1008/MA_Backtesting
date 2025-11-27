from backtest import fetch_data
from strategies import run_strategy
import pandas as pd

# Fetch data
data = fetch_data('SPY', '2018-01-01', '2024-01-01')

# Test all strategies
strategies_to_test = {
    'MA_10_50': ('MA', {'short': 10, 'long': 50}),
    'MA_50_200': ('MA', {'short': 50, 'long': 200}),
    'MACD': ('MACD', {}),
    'RSI': ('RSI', {}),
    'BB': ('BB', {})
}

results = []

for name, (strategy, params) in strategies_to_test.items():
    print(f"\nTesting {name}...")
    _, metrics = run_strategy(data, strategy, **params)
    
    if metrics:
        results.append({
            'Strategy': name,
            'Total Return': metrics['Total Return'],
            'Sharpe Ratio': metrics['Sharpe Ratio'],
            'Max Drawdown': metrics['Max Drawdown']
        })

# Create comparison table
comparison = pd.DataFrame(results)
print("\n" + "="*60)
print("STRATEGY COMPARISON")
print("="*60)
print(comparison.to_string(index=False))