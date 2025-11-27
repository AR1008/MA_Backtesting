"""
Factor Attribution Analysis
Decomposes strategy returns into factor exposures using regression analysis.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import pandas_datareader as pdr
from datetime import datetime
from src.backtest import fetch_data
from src.strategies import run_strategy
# ============================================
# FACTOR DATA FETCHING
# ============================================

def fetch_fama_french_factors(start_date, end_date):
    """
    Fetch Fama-French factors from Ken French's data library.
    
    Returns:
    - Market: Market excess return (Rm - Rf)
    - SMB: Small Minus Big (size factor)
    - HML: High Minus Low (value factor)
    - Rf: Risk-free rate
    
    YOUR TASK: Implement factor data fetching
    Hints:
    - Use pandas_datareader: pdr.DataReader('F-F_Research_Data_Factors_daily', 'famafrench')
    - Data comes as percentage, divide by 100
    - Match dates with strategy data
    - Return DataFrame with columns: ['Market', 'SMB', 'HML', 'Rf']
    """
    
    # YOUR CODE HERE
    try:
        # Fetch Fama-French 3 factors (daily)
        ff_data = pdr.DataReader('F-F_Research_Data_Factors_daily', 'famafrench', start=start_date, end=end_date)
        
        # Extract the first DataFrame (daily data)
        ff_daily = ff_data[0]
        
        # Convert from percentage to decimal
        ff_daily = ff_daily / 100.0
        
        # Filter by date range
        ff_daily = ff_daily.loc[start_date:end_date]
        # YOUR CODE: filter between start_date and end_date
        
        # Rename columns for clarity
        ff_daily.columns = ['Market', 'SMB', 'HML', 'Rf']
        
        return ff_daily
        
    except Exception as e:
        print(f"Error fetching Fama-French factors: {e}")
        return None

def fetch_momentum_factor(start_date, end_date):
    """
    Fetch momentum factor (UMD - Up Minus Down).
    
    YOUR TASK: Implement momentum factor fetching
    Hints:
    - Use pandas_datareader: pdr.DataReader('F-F_Momentum_Factor_daily', 'famafrench')
    - Convert percentage to decimal
    - Return Series with momentum values
    """
    
    # YOUR CODE HERE
    try:
        mom_data = pdr.DataReader('F-F_Momentum_Factor_daily', 'famafrench', start=start_date, end=end_date)
        # YOUR CODE: fetch momentum factor
        mom_daily = mom_data[0]
        # YOUR CODE: extract daily data
        mom_daily = mom_daily / 100.0
        # YOUR CODE: convert to decimal
        mom_daily = mom_daily.loc[start_date:end_date]
        # YOUR CODE: filter by date
        mom_daily.columns = ['UMD']
        
        return mom_daily
        
    except Exception as e:
        print(f"Error fetching momentum factor: {e}")
        return None

# ============================================
# FACTOR REGRESSION ANALYSIS
# ============================================

def run_factor_regression(strategy_returns, factor_data):
    """
    Run multi-factor regression to decompose returns.
    
    Model: R_strategy = α + β₁*Market + β₂*SMB + β₃*HML + β₄*UMD + ε
    
    YOUR TASK: Implement regression analysis
    Hints:
    - Use statsmodels: import statsmodels.api as sm
    - Align dates between strategy_returns and factor_data
    - Calculate excess returns: strategy_returns - Rf
    - Run OLS regression: sm.OLS(y, X).fit()
    - Extract: alpha, betas, R², t-stats, p-values
    
    Returns:
    - Dictionary with regression results
    """
    
    import statsmodels.api as sm
    
    # YOUR CODE HERE
    if isinstance(strategy_returns, pd.Series):
        strategy_returns = strategy_returns.to_frame(name='strategy_return')

    # Step 1: Merge strategy returns with factor data
    merged_data = pd.merge(strategy_returns, factor_data, left_index=True, right_index=True, how='inner')
    # YOUR CODE: merge on date index
    
    # Step 2: Calculate excess returns (strategy - risk-free rate)
    merged_data['Excess_Return'] = merged_data['strategy_return'] - merged_data['Rf']
    # YOUR CODE
    
    # Step 3: Prepare regression variables
    # Y = excess returns (dependent variable)
    y = merged_data['Excess_Return']
    # YOUR CODE
    
    # X = factor returns (independent variables)
    X = merged_data[['Market', 'SMB', 'HML', 'UMD']]
    X = sm.add_constant(X)  # Add intercept
    
    # Step 4: Run regression
    model = sm.OLS(y, X).fit()
    # YOUR CODE: sm.OLS(y, X).fit()
    
    # Step 5: Extract results
    results = {
        'alpha': model.params['const'] * 252,  # Annualized alpha
        'beta_market': model.params['Market'],
        'beta_smb': model.params['SMB'],
        'beta_hml': model.params['HML'],
        'beta_umd': model.params['UMD'],
        'r_squared': model.rsquared,
        't_stats': model.tvalues.to_dict(),
        'p_values': model.pvalues.to_dict(),
        'residuals': model.resid,
        'model': model
    }
    
    return results

# ============================================
# PERFORMANCE ATTRIBUTION
# ============================================

def calculate_factor_contributions(regression_results, factor_data):
    """
    Calculate how much each factor contributed to total returns.
    
    Contribution = β * factor_mean_return * number_of_days
    
    YOUR TASK: Implement contribution calculation
    Hints:
    - For each factor, multiply: beta * average_factor_return * trading_days
    - Sum all contributions
    - Calculate percentage attribution
    
    Returns:
    - DataFrame with factor contributions
    """
    
    # YOUR CODE HERE
    
    # Calculate average daily returns for each factor
    factor_means = factor_data.mean()
    # YOUR CODE: factor_data.mean()
    beta_market = regression_results['beta_market']
    beta_smb = regression_results['beta_smb']
    beta_hml = regression_results['beta_hml']
    beta_umd = regression_results['beta_umd']
    # Calculate contributions (annualized)
    contributions = {
        'Alpha': regression_results['alpha'],
        'Market': beta_market * factor_means['Market'] * 252,
        # YOUR CODE: beta_market * factor_mean * 252
        'SMB':beta_smb * factor_means['SMB'] * 252,
          # YOUR CODE
        'HML': beta_hml * factor_means['HML'] * 252,
        # YOUR CODE
        'UMD': beta_umd * factor_means['UMD'] * 252
        # YOUR CODE
    }
    
    # Convert to DataFrame
    contrib_df = pd.DataFrame.from_dict(contributions, orient='index', columns=['Contribution'])
    
    # Calculate percentage attribution
    total_contribution = contrib_df['Contribution'].sum()
    contrib_df['Percentage'] = contrib_df['Contribution'] / total_contribution * 100
    
    return contrib_df

# ============================================
# INFORMATION RATIO
# ============================================

def calculate_information_ratio(regression_results):
    """
    Calculate Information Ratio = Alpha / Tracking Error
    
    IR measures risk-adjusted excess return after accounting for factor exposures.
    
    YOUR TASK: Calculate IR
    Hints:
    - Tracking error = std(residuals) * sqrt(252)
    - IR = annualized_alpha / tracking_error
    - IR > 0.5 is good, > 1.0 is excellent
    """
    
    # YOUR CODE HERE
    alpha = regression_results['alpha']
    residuals = regression_results['residuals']
    
    tracking_error = residuals.std() * np.sqrt(252)
    # YOUR CODE: std of residuals, annualized
    
    information_ratio = alpha / tracking_error
    # YOUR CODE: alpha / tracking_error
    
    return {
        'information_ratio': information_ratio,
        'tracking_error': tracking_error,
        'alpha': alpha
    }

# ============================================
# VISUALIZATION
# ============================================

def plot_factor_attribution(regression_results, contributions, strategy_name='Strategy'):
    """
    Create comprehensive factor attribution visualization.
    
    Charts:
    1. Factor exposure (beta) bar chart
    2. Contribution to returns waterfall chart
    3. Regression diagnostics (residuals)
    4. Factor correlation matrix
    
    YOUR TASK: Implement visualization
    """
    
    fig = plt.figure(figsize=(16, 12))
    
    # Chart 1: Factor Exposures (Betas)
    ax1 = plt.subplot(2, 2, 1)
    betas = {
        'Market': regression_results['beta_market'],
        'SMB': regression_results['beta_smb'],
        'HML': regression_results['beta_hml'],
        'UMD': regression_results['beta_umd']
    }

    # ADD THIS:
    factors = list(betas.keys())
    beta_values = list(betas.values())
    colors = ['green' if b > 0 else 'red' for b in beta_values]

    ax1.bar(factors, beta_values, color=colors, alpha=0.7)
    ax1.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
    ax1.set_title('Factor Exposures (Betas)')
    ax1.set_ylabel('Beta Coefficient')
    ax1.grid(True, alpha=0.3, axis='y')

    # Add significance markers
    for i, (factor, beta) in enumerate(betas.items()):
        p_value = regression_results['p_values'][factor]
        if p_value < 0.01:
            ax1.text(i, beta, '***', ha='center', va='bottom' if beta > 0 else 'top', fontsize=14)
        elif p_value < 0.05:
            ax1.text(i, beta, '**', ha='center', va='bottom' if beta > 0 else 'top', fontsize=14)
        elif p_value < 0.1:
            ax1.text(i, beta, '*', ha='center', va='bottom' if beta > 0 else 'top', fontsize=14)
    
    # YOUR CODE: Create bar chart of betas
    
    ax1.set_title('Factor Exposures (Betas)')
    ax1.set_ylabel('Beta Coefficient')
    
    # Chart 2: Contribution Waterfall
    ax2 = plt.subplot(2, 2, 2)
    # YOUR CODE HERE
    # Hint: Waterfall chart showing cumulative contributions
    contrib_values = contributions['Contribution'].values
    factors = contributions.index.tolist()
    cumulative = np.cumsum(contrib_values)
    ax2.bar(factors, contrib_values, color='skyblue')
    for i, v in enumerate(contrib_values):
        ax2.text(i, v + 0.001, f"{v:.2%}", ha='center', va='bottom')

    ax2.set_title('Factor Contribution to Returns')
    ax2.set_ylabel('Annualized Return Contribution')
    
    # Chart 3: Residual Analysis
    ax3 = plt.subplot(2, 2, 3)

    # ADD THIS:
    residuals = regression_results['residuals']
    ax3.hist(residuals, bins=50, alpha=0.7, color='skyblue', edgecolor='black', density=True)

    # Overlay normal distribution
    mu, sigma = residuals.mean(), residuals.std()
    x = np.linspace(residuals.min(), residuals.max(), 100)
    ax3.plot(x, stats.norm.pdf(x, mu, sigma), 'r-', linewidth=2, label='Normal Distribution')

    ax3.axvline(0, color='black', linestyle='--', linewidth=1)
    ax3.set_title('Regression Residuals')
    ax3.set_xlabel('Residual')
    ax3.set_ylabel('Density')
    ax3.legend()
    ax3.grid(True, alpha=0.3)
    
    ax3.set_title('Regression Residuals')
    ax3.set_xlabel('Residual')
    
    # Chart 4: Summary Statistics
    ax4 = plt.subplot(2, 2, 4)
    ax4.axis('off')
    
    # YOUR CODE: Create text summary of key metrics
    ir_results = calculate_information_ratio(regression_results)
    
    summary_text = f"""
    FACTOR ATTRIBUTION SUMMARY
    ═══════════════════════════
    
    Alpha (annualized): {regression_results['alpha']:.2%}
    Information Ratio: {ir_results['information_ratio']:.3f}
    R-squared: {regression_results['r_squared']:.3f}
    Tracking Error: {ir_results['tracking_error']:.2%}
    
    FACTOR EXPOSURES:
    Market Beta: {regression_results['beta_market']:.3f}
    SMB Beta: {regression_results['beta_smb']:.3f}
    HML Beta: {regression_results['beta_hml']:.3f}
    UMD Beta: {regression_results['beta_umd']:.3f}
    """
    
    ax4.text(0.1, 0.5, summary_text, fontsize=11, family='monospace',
             verticalalignment='center')
    
    plt.tight_layout()
    return fig

# ============================================
# MAIN EXECUTION
# ============================================

def analyze_strategy_factors(strategy_data, strategy_name='Strategy'):
    """
    Complete factor attribution analysis pipeline.
    
    Steps:
    1. Fetch factor data
    2. Run regression
    3. Calculate contributions
    4. Calculate information ratio
    5. Create visualizations
    
    YOUR TASK: Implement the pipeline
    """
    
    print(f"\n{'='*60}")
    print(f"FACTOR ATTRIBUTION ANALYSIS: {strategy_name}")
    print(f"{'='*60}\n")
    
    # Step 1: Get date range from strategy data
    start_date = strategy_data.index.min()
    end_date = strategy_data.index.max()
    
    print(f"Fetching factor data from {start_date.date()} to {end_date.date()}...")
    
    # Step 2: Fetch factors
    ff_factors = fetch_fama_french_factors(start_date, end_date)
    mom_factor = fetch_momentum_factor(start_date, end_date)
    
    if ff_factors is None or mom_factor is None:
        print("Error: Could not fetch factor data")
        return None
    
    # Merge all factors
    factor_data = pd.concat([ff_factors, mom_factor], axis=1)
    
    print(f"✓ Fetched {len(factor_data)} days of factor data")
    
    # Step 3: Run regression
    print("\nRunning factor regression...")
    regression_results = run_factor_regression(strategy_data['strategy_return'], factor_data)
    
    print(f"✓ Regression R² = {regression_results['r_squared']:.3f}")
    
    # Step 4: Calculate contributions
    print("\nCalculating factor contributions...")
    contributions = calculate_factor_contributions(regression_results, factor_data)
    
    print("\nFactor Contributions:")
    print(contributions)
    
    # Step 5: Calculate IR
    ir_results = calculate_information_ratio(regression_results)
    print(f"\nInformation Ratio: {ir_results['information_ratio']:.3f}")
    print(f"Tracking Error: {ir_results['tracking_error']:.2%}")
    print(f"Alpha: {regression_results['alpha']:.2%}")
    
    # Step 6: Create visualization
    print("\nGenerating visualization...")
    fig = plot_factor_attribution(regression_results, contributions, strategy_name)
    
    # Save figure
    import os
    os.makedirs('results/figures', exist_ok=True)
    fig.savefig(f'results/figures/factor_attribution_{strategy_name}.png', 
                dpi=300, bbox_inches='tight')
    print(f"✓ Saved to results/figures/factor_attribution_{strategy_name}.png")
    
    return {
        'regression': regression_results,
        'contributions': contributions,
        'information_ratio': ir_results,
        'figure': fig
    }

# ============================================
# TESTING
# ============================================

if __name__ == '__main__':
    
    print("Loading strategy data...")
    data = fetch_data('SPY', '2018-01-01', '2024-01-01')
    strategy_data, metrics = run_strategy(data, 'MACD')
    
    print(f"\nStrategy Performance:")
    print(f"Total Return: {metrics['Total Return']:.2%}")
    print(f"Sharpe Ratio: {metrics['Sharpe Ratio']:.2f}")
    
    # Run factor attribution
    results = analyze_strategy_factors(strategy_data, 'MACD')
    
    print("\n" + "="*60)
    print("ANALYSIS COMPLETE!")
    print("="*60)