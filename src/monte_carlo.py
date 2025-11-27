import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from src.backtest import fetch_data
from src.strategies import run_strategy

# ============================================
# MONTE CARLO SIMULATION ENGINE
# ============================================

def monte_carlo_simulation(strategy_data, num_simulations=1000, time_horizon_days=252):
    """
    Run Monte Carlo simulation on strategy returns.
    
    Concept: Take historical daily returns, randomly sample them
    (with replacement), and project forward to see range of outcomes.
    
    YOUR TASK:
    1. Extract historical returns from strategy_data
    2. For each simulation:
       a. Randomly sample returns (with replacement)
       b. Calculate cumulative return path
       c. Store final return
    3. Analyze distribution of outcomes
    Think about:
    - Why sample WITH replacement? (Allows same day to appear multiple times)
    - Is this realistic? (Assumes returns are independent - they're not!)
    - What does the spread tell us? (Range of possible outcomes)
    
    Parameters:
    - strategy_data: DataFrame with strategy returns
    - num_simulations: How many paths to simulate (1000-10000)
    - time_horizon_days: How far forward to project (252 = 1 year)
    
    Returns:
    - Dictionary with simulation results
    """
    
    # Extract clean returns
    returns = strategy_data['strategy_return'].dropna()
    
    # YOUR TASK: Initialize storage for simulation paths
    # Hint: Create numpy array of shape (num_simulations, time_horizon_days)
    # simulation_paths = np.zeros((???, ???))
    simulation_paths =np.zeros((num_simulations, time_horizon_days))
    final_returns = np.zeros(num_simulations)
    print(f"Running {num_simulations} Monte Carlo simulations...")
    print(f"Time horizon: {time_horizon_days} days")
    print(f"Historical returns: {len(returns)} days\n")
    
    # YOUR TASK: Run simulations
    for sim in range(num_simulations):
        if sim % 100 == 0:
            print(f"  Simulation {sim}/{num_simulations}")
        
        # YOUR TASK: 
        # 1. Randomly sample returns (with replacement)
        # Hint: np.random.choice(returns, size=time_horizon_days, replace=True)
        sampled_returns =np.random.choice(returns, size=time_horizon_days, replace=True)    
        
        # 2. Calculate cumulative return path
        # Hint: (1 + sampled_returns).cumprod() - 1
        
        cumulative_path = (1 + sampled_returns).cumprod() - 1
        
        # 3. Store the path and final return
        simulation_paths[sim, :] = cumulative_path 
        final_returns[sim] = cumulative_path[-1]
    # Calculate statistics
    results = {
        'simulation_paths': simulation_paths,
        'final_returns': final_returns,
        'mean_return': np.mean(final_returns) , # YOUR TASK: np.mean(final_returns),
        'median_return':np.median(final_returns), # YOUR TASK: np.median(final_returns),
        'std_return':   np.std(final_returns),# YOUR TASK: np.std(final_returns),
        'percentile_5': np.percentile(final_returns, 5), # YOUR TASK: np.percentile(final_returns, 5),
        'percentile_25':np.percentile(final_returns, 25), # YOUR TASK: np.percentile(final_returns, 25),
        'percentile_75':np.percentile(final_returns, 75), # YOUR TASK: np.percentile(final_returns, 75),
        'percentile_95':np.percentile(final_returns, 75),# YOUR TASK: np.percentile(final_returns, 95),
        'best_case':np.max(final_returns), # YOUR TASK: np.max(final_returns),
        'worst_case': np.min(final_returns),# YOUR TASK: np.min(final_returns),
        'prob_positive':(final_returns > 0).sum() / num_simulations, # YOUR TASK: (final_returns > 0).sum() / num_simulations,
        'prob_beat_10pct': (final_returns > 0.10).sum() / num_simulations,# YOUR TASK: (final_returns > 0.10).sum() / num_simulations,
    }
    
    return results


# ============================================
# RISK OF RUIN ANALYSIS
# ============================================

