import pandas as pd
import numpy as np
from typing import Tuple
from joblib import Parallel, delayed
from tqdm.auto import tqdm
import warnings

warnings.filterwarnings('ignore', category=RuntimeWarning)

def calculate_metrics_vectorized(returns: np.ndarray, risk_free_rate: float = 0.055) -> dict:
    """FIXED: Vectorized calculation of all risk metrics with corrected Sortino logic"""
    if len(returns) < 2 or np.isnan(returns).any():
        return {
            'volatility': np.nan,
            'downside_volatility': np.nan,
            'sharpe_ratio': np.nan,
            'sortino_ratio': np.nan
        }
    
    monthly_rf = risk_free_rate / 12
    
    # FIXED: Convert percentage returns to decimal for calculations
    # Since input is in percentage format (5 = 5%), convert to decimal (0.05)
    decimal_returns = returns / 100
    excess_returns = decimal_returns - monthly_rf
    
    # Volatility (annualized)
    volatility = np.std(decimal_returns, ddof=0) * np.sqrt(12)
    
    # Downside volatility (annualized)
    downside_returns = decimal_returns[decimal_returns < 0]
    downside_volatility = np.std(downside_returns, ddof=0) * np.sqrt(12) if len(downside_returns) > 0 else 0
    
    # Sharpe ratio
    sharpe_ratio = (np.mean(excess_returns) * 12) / volatility if volatility > 0 else np.nan
    
    # FIXED: Corrected Sortino ratio calculation
    mean_excess_return = np.mean(excess_returns) * 12
    
    if downside_volatility > 0:
        # Normal case: has downside volatility
        sortino_ratio = mean_excess_return / downside_volatility
    else:
        # Zero downside volatility case
        if mean_excess_return > 0:
            # Positive returns with no downside = excellent performance
            sortino_ratio = 999.99
        elif mean_excess_return == 0:
            # Zero excess returns with no downside = neutral
            sortino_ratio = 0.0
        else:
            # FIXED: Negative returns with no downside = worst case scenario
            sortino_ratio = -999.99
    
    # Cap infinite Sortino ratio
    if np.isinf(sortino_ratio):
        sortino_ratio = 999.99 if sortino_ratio > 0 else -999.99
    
    # Quantize to 4 decimal places
    return {
        'volatility': round(volatility, 4),
        'downside_volatility': round(downside_volatility, 4),
        'sharpe_ratio': round(sharpe_ratio, 4),
        'sortino_ratio': round(sortino_ratio, 4)
    }

# def process_scheme_optimized(scheme_data: pd.DataFrame) -> pd.DataFrame:
#     """FIXED: Optimized processing for a single scheme using vectorized operations with CORRECTED time window logic"""
#     scheme_data = scheme_data.sort_values('Date').reset_index(drop=True)
    
#     if len(scheme_data) < 12:  # Need at least 1 year of data
#         return pd.DataFrame()
    
#     scheme_code = scheme_data['Scheme Code'].iloc[0]
    
#     # FIXED: No conversion needed - data is already in percentage format
#     # calculate_metrics_vectorized will handle the conversion internally
#     returns = scheme_data['Monthly_return'].values
    
#     # Use float32 for memory optimization
#     returns = returns.astype(np.float32)
#     dates = scheme_data['Date'].values
    
#     results = []
#     periods = {'1Y': 12, '3Y': 36, '5Y': 60}
def process_scheme_optimized(scheme_data: pd.DataFrame) -> pd.DataFrame:
    """FIXED: Optimized processing for a single scheme using vectorized operations with CORRECTED time window logic"""
    scheme_data = scheme_data.sort_values('Date').reset_index(drop=True)
    
    if len(scheme_data) < 12:  # Need at least 1 year of data
        return pd.DataFrame()
    
    scheme_code = scheme_data['Scheme Code'].iloc[0]
    
    # FIXED: No conversion needed - data is already in percentage format
    # calculate_metrics_vectorized will handle the conversion internally
    returns = scheme_data['Monthly_return'].values
    
    # Use float32 for memory optimization
    returns = returns.astype(np.float32)
    dates = scheme_data['Date'].values
    
    results = []
    periods = {'1Y': 12, '3Y': 36, '5Y': 60, '10Y': 120, '20Y': 240}  # ADDED 10Y and 20Y
    
    # ... rest of the function remains the same
    
    for period_name, months in periods.items():
        if len(scheme_data) < months:
            continue
        
        # CORRECTED: Fixed rolling window calculation to use preceding months only
        # Start from position 'months' (not 'months-1') so we have enough preceding data
        for i in range(months, len(returns)):
            # CORRECTED: Use returns[i-months:i] to get preceding 'months' data
            # This excludes current month's return and uses only historical data
            window_returns = returns[i - months:i]
            
            # Only calculate if we have complete data (no NaN values)
            if len(window_returns) == months and not np.isnan(window_returns).any():
                metrics = calculate_metrics_vectorized(window_returns)
                
                # The calculation date is dates[i], but uses preceding months' data
                result_row = {
                    'Scheme Code': scheme_code,
                    'Date': dates[i],
                    f'{period_name}_volatility': metrics['volatility'],
                    f'{period_name}_downside_volatility': metrics['downside_volatility'],
                    f'{period_name}_sharpe_ratio': metrics['sharpe_ratio'],
                    f'{period_name}_sortino_ratio': metrics['sortino_ratio']
                }
                results.append(result_row)
    
    if not results:
        return pd.DataFrame()
    
    # Convert to DataFrame and merge on Date and Scheme Code
    df_list = []
    for period_name in periods.keys():
        period_results = [r for r in results if f'{period_name}_volatility' in r]
        if period_results:
            period_df = pd.DataFrame(period_results)
            df_list.append(period_df)
    
    if not df_list:
        return pd.DataFrame()
    
    # Merge all periods for this scheme
    final_df = df_list[0]
    for df in df_list[1:]:
        final_df = pd.merge(final_df, df, on=['Scheme Code', 'Date'], how='outer')
    
    return final_df

