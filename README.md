# Advanced Stock Market Scanner - Top Gainers Tracker

A professional PyQt6-based desktop application for tracking real-time stock market top gainers with comprehensive market data visualization.

## Features

### Core Functionality
- ✅ **Real-time Top Gainers Tracking** - Automatically fetches and displays stocks with the highest percentage gains
- ✅ **Multiple Data Sources** - Yahoo Finance API with fallback to yfinance library
- ✅ **Auto-Refresh** - Configurable automatic data refresh (10-600 seconds)
- ✅ **News Indicators** - Shows fire emoji (🔥) for stocks with recent news
- ✅ **Volume Analysis** - Displays volume, average volume, and volume-to-float ratios
- ✅ **Float Data** - Calculates and highlights low-float stocks
- ✅ **Market Cap** - Shows company market capitalization
- ✅ **Price Range** - Displays daily high/low ranges

### User Interface
- 🎨 **Professional Dark Theme** - Easy on the eyes for extended use
- 📊 **Sortable Columns** - Click any header to sort by that metric
- 🎨 **Color-Coded Data** - Visual indicators for gains, volume, and float
- 📈 **Progress Indicator** - Real-time feedback during data fetching
- 🖱️ **Context Menu** - Right-click for quick actions (chart, news, info)
- ⚡ **Double-Click** - Double-click any row to view chart

### Advanced Features
- 🔍 **Minimum Gain Filter** - Filter stocks by minimum percentage gain
- 📁 **CSV Export** - Export data with timestamp for record keeping
- 🔗 **Quick Links** - Open Yahoo Finance charts and news directly
- 📋 **Copy Symbol** - Quick clipboard copy for symbols
- ℹ️ **Stock Details** - Popup with comprehensive stock information
- 🌐 **Online Status** - Shows connection status in real-time

## Screenshots

The application replicates the interface shown in your screenshot with:
- Change percentage with color gradient (green for gains)
- Symbol column with news indicators
- Current price
- Trading volume (formatted as K/M/B)
- Float shares with highlighting for low-float stocks
- Volume-to-float ratio with warning colors for high ratios

## Installation

### Prerequisites
- Python 3.8 or higher
- Internet connection for real-time data

### Setup

1. **Clone or download the files:**
   ```bash
   # Download the files to your project directory
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

   Or install manually:
   ```bash
   pip install PyQt6 requests yfinance pandas
   ```

## Usage

### Running the Application

**Basic Version:**
```bash
python stock_scanner.py
```

**Advanced Version (Recommended):**
```bash
python advanced_stock_scanner.py
```

### Controls

**Header Controls:**
- **Period Selector** - Choose time period (Intraday, 1 Day, 1 Week, 1 Month)
- **Show** - Number of stocks to display (10-200)
- **Min Gain** - Filter stocks by minimum percentage gain (0-1000%)
- **Auto-refresh** - Toggle automatic data refresh
- **Interval** - Set refresh interval in seconds (10-600)
- **Refresh Now** - Manual refresh button
- **Export CSV** - Export current data to CSV file
- **Settings** - Configuration options (planned feature)

**Table Interactions:**
- **Click Header** - Sort by that column
- **Double-Click Row** - View stock chart in browser
- **Right-Click Row** - Context menu with options:
  - View Chart
  - View News
  - Stock Info
  - Copy Symbol

### Color Coding

**Change Percentage Column:**
- Bright green = High percentage gains (>100%)
- Green gradient = Positive gains based on percentage

**Float Column:**
- Light blue = Very low float (<10M shares)
- Light green = Low float (10M-50M shares)
- No color = Normal float (>50M)

**Volume Columns:**
- Yellow/amber = Unusual volume (>2x average)

**Vol/Float Ratio:**
- Red = Extremely high ratio (>100%)
- Yellow/orange = High ratio (50-100%)

## Data Sources

### Primary Source: Yahoo Finance API
- Real-time market data
- Top gainers screener
- Volume and price data
- Market cap and float information
- Recent news indicators

### Backup Source: yfinance Library
- Used when Yahoo Finance API is unavailable
- Provides similar data with slightly different formatting
- May have rate limiting for high-frequency requests

### News Detection
- Checks for news published within the last 24 hours
- Displays fire emoji (🔥) indicator for stocks with recent news
- Can be clicked to view news articles

## API Configuration

### Free Access (Default)
The application works out-of-the-box with:
- Yahoo Finance public API (no key required)
- yfinance library (no key required)

### Optional: Enhanced Data Sources

For more comprehensive data, you can add API keys:

**Finnhub (Optional):**
1. Sign up at https://finnhub.io
2. Get your free API key
3. Edit the `fetch_from_finnhub()` method
4. Replace `"demo"` with your API key

**Alpha Vantage (Optional):**
1. Sign up at https://www.alphavantage.co
2. Get your free API key
3. Add Alpha Vantage integration (code template can be provided)

## Export Format

CSV exports include:
- Symbol
- Current Price
- Change % and Change $
- Volume and Average Volume
- Float Shares
- Volume/Float Ratio
- Market Cap
- News Indicator

Files are named: `stock_gainers_YYYYMMDD_HHMMSS.csv`

## Performance Notes

- **Initial Load:** 5-15 seconds depending on number of stocks
- **Refresh Time:** 5-15 seconds for 50 stocks
- **Memory Usage:** ~100-200MB
- **Network:** Requires stable internet connection

### Optimization Tips
1. Reduce number of stocks displayed for faster refresh
2. Increase refresh interval to reduce API calls
3. Use the basic version for lower-end systems
4. Disable news checking for faster loads (edit code)

## Troubleshooting

### "No data available" Error
- Check internet connection
- Yahoo Finance may be temporarily unavailable
- Try increasing the timeout in the code (line ~85: `timeout=15`)
- Use a VPN if Yahoo Finance is blocked in your region

### Slow Performance
- Reduce the number of stocks shown (default 50)
- Increase refresh interval
- Close other applications
- Check CPU/memory usage

### Missing Data
- Float data is estimated if not directly available
- Some stocks may not have all data fields
- News indicators require additional API call

### Import Errors
```bash
# If you get PyQt6 errors:
pip uninstall PyQt6
pip install PyQt6