def calculate_risk_of_ruin(strategy_data, initial_capital=100000, 
                           ruin_threshold=0.5, num_simulations=1000):
    """
    Calculate probability of losing X% of capital.
    
    YOUR TASK:
    1. Run Monte Carlo with drawdown tracking
    2. Count how many simulations hit the ruin threshold
    3. Calculate probability
    
    Think about:
    - This is the MOST IMPORTANT metric for risk management
    - 50% drawdown means $100k → $50k
    - Many traders quit after 30-40% loss
    
    Returns probability of hitting ruin threshold
    """
    returns = strategy_data['strategy_return'].dropna()
    ruin_count = 0
    
    print(f"\nCalculating risk of ruin...")
    print(f"Ruin threshold: {ruin_threshold:.0%} drawdown")
    for sim in range(num_simulations):
        # Sample returns
        sampled_returns = np.random.choice(returns, size=252, replace=True)
        
        # YOUR TASK: Track wealth over time
        # Start with initial_capital, apply returns each day
        wealth = initial_capital
        max_wealth = initial_capital
        
        for daily_return in sampled_returns:
            # YOUR TASK: Update wealth
            wealth =  daily_return * wealth + wealth   
            # YOUR CODE - apply daily_return to wealth
            max_wealth = min(max_wealth, wealth)
            # YOUR CODE - track running maximum
            
            # Calculate drawdown from peak
            drawdown = (max_wealth - wealth) / max_wealth
            
            # Check if we hit ruin threshold
            if drawdown >= ruin_threshold:
                ruin_count += 1
                break  # Stop this simulation
    
    risk_of_ruin = ruin_count / num_simulations
    
    return risk_of_ruin


# ============================================
# VISUALIZATION
# ============================================