def process_scheme_batch(scheme_group):
    """Process a single scheme - wrapper for parallel processing"""
    scheme_code, scheme_data = scheme_group
    return process_scheme_optimized(scheme_data)

# def main():
#     """Main function with parallel processing and CORRECTED time window calculations"""
#     print("Starting CORRECTED risk metrics calculations for 1Y, 3Y, and 5Y periods...")
#     print("FIXES APPLIED:")
#     print("  ✅ Removed incorrect auto-detection of return format")
#     print("  ✅ Proper handling of percentage to decimal conversion") 
#     print("  ✅ Corrected Sortino ratio for zero downside volatility cases")
#     print("  ✅ Negative returns + zero downside = -999.99 Sortino")
#     print("  ✅ CORRECTED: Fixed time window logic to use preceding months only")
#     print("     • For June 2024 calculation: Uses May 2023 to May 2024 data")
#     print("     • Calculation date uses only historical data available at that point")
def main():
    """Main function with parallel processing and CORRECTED time window calculations"""
    print("Starting CORRECTED risk metrics calculations for 1Y, 3Y, 5Y, 10Y, and 20Y periods...")  # UPDATED
    print("FIXES APPLIED:")
    print("  ✅ Removed incorrect auto-detection of return format")
    print("  ✅ Proper handling of percentage to decimal conversion") 
    print("  ✅ Corrected Sortino ratio for zero downside volatility cases")
    print("  ✅ Negative returns + zero downside = -999.99 Sortino")
    print("  ✅ CORRECTED: Fixed time window logic to use preceding months only")
    print("     • For June 2024 calculation: Uses May 2023 to May 2024 data")
    print("     • Calculation date uses only historical data available at that point")
 
    
    # Load data
    print("\nLoading data...")
    df = pd.read_pickle('monthly_nav_processed_data.pkl')
    df['Date'] = pd.to_datetime(df['Date'])
    
    # Memory optimization - convert to more efficient dtypes
    df['Monthly_return'] = df['Monthly_return'].astype(np.float32)
    df['Scheme Code'] = df['Scheme Code'].astype('category')
    
    print(f"Data loaded. Shape: {df.shape}")
    print(f"Found {df['Scheme Code'].nunique()} unique schemes")
    
    # Show sample returns to verify format
    print(f"\nSample monthly returns (should be in percentage format):")
    sample_returns = df['Monthly_return'].dropna().head(10)
    for i, ret in enumerate(sample_returns):
        print(f"   Sample {i+1}: {ret:.2f}% monthly return")
    
    # # Demonstrate the corrected time window logic
    # print(f"\n🔧 CORRECTED Time Window Logic Example:")
    # print(f"   For calculating metrics on June 1, 2024:")
    # print(f"   • 1Y calculation uses: May 2023 to May 2024 data (12 months)")
    # print(f"   • 3Y calculation uses: June 2021 to May 2024 data (36 months)")
    # print(f"   • 5Y calculation uses: June 2019 to May 2024 data (60 months)")
    # print(f"   • Current month (June 2024) return is NOT used in calculation")
    # Demonstrate the corrected time window logic
    print(f"\n🔧 CORRECTED Time Window Logic Example:")
    print(f"   For calculating metrics on June 1, 2024:")
    print(f"   • 1Y calculation uses: May 2023 to May 2024 data (12 months)")
    print(f"   • 3Y calculation uses: June 2021 to May 2024 data (36 months)")
    print(f"   • 5Y calculation uses: June 2019 to May 2024 data (60 months)")
    print(f"   • 10Y calculation uses: June 2014 to May 2024 data (120 months)")  # ADDED
    print(f"   • 20Y calculation uses: June 2004 to May 2024 data (240 months)")  # ADDED
    print(f"   • Current month (June 2024) return is NOT used in calculation")
      
    # Group by scheme for parallel processing
    grouped_data = list(df.groupby('Scheme Code'))
    print(f"\nGrouped into {len(grouped_data)} scheme groups")
    
    # Process schemes in parallel
    print("Processing schemes in parallel...")
    results = Parallel(n_jobs=-1, verbose=1)(
        delayed(process_scheme_batch)(group) for group in tqdm(grouped_data, desc="Processing schemes")
    )
    
    # Filter out empty results
    valid_results = [result for result in results if not result.empty]
    
    if not valid_results:
        print("No valid results generated. Please check your data.")
        return
    
    print(f"Combining results from {len(valid_results)} schemes...")
    
    # Combine all results
    final_df = pd.concat(valid_results, ignore_index=True)
    
    # # Define expected columns order
    # base_cols = ['Scheme Code', 'Date']
    # metric_cols = []
    # for period in ['1Y', '3Y', '5Y']:
    #     metric_cols.extend([
    #         f'{period}_volatility',
    #         f'{period}_downside_volatility',
    #         f'{period}_sharpe_ratio',
    #         f'{period}_sortino_ratio'
    #     ])
    # Define expected columns order
    base_cols = ['Scheme Code', 'Date']
    metric_cols = []
    for period in ['1Y', '3Y', '5Y', '10Y', '20Y']:  # ADDED 10Y and 20Y
        metric_cols.extend([
            f'{period}_volatility',
            f'{period}_downside_volatility',
            f'{period}_sharpe_ratio',
            f'{period}_sortino_ratio'
        ])
   
    
    # Reorder columns
    available_cols = [col for col in base_cols + metric_cols if col in final_df.columns]
    final_df = final_df[available_cols]
    
    # Sort by scheme code and date
    final_df = final_df.sort_values(['Scheme Code', 'Date'])
    
    # Final memory optimization - convert back to appropriate types
    for col in metric_cols:
        if col in final_df.columns:
            final_df[col] = final_df[col].astype(np.float32)
    
    # # Save output
    # output_filename = 'risk_metrics_1_3_5Y.pkl'
    # print(f"\nSaving results to {output_filename}...")
    # final_df.to_pickle(output_filename)
    
    # Save output
    output_filename = 'risk_metrics_1_3_5Y.pkl'  # UPDATED filename
    print(f"\nSaving results to {output_filename}...")
    final_df.to_pickle(output_filename)
    
    
    print(f"\n✅ CORRECTED calculation completed successfully!")
    print(f"📊 Final statistics:")
    print(f"   • Total records: {len(final_df):,}")
    print(f"   • Unique schemes: {final_df['Scheme Code'].nunique():,}")
    print(f"   • Date range: {final_df['Date'].min().date()} to {final_df['Date'].max().date()}")
    print(f"   • File saved: {output_filename}")
    
    # Show non-null counts
    print(f"\n📈 Non-null data counts by metric:")
    for col in metric_cols:
        if col in final_df.columns:
            count = final_df[col].notna().sum()
            print(f"   • {col}: {count:,}")
    
    # Show sample statistics
    print(f"\n📊 Sample statistics (mean values):")
    for col in metric_cols:
        if col in final_df.columns:
            mean_val = final_df[col].mean()
            if not pd.isna(mean_val):
                print(f"   • {col}: {mean_val:.4f}")
    
    # Volatility distribution check
    print(f"\n🔍 Volatility distribution check:")
    vol_1y = final_df['1Y_volatility'].dropna()
    if len(vol_1y) > 0:
        print(f"   • 1Y Volatility - Min: {vol_1y.min():.4f}, Max: {vol_1y.max():.4f}, Mean: {vol_1y.mean():.4f}")
        high_vol_count = (vol_1y > 1.0).sum()
        print(f"   • Values > 1.0 (should be very few): {high_vol_count} ({high_vol_count/len(vol_1y)*100:.1f}%)")
    
    # Sortino ratio distribution check
    print(f"\n🎯 Sortino ratio distribution check:")
    sortino_1y = final_df['1Y_sortino_ratio'].dropna()
    if len(sortino_1y) > 0:
        extreme_positive = (sortino_1y >= 999).sum()
        extreme_negative = (sortino_1y <= -999).sum()
        null_count = final_df['1Y_sortino_ratio'].isna().sum()
        print(f"   • 1Y Sortino - Total: {len(sortino_1y):,}")
        print(f"   • Extreme positive (>=999): {extreme_positive:,}")
        print(f"   • Extreme negative (<=-999): {extreme_negative:,}")
        print(f"   • Null values: {null_count:,}")
        print(f"   • Regular values: {len(sortino_1y) - extreme_positive - extreme_negative:,}")
    
    # Show time window validation for a sample scheme
    print(f"\n🔍 Time Window Validation Example:")
    if len(final_df) > 0:
        sample_scheme = final_df['Scheme Code'].iloc[0]
        sample_data = final_df[final_df['Scheme Code'] == sample_scheme].head(3)
        print(f"   Sample Scheme: {sample_scheme}")
        for _, row in sample_data.iterrows():
            calc_date = row['Date'].strftime('%Y-%m-%d')
            print(f"   • Calculation Date: {calc_date}")
            print(f"     → 1Y data used: {pd.to_datetime(calc_date) - pd.DateOffset(months=12)} to {pd.to_datetime(calc_date) - pd.DateOffset(months=1)}")

if __name__ == "__main__":
    main()