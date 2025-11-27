import pandas as pd
import numpy as np
from src.backtest import calculate_returns, calculate_metrics, calculate_moving_averages, generate_signals
# ============================================
# STRATEGY 1: MACD CROSSOVER
# ============================================

def calculate_macd(data, fast=12, slow=26, signal=9):
    """
    Calculate MACD indicator.
    
    Concept: MACD measures momentum by comparing two EMAs.
    When fast EMA diverges from slow EMA, momentum is building.
    
    Your task:
    1. Calculate 12-day EMA (fast)
    2. Calculate 26-day EMA (slow)
    3. MACD = fast EMA - slow EMA
    4. Signal line = 9-day EMA of MACD
    
    Hint: Use .ewm(span=N, adjust=False).mean() for EMA
    
    Think about:
    - Why EMA instead of SMA? (EMA reacts faster to recent prices)
    - What does MACD > Signal mean? (Momentum is accelerating upward)
    """
    # YOUR CODE HERE
    # Calculate EMAs
    # ema_fast = ???
    # ema_slow = ???
    # data['MACD'] = ???
    # data['MACD_Signal'] = ???
    data['EMA_Fast'] = data['Close'].ewm(span=fast, adjust=False).mean()
    data['EMA_Slow'] = data['Close'].ewm(span=slow, adjust=False).mean()
    data['MACD'] = data['EMA_Fast'] - data['EMA_Slow']
    data['MACD_Signal'] = data['MACD'].ewm(span=signal, adjust=False).mean()
    pass


def generate_macd_signals(data):
    """
    Generate buy/sell signals from MACD.
    
    Trading rule:
    - Position = 1 when MACD > Signal (bullish momentum)
    - Position = 0 when MACD < Signal (bearish momentum)
    
    Your task:
    1. Create signal column
    2. CRITICAL: Shift to avoid look-ahead bias
    
    Think about:
    - This is a trend-following strategy like MA
    - But MACD responds faster to price changes
    """
    # YOUR CODE HERE
    data['Signal'] = 0.0
    data.loc[data['MACD'] > data['MACD_Signal'], 'Signal']=1.0
    data.loc[data['MACD'] < data['MACD_Signal'], 'Signal'] = 0.0
    data['position']=data['Signal'].shift(1)
    pass


# ============================================
# STRATEGY 2: RSI MEAN-REVERSION
# ============================================

def calculate_rsi(data, period=14):
    """
    Calculate RSI (Relative Strength Index).
    
    Concept: RSI measures momentum on 0-100 scale.
    - RSI > 70 = overbought (price went up too fast, likely to fall)
    - RSI < 30 = oversold (price fell too fast, likely to bounce)
    
    Your task:
    1. Calculate price changes (delta = Close - Close previous day)
    2. Separate gains and losses
    3. Calculate average gain and average loss over period
    4. Calculate RS = avg_gain / avg_loss
    5. Calculate RSI = 100 - (100 / (1 + RS))
    
    This is more complex! Here's the structure:
    
    delta = data['Close'].diff()
    
    # Separate gains and losses
    gain = delta.where(delta > 0, 0)  # Keep positive, zero out negative
    loss = -delta.where(delta < 0, 0)  # Keep negative (as positive), zero out positive
    
    # Calculate rolling averages
    avg_gain = gain.rolling(window=period).mean()
    avg_loss = loss.rolling(window=period).mean()
    
    # Calculate RS and RSI
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    
    Fill in the blanks and test!
    
    Think about:
    - Why is this OPPOSITE of MA/MACD strategies?
    - When would you want mean-reversion vs trend-following?
    """
    # YOUR CODE HERE
    delta=data['Close'].diff()
    gain=delta.where(delta>0,0)
    loss=-delta.where(delta<0,0)
    avg_gain=gain.rolling(window=period).mean()
    avg_loss=loss.rolling(window=period).mean()
    rs=avg_gain/avg_loss
    rsi=100-(100/(1+rs))
    data['RSI']=rsi
    pass


def generate_rsi_signals(data, oversold=30, overbought=70):
    """
    Generate buy/sell signals from RSI.
    
    Trading rule:
    - Position = 1 when RSI < 30 (oversold, expect bounce)
    - Position = 0 when RSI > 70 (overbought, expect drop)
    - Otherwise maintain previous position
    
    Your task:
    1. Create signal based on RSI thresholds
    2. Use forward-fill to maintain positions between signals
    3. Shift to avoid look-ahead bias
    
    Think about:
    - This buys when price is falling (contrarian!)
    - This is mean-reversion, not trend-following
    - Works best in choppy/sideways markets
    
    Hint structure:
    data['Signal'] = 0.0
    data.loc[data['RSI'] < oversold, 'Signal'] = 1.0
    data.loc[data['RSI'] > overbought, 'Signal'] = 0.0
    # Forward fill to maintain positions
    data['Signal'] = data['Signal'].replace(0, np.nan).fillna(method='ffill').fillna(0)
    data['position'] = data['Signal'].shift(1)
    """
    # YOUR CODE HERE
    data['Signal']=0.0
    data.loc[data['RSI']<oversold,'Signal']=1.0
    data.loc[data['RSI']>overbought,'Signal']=0.0
    data['Signal'] = data['Signal'].replace(0, np.nan).ffill().fillna(0)
    data['position']=data['Signal'].shift(1)
    pass