def plot_monte_carlo_results(mc_results, strategy_name='Strategy'):
    """
    Create comprehensive Monte Carlo visualization.
    
    YOUR TASK: Create 4 charts showing different aspects
    """
    
    fig = plt.figure(figsize=(16, 12))
    
    # CHART 1: Simulation paths (spaghetti chart)
    ax1 = plt.subplot(2, 2, 1)
    
    # YOUR TASK: Plot multiple simulation paths
    # Hint: Plot first 100 paths with low alpha for visibility
    # for i in range(100):
    #     ax1.plot(mc_results['simulation_paths'][i, :], alpha=0.1, color='blue')
    
    # YOUR CODE HERE
    for i in range(100):
        ax1.plot(mc_results['simulation_paths'][i, :], alpha=0.1, color='blue')     

    ax1.set_title(f'Monte Carlo Paths: {strategy_name}', fontsize=14, fontweight='bold')
    ax1.set_xlabel('Days')
    ax1.set_ylabel('Cumulative Return')
    ax1.grid(True, alpha=0.3)
    
    # CHART 2: Distribution of final returns (histogram)
    ax2 = plt.subplot(2, 2, 2)
    
    # YOUR TASK: Create histogram of final returns
    # Hint: ax2.hist(mc_results['final_returns'], bins=50, ...)
    
    # YOUR CODE HERE
    ax2.hist(mc_results['final_returns'], bins=50, color='skyblue', edgecolor='black')  
    # Add vertical lines for percentiles
    ax2.axvline(mc_results['percentile_5'], color='red', linestyle='--', 
                label='5th percentile', linewidth=2)
    ax2.axvline(mc_results['median_return'], color='green', linestyle='-',
                label='Median', linewidth=2)
    ax2.axvline(mc_results['percentile_95'], color='blue', linestyle='--',
                label='95th percentile', linewidth=2)
    
    ax2.set_title('Distribution of Returns', fontsize=14, fontweight='bold')
    ax2.set_xlabel('Final Return')
    ax2.set_ylabel('Frequency')
    ax2.legend()
    ax2.grid(True, alpha=0.3, axis='y')
    
    # CHART 3: Confidence intervals over time
    ax3 = plt.subplot(2, 2, 3)
    
    # YOUR TASK: Calculate percentiles at each time step
    # Hint: Use np.percentile on simulation_paths axis=0
    
    days = np.arange(mc_results['simulation_paths'].shape[1])
    
    p5 =  np.percentile(mc_results['simulation_paths'], 5, axis=0)
    # YOUR CODE: np.percentile(..., 5, axis=0)
    p25 = np.percentile(mc_results['simulation_paths'], 25, axis=0)
     # YOUR CODE
    p50 = np.percentile(mc_results['simulation_paths'], 50, axis=0)
     # YOUR CODE: median
    p75 = np.percentile(mc_results['simulation_paths'], 75, axis=0)
    # YOUR CODE
    p95 = np.percentile(mc_results['simulation_paths'], 95, axis=0)
    # YOUR CODE
    
    ax3.fill_between(days, p5, p95, alpha=0.2, color='blue', label='90% Confidence')
    ax3.fill_between(days, p25, p75, alpha=0.3, color='blue', label='50% Confidence')
    ax3.plot(days, p50, color='darkblue', linewidth=2, label='Median Path')
    
    ax3.set_title('Confidence Intervals Over Time', fontsize=14, fontweight='bold')
    ax3.set_xlabel('Days')
    ax3.set_ylabel('Cumulative Return')
    ax3.legend()
    ax3.grid(True, alpha=0.3)
    
    # CHART 4: Statistics summary
    ax4 = plt.subplot(2, 2, 4)
    ax4.axis('off')
    
    stats_text = f"""
    MONTE CARLO SIMULATION RESULTS
    {'='*50}
    
    Expected Return:      {mc_results['mean_return']:.2%}
    Median Return:        {mc_results['median_return']:.2%}
    Std Deviation:        {mc_results['std_return']:.2%}
    
    {'='*50}
    PERCENTILES
    {'='*50}
    
    Best Case (95th):     {mc_results['percentile_95']:.2%}
    75th Percentile:      {mc_results['percentile_75']:.2%}
    Median (50th):        {mc_results['median_return']:.2%}
    25th Percentile:      {mc_results['percentile_25']:.2%}
    Worst Case (5th):     {mc_results['percentile_5']:.2%}
    
    {'='*50}
    PROBABILITIES
    {'='*50}
    
    Prob(Return > 0):     {mc_results['prob_positive']:.1%}
    Prob(Return > 10%):   {mc_results['prob_beat_10pct']:.1%}
    
    {'='*50}
    RANGE
    {'='*50}
    
    Best Simulation:      {mc_results['best_case']:.2%}
    Worst Simulation:     {mc_results['worst_case']:.2%}
    """
    
    ax4.text(0.1, 0.5, stats_text, fontsize=10, family='monospace',
             verticalalignment='center')
    
    plt.tight_layout()
    plt.savefig(f'results/figures/monte_carlo_{strategy_name}.png', 
                dpi=300, bbox_inches='tight')
    print(f"\n✅ Saved to results/figures/monte_carlo_{strategy_name}.png")
    plt.show()


# ============================================
# MAIN EXECUTION
# ============================================

if __name__ == "__main__":
    print("MONTE CARLO SIMULATION\n")
    print("="*60)
    
    # Fetch data and run strategy
    data = fetch_data('SPY', '2018-01-01', '2024-01-01')
    strategy_data, metrics = run_strategy(data, 'MACD')
    
    # Run Monte Carlo
    mc_results = monte_carlo_simulation(strategy_data, 
                                       num_simulations=1000,
                                       time_horizon_days=252)
    
    # Calculate risk of ruin
    risk_50pct = calculate_risk_of_ruin(strategy_data, ruin_threshold=0.50)
    risk_30pct = calculate_risk_of_ruin(strategy_data, ruin_threshold=0.30)
    
    print("\n" + "="*60)
    print("RISK OF RUIN ANALYSIS")
    print("="*60)
    print(f"Probability of 30% drawdown: {risk_30pct:.1%}")
    print(f"Probability of 50% drawdown: {risk_50pct:.1%}")
    
    # Visualize
    plot_monte_carlo_results(mc_results, 'MACD')
    
    print("\n✅ Phase 3.1 Complete!")