# If you get yfinance errors:
pip install --upgrade yfinance

# If you get requests errors:
pip install --upgrade requests
```

## Customization

### Changing the Theme
Edit the `apply_professional_theme()` method to customize colors:
```python
background-color: #1a1a2e  # Main background
color: #eaeaea  # Text color
```

### Adding Custom Columns
1. Update `setup_advanced_table()` to add header
2. Add data extraction in `populate_advanced_table()`
3. Adjust column count

### Changing Data Source Priority
Edit the `fetch_top_gainers_enhanced()` method to prioritize different sources.

## Known Limitations

1. **Float Data Accuracy:** Float shares are estimated if not directly available
2. **Rate Limiting:** Yahoo Finance may rate-limit excessive requests
3. **News Detection:** Only checks for articles in last 24 hours
4. **Extended Hours:** Does not show pre-market or after-hours data
5. **Historical Data:** Only shows current day's information

## Future Enhancements

Planned features:
- [ ] Watchlist functionality
- [ ] Alert system for price/volume thresholds
- [ ] Historical data charts
- [ ] Options flow data
- [ ] Dark pool activity
- [ ] Sector filtering
- [ ] Advanced technical indicators
- [ ] Trade log integration
- [ ] Multi-monitor support
- [ ] Custom API key management UI

## Technical Details

### Architecture
- **Main Thread:** UI rendering and user interactions
- **Background Thread:** Data fetching (prevents UI freezing)
- **QTimer:** Auto-refresh mechanism

### Dependencies
- **PyQt6:** GUI framework
- **requests:** HTTP library for API calls
- **yfinance:** Yahoo Finance data wrapper
- **pandas:** Data manipulation (optional, for future features)

### File Structure
```
stock_scanner.py           # Basic version
advanced_stock_scanner.py  # Enhanced version with more features
requirements.txt           # Python dependencies
README.md                  # This file
```

## Support & Contribution

### Getting Help
- Check the troubleshooting section
- Review Yahoo Finance API documentation
- Check PyQt6 documentation for UI issues

### Contributing
Feel free to enhance the application:
1. Add new data sources
2. Improve UI/UX
3. Add technical indicators
4. Optimize performance
5. Fix bugs

## License

This project is provided as-is for educational and personal use.

## Disclaimer

**IMPORTANT:** This software is for informational purposes only. It is not financial advice. Always do your own research and consult with a qualified financial advisor before making investment decisions.

- Stock data may be delayed or inaccurate
- Past performance does not guarantee future results
- Trading stocks involves risk of loss
- The developer is not responsible for trading decisions made using this software

## Version History

### v2.0 (Advanced)
- Enhanced UI with progress bar
- Multiple data source support
- Improved error handling
- News indicators
- Context menu actions
- Professional dark theme

### v1.0 (Basic)
- Initial release
- Basic top gainers tracking
- Simple table display
- Auto-refresh functionality

---

**Enjoy trading responsibly! 📈**
