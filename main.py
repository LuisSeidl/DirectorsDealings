import os
import pandas as pd
import yfinance as yf

def getCorrectedBaFin(path = "Data\\yFinance") -> pd.DataFrame:
    """Returns a DataFrame containing all BaFin entries for which we have the full DataRange available"""
    bafin = pd.read_csv('Data/BaFin.csv', delimiter=';')
    tickers = []
    max_tickers = 506

    for file in os.listdir(path):
        data = pd.read_csv(os.path.join(path,file))
        datapoints = len(data)
        if datapoints >= max_tickers:
            filename = file[:-4]
            tickers.append(filename)

    return bafin[bafin["ISIN"].isin(tickers)]


def get_underlying(ticker: str, path = "Data\\yFinance"):
    file = f"{ticker}.csv"
    return pd.read_csv(os.path.join(path, file))


def get_insider_returns(bafin_df=None, path="Data\\yFinance"):
    """
    Calculates returns for insider transactions over specified periods.
    
    Returns a DataFrame with columns: ISIN, Transaction_Date, Transaction_Type, 
    Start_Date, Start_Price, Return_30d, Return_60d, Return_90d, Return_365d
    """
    if bafin_df is None:
        bafin_df = getCorrectedBaFin(path)
    
    results = []
    periods = [30, 60, 90, 365]
    
    for idx, row in bafin_df.iterrows():
        isin = row['ISIN']
        if pd.isna(isin) or isin == '':
            continue
        
        try:
            trans_date_str = row['Datum des Geschäfts']
            trans_date = pd.to_datetime(trans_date_str, format='%d.%m.%Y')
            trans_type = row['Art des Geschäfts']
            
            # Get stock data
            stock_df = get_underlying(isin, path)
            stock_df['Date'] = pd.to_datetime(stock_df['Date'], utc=True).dt.tz_localize(None)
            
            # Find start date: first trading date >= transaction date
            future_dates = stock_df[stock_df['Date'] >= trans_date]
            if future_dates.empty:
                continue
            
            start_row = future_dates.iloc[0]
            start_price = start_row['Close']
            start_date = start_row['Date']
            
            # Calculate returns for each period
            returns = {}
            for days in periods:
                end_date = start_date + pd.Timedelta(days=days)
                past_dates = stock_df[stock_df['Date'] <= end_date]
                if past_dates.empty:
                    returns[f'Return_{days}d'] = None
                else:
                    end_price = past_dates['Close'].iloc[-1]
                    ret = (end_price - start_price) / start_price if start_price != 0 else None
                    returns[f'Return_{days}d'] = ret
            
            # Collect result
            result = {
                'ISIN': isin,
                'Transaction_Date': trans_date,
                'Transaction_Type': trans_type,
                'Start_Date': start_date,
                'Start_Price': start_price,
                **returns
            }
            results.append(result)
            
        except Exception as e:
            print(f"Error processing ISIN {isin}: {e}")
            continue
    
    return pd.DataFrame(results)


def get_index_returns(returns_df, index_ticker='^GSPC'):
    """
    Adds index returns to the insider returns dataframe.
    
    Fetches data for the index and calculates returns over the same periods.
    """
    if returns_df.empty:
        return returns_df
    
    # Get the date range
    min_start = returns_df['Start_Date'].min()
    max_end = returns_df['Start_Date'].max() + pd.Timedelta(days=365)
    
    # Fetch index data
    index_data = yf.download(index_ticker, start=min_start, end=max_end)
    index_data = index_data[[('Close', index_ticker)]].reset_index()
    index_data.columns = ['Date', 'Close']
    index_data['Date'] = pd.to_datetime(index_data['Date']).dt.tz_localize(None)
    
    periods = [30, 60, 90, 365]
    index_returns = []
    
    for idx, row in returns_df.iterrows():
        start_date = row['Start_Date']
        
        # Find the closest previous trading day for start
        start_prices = index_data[index_data['Date'] <= start_date]
        if start_prices.empty:
            index_ret = {f'Index_Return_{days}d': None for days in periods}
        else:
            start_price = start_prices['Close'].iloc[-1]
            index_ret = {}
            for days in periods:
                end_date = start_date + pd.Timedelta(days=days)
                end_prices = index_data[index_data['Date'] <= end_date]
                if end_prices.empty:
                    index_ret[f'Index_Return_{days}d'] = None
                else:
                    end_price = end_prices['Close'].iloc[-1]
                    ret = (end_price - start_price) / start_price if start_price != 0 else None
                    index_ret[f'Index_Return_{days}d'] = ret
        
        index_returns.append(index_ret)
    
    index_df = pd.DataFrame(index_returns)
    return pd.concat([returns_df.reset_index(drop=True), index_df], axis=1)


data = getCorrectedBaFin()

returns_df = get_insider_returns(data)

combined_df = get_index_returns(returns_df)

# Now combined_df contains stock returns and S&P500 returns for comparison
# You can analyze it, e.g., combined_df['Outperformed_30d'] = combined_df['Return_30d'] > combined_df['Index_Return_30d']