# ============================================
# STRATEGY 3: BOLLINGER BANDS
# ============================================

def calculate_bollinger_bands(data, period=20, num_std=2):
    """
    Calculate Bollinger Bands.
    
    Concept: Bollinger Bands measure volatility and extremes.
    - Price at lower band = statistically cheap (buy)
    - Price at upper band = statistically expensive (sell)
    - Bands widen when volatility increases
    
    Your task:
    1. Calculate 20-day SMA (middle band)
    2. Calculate 20-day standard deviation
    3. Upper band = SMA + (2 × StdDev)
    4. Lower band = SMA - (2 × StdDev)
    
    Hint:
    data['BB_Middle'] = data['Close'].rolling(window=period).mean()
    data['BB_Std'] = data['Close'].rolling(window=period).std()
    data['BB_Upper'] = ???
    data['BB_Lower'] = ???
    
    Think about:
    - Why 2 standard deviations? (95% of data falls within 2 σ)
    - What does it mean when price touches lower band?
    - How is this different from RSI? (uses volatility, not momentum)
    """
    # YOUR CODE HERE
    data['BB_Middle'] = data['Close'].rolling(window=period).mean()
    data['BB_Std'] = data['Close'].rolling(window=period).std()
    data['BB_Upper'] = data['BB_Middle'] + num_std * data['BB_Std']
    data['BB_Lower'] = data['BB_Middle'] - num_std * data['BB_Std']
    pass

def generate_bb_signals(data):
    """
    Generate buy/sell signals from Bollinger Bands.
    
    Trading rule:
    - Position = 1 when Close < Lower Band (price too low, buy)
    - Position = 0 when Close > Upper Band (price too high, sell)
    - Otherwise maintain previous position
    
    Your task:
    1. Create signal based on band touches
    2. Forward fill to maintain positions
    3. Shift to avoid look-ahead bias
    
    Think about:
    - This is mean-reversion like RSI
    - But uses volatility instead of momentum
    - Can work in both trending and choppy markets
    
    Similar structure to RSI signals
    """
    # YOUR CODE HERE
    """Generate buy/sell signals from Bollinger Bands."""
    data['Signal'] = 0.0
    
    # Use .values to avoid alignment issues
    close_vals = data['Close'].values
    bb_lower_vals = data['BB_Lower'].values
    bb_upper_vals = data['BB_Upper'].values
    
    # Create signals array
    signals = np.zeros(len(data))
    
    for i in range(len(data)):
        if not np.isnan(bb_lower_vals[i]) and not np.isnan(bb_upper_vals[i]):
            if close_vals[i] < bb_lower_vals[i]:
                signals[i] = 1.0  # Buy signal
            elif close_vals[i] > bb_upper_vals[i]:
                signals[i] = 0.0  # Sell signal
    
    data['Signal'] = signals
    
    # Forward fill to maintain positions between signals
    data['Signal'] = data['Signal'].replace(0, np.nan).ffill().fillna(0)
    data['position'] = data['Signal'].shift(1)

# ============================================
# UNIFIED STRATEGY RUNNER
# ============================================

def run_strategy(data, strategy_name, **params):
    """
    Run any strategy with unified interface.
    
    This function makes it easy to test all strategies
    with the same code structure.
    
    Your task: Connect all the pieces
    
    Parameters:
    - data: Price data
    - strategy_name: 'MA', 'MACD', 'RSI', or 'BB'
    - params: Strategy-specific parameters
    
    Returns:
    - Data with signals and returns calculated
    """
    """Run any strategy with unified interface."""
    data_copy = data.copy()
    
    if strategy_name == 'MA':
        calculate_moving_averages(data_copy, 
                                  params.get('short', 50), 
                                  params.get('long', 200))
        generate_signals(data_copy)  # Only call MA signals!
        
    elif strategy_name == 'MACD':
        calculate_macd(data_copy, 
                      params.get('fast', 12),
                      params.get('slow', 26),
                      params.get('signal', 9))
        generate_macd_signals(data_copy)  # Only call MACD signals!
        
    elif strategy_name == 'RSI':
        calculate_rsi(data_copy, params.get('period', 14))
        generate_rsi_signals(data_copy,
                           params.get('oversold', 30),
                           params.get('overbought', 70))  # Only call RSI signals!
        
    elif strategy_name == 'BB':
        calculate_bollinger_bands(data_copy,
                                 params.get('period', 20),
                                 params.get('num_std', 2))
        generate_bb_signals(data_copy)  # Only call BB signals!
    
    # Calculate returns AFTER signals are generated
    
    calculate_returns(data_copy)
    data_copy = data_copy.dropna()
    
    if len(data_copy) > 0:
        metrics = calculate_metrics(data_copy)
        return data_copy, metrics
    else:
        return None, None