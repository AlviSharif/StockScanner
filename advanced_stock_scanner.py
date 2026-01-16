"""
Advanced Stock Market Scanner - Top Gainers Tracker
Enhanced version with yfinance for more reliable data
"""

import sys
import requests
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import yfinance as yf
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QTableWidget, QTableWidgetItem,
    QVBoxLayout, QHBoxLayout, QWidget, QPushButton, QLabel,
    QHeaderView, QComboBox, QSpinBox, QCheckBox, QMessageBox,
    QMenu, QProgressBar
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QThread, QUrl
from PyQt6.QtGui import QColor, QFont, QAction, QDesktopServices, QScreen


class AdvancedStockDataFetcher(QThread):
    """Enhanced background thread for fetching stock data"""
    data_ready = pyqtSignal(list)
    error_occurred = pyqtSignal(str)
    progress_update = pyqtSignal(int, str)
    
    def __init__(self, time_period: str = "1d", limit: int = 50):
        super().__init__()
        self.time_period = time_period
        self.limit = limit
        self.running = True
        
    def run(self):
        """Fetch stock data from multiple sources"""
        try:
            self.progress_update.emit(10, "Fetching top gainers list...")
            stocks = self.fetch_top_gainers_enhanced()
            
            if stocks:
                self.progress_update.emit(100, "Complete")
                self.data_ready.emit(stocks)
            else:
                self.error_occurred.emit("No data available. Check your internet connection.")
        except Exception as e:
            self.error_occurred.emit(f"Error: {str(e)}")
    
    def fetch_top_gainers_enhanced(self) -> List[Dict]:
        """
        Fetch top gainers using multiple methods for reliability
        """
        stocks = []
        
        # Try Yahoo Finance screener first
        try:
            self.progress_update.emit(20, "Connecting to Yahoo Finance...")
            
            url = "https://query1.finance.yahoo.com/v1/finance/screener/predefined/saved"
            params = {
                "formatted": "false",
                "scrIds": "day_gainers",
                "count": self.limit
            }
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, params=params, headers=headers, timeout=15)
            
            if response.status_code == 200:
                self.progress_update.emit(40, "Processing stock data...")
                data = response.json()
                quotes = data.get('finance', {}).get('result', [{}])[0].get('quotes', [])
                
                total = len(quotes[:self.limit])
                for idx, quote in enumerate(quotes[:self.limit]):
                    if not self.running:
                        break
                    
                    progress = 40 + int((idx / total) * 50)
                    symbol = quote.get('symbol', 'N/A')
                    self.progress_update.emit(progress, f"Loading {symbol}...")
                    
                    # Extract data with fallbacks
                    stock_info = {
                        'symbol': symbol,
                        'price': self.safe_get(quote, 'regularMarketPrice'),
                        'change_percent': self.safe_get(quote, 'regularMarketChangePercent'),
                        'change': self.safe_get(quote, 'regularMarketChange'),
                        'volume': self.safe_get(quote, 'regularMarketVolume'),
                        'avg_volume': self.safe_get(quote, 'averageDailyVolume3Month'),
                        'market_cap': self.safe_get(quote, 'marketCap'),
                        'shares_outstanding': self.safe_get(quote, 'sharesOutstanding'),
                        'float': self.calculate_float(quote),
                        'has_news': '',  # Will check separately (emoji string)
                        'prev_close': self.safe_get(quote, 'regularMarketPreviousClose'),
                        'open': self.safe_get(quote, 'regularMarketOpen'),
                        'day_high': self.safe_get(quote, 'regularMarketDayHigh'),
                        'day_low': self.safe_get(quote, 'regularMarketDayLow'),
                        # After-hours data
                        'postmarket_price': self.safe_get(quote, 'postMarketPrice'),
                        'postmarket_change': self.safe_get(quote, 'postMarketChange'),
                        'postmarket_change_percent': self.safe_get(quote, 'postMarketChangePercent'),
                    }
                    
                    stocks.append(stock_info)
                
                # Check for news on top stocks
                self.progress_update.emit(90, "Checking for news...")
                self.check_news_batch(stocks[:20])  # Only check top 20 for performance
        
        except Exception as e:
            print(f"Yahoo Finance error: {e}")
            # Fallback to alternative method
            stocks = self.fetch_with_yfinance()
        
        return stocks
    
    def safe_get(self, data: dict, key: str, default=0):
        """Safely extract value from nested dict"""
        try:
            value = data.get(key, {})
            if isinstance(value, dict):
                return value.get('raw', default)
            return value if value is not None else default
        except:
            return default
    
    def calculate_float(self, quote: Dict) -> float:
        """
        Calculate or estimate float shares
        """
        shares_outstanding = self.safe_get(quote, 'sharesOutstanding')
        
        # Try to get float from quote
        float_shares = self.safe_get(quote, 'floatShares')
        
        if float_shares > 0:
            return float_shares
        elif shares_outstanding > 0:
            # Estimate: typically 60-90% of outstanding shares are float
            # Use 75% as a conservative estimate
            return shares_outstanding * 0.75
        
        return 0
    
    def fetch_with_yfinance(self) -> List[Dict]:
        """
        Backup method using yfinance library
        """
        stocks = []
        
        try:
            # Get a list of popular tickers to screen
            # In production, you'd want a more comprehensive list
            tickers = [
                'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 'TSLA', 'NVDA', 'AMD',
                'NFLX', 'DIS', 'PYPL', 'INTC', 'CSCO', 'CMCSA', 'PEP', 'ADBE',
                'AVGO', 'TXN', 'QCOM', 'COST', 'TMUS', 'AMGN', 'INTU', 'SBUX'
            ]
            
            for symbol in tickers:
                if not self.running:
                    break
                
                try:
                    ticker = yf.Ticker(symbol)
                    info = ticker.info
                    hist = ticker.history(period='1d')
                    
                    if len(hist) > 0:
                        current_price = hist['Close'].iloc[-1]
                        open_price = hist['Open'].iloc[-1]
                        change_percent = ((current_price - open_price) / open_price) * 100
                        
                        if change_percent > 0:  # Only gainers
                            stock_info = {
                                'symbol': symbol,
                                'price': current_price,
                                'change_percent': change_percent,
                                'change': current_price - open_price,
                                'volume': hist['Volume'].iloc[-1],
                                'avg_volume': info.get('averageVolume', 0),
                                'market_cap': info.get('marketCap', 0),
                                'shares_outstanding': info.get('sharesOutstanding', 0),
                                'float': info.get('floatShares', info.get('sharesOutstanding', 0) * 0.75),
                                'has_news': '',
                                'prev_close': info.get('previousClose', 0),
                                'open': open_price,
                                'day_high': hist['High'].iloc[-1],
                                'day_low': hist['Low'].iloc[-1],
                                # After-hours data (not available in yfinance historical)
                                'postmarket_price': 0,
                                'postmarket_change': 0,
                                'postmarket_change_percent': 0,
                            }
                            stocks.append(stock_info)
                
                except Exception as e:
                    print(f"Error fetching {symbol}: {e}")
                    continue
            
            # Sort by change percent
            stocks.sort(key=lambda x: x.get('change_percent', 0), reverse=True)
            stocks = stocks[:self.limit]
        
        except Exception as e:
            print(f"yfinance error: {e}")
        
        return stocks
    
    def check_news_batch(self, stocks: List[Dict]):
        """
        Check for recent news on a batch of stocks
        """
        for stock in stocks:
            if not self.running:
                break
            
            symbol = stock.get('symbol', '')
            stock['has_news'] = self.check_for_news(symbol)
    
    def check_for_news(self, symbol: str) -> str:
        """
        Check if stock has recent news and return news indicator
        Returns: '🔥' for <24hrs, '📰' for 24-72hrs, '' for none
        """
        try:
            url = f"https://query1.finance.yahoo.com/v1/finance/search"
            params = {
                "q": symbol,
                "quotesCount": 1,
                "newsCount": 10
            }
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }

            response = requests.get(url, params=params, headers=headers, timeout=5)

            if response.status_code == 200:
                data = response.json()
                news = data.get('news', [])

                if news:
                    # Check news age
                    latest_time = news[0].get('providerPublishTime', 0)
                    current_time = datetime.now().timestamp()
                    time_diff = current_time - latest_time

                    if time_diff < 86400:  # Less than 24 hours
                        return '🔥'
                    elif time_diff < 259200:  # Less than 72 hours (3 days)
                        return '📰'
        except:
            pass

        return ''
    
    def stop(self):
        """Stop the fetcher"""
        self.running = False


class AdvancedStockScannerWindow(QMainWindow):
    """Advanced main window with enhanced features"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Advanced Stock Scanner - Top Gainers")

        # Get screen size and set window to 85% of screen dimensions
        screen = QApplication.primaryScreen().geometry()
        width = int(screen.width() * 0.85)
        height = int(screen.height() * 0.85)

        # Center the window on screen
        x = (screen.width() - width) // 2
        y = (screen.height() - height) // 2

        self.setGeometry(x, y, width, height)
        self.setMinimumSize(1000, 600)  # Set minimum size for usability
        
        # Data
        self.stocks_data: List[Dict] = []
        self.fetcher_thread: Optional[AdvancedStockDataFetcher] = None
        self.auto_refresh = True
        self.refresh_interval = 60
        
        # UI Setup
        self.setup_ui()
        self.apply_professional_theme()
        
        # Timer
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self.refresh_data)

        # Status message timer
        self.status_timer = QTimer()
        self.status_timer.timeout.connect(self.clear_status)

        # Current time update timer (every second)
        self.time_update_timer = QTimer()
        self.time_update_timer.timeout.connect(self.update_current_time)
        self.time_update_timer.start(1000)

        # Initial load
        QTimer.singleShot(500, self.refresh_data)
    
    def setup_ui(self):
        """Setup user interface"""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)
        
        # Header
        header_layout = self.create_advanced_header()
        layout.addLayout(header_layout)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setTextVisible(True)
        layout.addWidget(self.progress_bar)
        
        # Main table
        self.table = QTableWidget()
        self.setup_advanced_table()
        layout.addWidget(self.table)
        
        # Status bar
        self.status_label = QLabel("Ready to scan markets")
        self.statusBar().addWidget(self.status_label, 1)
        
        self.time_label = QLabel("")
        self.statusBar().addPermanentWidget(self.time_label)
        
        self.online_indicator = QLabel("● Online")
        self.online_indicator.setStyleSheet("color: #00ff00;")
        self.statusBar().addPermanentWidget(self.online_indicator)
    
    def create_advanced_header(self) -> QVBoxLayout:
        """Create advanced header with controls in two rows"""
        header_container = QVBoxLayout()

        # First row - Title, time, and main controls
        first_row = QHBoxLayout()

        # Title with current time
        title = QLabel("Top Gainers:")
        title_font = QFont("Arial", 14, QFont.Weight.Bold)
        title.setFont(title_font)
        title.setStyleSheet("color: #4da6ff;")
        first_row.addWidget(title)

        # Current time label
        self.current_time_label = QLabel()
        self.current_time_label.setFont(QFont("Arial", 12))
        self.current_time_label.setStyleSheet("color: #aaaaaa;")
        self.update_current_time()
        first_row.addWidget(self.current_time_label)

        first_row.addStretch()

        # After-hours toggle
        self.show_afterhours_check = QCheckBox("Show After-Hours")
        self.show_afterhours_check.setChecked(False)
        self.show_afterhours_check.toggled.connect(self.on_afterhours_toggled)
        first_row.addWidget(self.show_afterhours_check)

        # Auto-refresh
        self.auto_refresh_check = QCheckBox("Auto-refresh")
        self.auto_refresh_check.setChecked(True)
        self.auto_refresh_check.toggled.connect(self.on_auto_refresh_toggled)
        first_row.addWidget(self.auto_refresh_check)

        first_row.addWidget(QLabel("Every:"))
        self.interval_spin = QSpinBox()
        self.interval_spin.setRange(10, 600)
        self.interval_spin.setValue(60)
        self.interval_spin.setSuffix("s")
        self.interval_spin.valueChanged.connect(self.on_interval_changed)
        first_row.addWidget(self.interval_spin)

        # Buttons
        self.refresh_btn = QPushButton("🔄 Refresh Now")
        self.refresh_btn.clicked.connect(self.refresh_data)
        self.refresh_btn.setMinimumWidth(120)
        first_row.addWidget(self.refresh_btn)

        self.export_btn = QPushButton("💾 Export CSV")
        self.export_btn.clicked.connect(self.export_data)
        first_row.addWidget(self.export_btn)

        self.settings_btn = QPushButton("⚙️")
        self.settings_btn.setMaximumWidth(40)
        self.settings_btn.clicked.connect(self.show_settings)
        first_row.addWidget(self.settings_btn)

        # Second row - Filter controls
        second_row = QHBoxLayout()

        second_row.addWidget(QLabel("Period:"))
        self.time_combo = QComboBox()
        self.time_combo.addItems(["Intraday", "1 Day", "1 Week", "1 Month"])
        self.time_combo.setCurrentText("1 Day")
        second_row.addWidget(self.time_combo)

        second_row.addWidget(QLabel("Show:"))
        self.limit_spin = QSpinBox()
        self.limit_spin.setRange(10, 200)
        self.limit_spin.setValue(50)
        self.limit_spin.setSuffix(" stocks")
        second_row.addWidget(self.limit_spin)

        # Gain % range filter
        second_row.addWidget(QLabel("Gain %:"))
        self.min_gain_spin = QSpinBox()
        self.min_gain_spin.setRange(0, 1000)
        self.min_gain_spin.setValue(0)
        self.min_gain_spin.setSuffix("% min")
        second_row.addWidget(self.min_gain_spin)

        self.max_gain_spin = QSpinBox()
        self.max_gain_spin.setRange(0, 10000)
        self.max_gain_spin.setValue(10000)
        self.max_gain_spin.setSuffix("% max")
        second_row.addWidget(self.max_gain_spin)

        # Price range filter
        second_row.addWidget(QLabel("Price $:"))
        self.min_price_spin = QSpinBox()
        self.min_price_spin.setRange(0, 10000)
        self.min_price_spin.setValue(0)
        self.min_price_spin.setPrefix("$")
        self.min_price_spin.setSuffix(" min")
        second_row.addWidget(self.min_price_spin)

        self.max_price_spin = QSpinBox()
        self.max_price_spin.setRange(0, 100000)
        self.max_price_spin.setValue(100000)
        self.max_price_spin.setPrefix("$")
        self.max_price_spin.setSuffix(" max")
        second_row.addWidget(self.max_price_spin)

        # Volume range filter (in millions)
        second_row.addWidget(QLabel("Volume (M):"))
        self.min_volume_spin = QSpinBox()
        self.min_volume_spin.setRange(0, 10000)
        self.min_volume_spin.setValue(0)
        self.min_volume_spin.setSuffix("M min")
        second_row.addWidget(self.min_volume_spin)

        self.max_volume_spin = QSpinBox()
        self.max_volume_spin.setRange(0, 100000)
        self.max_volume_spin.setValue(100000)
        self.max_volume_spin.setSuffix("M max")
        second_row.addWidget(self.max_volume_spin)

        # Market Cap filter
        second_row.addWidget(QLabel("Market Cap:"))
        self.market_cap_combo = QComboBox()
        self.market_cap_combo.addItems([
            "All",
            "Micro (<$300M)",
            "Small ($300M-$2B)",
            "Mid ($2B-$10B)",
            "Large (>$10B)"
        ])
        second_row.addWidget(self.market_cap_combo)

        # After-hours gain filter
        second_row.addWidget(QLabel("AH Gain %:"))
        self.min_ah_gain_spin = QSpinBox()
        self.min_ah_gain_spin.setRange(-1000, 1000)
        self.min_ah_gain_spin.setValue(-1000)
        self.min_ah_gain_spin.setSuffix("% min")
        second_row.addWidget(self.min_ah_gain_spin)

        self.max_ah_gain_spin = QSpinBox()
        self.max_ah_gain_spin.setRange(-1000, 1000)
        self.max_ah_gain_spin.setValue(1000)
        self.max_ah_gain_spin.setSuffix("% max")
        second_row.addWidget(self.max_ah_gain_spin)

        second_row.addStretch()

        # Add both rows to container
        header_container.addLayout(first_row)
        header_container.addLayout(second_row)

        return header_container
    
    def setup_advanced_table(self):
        """Setup enhanced table"""
        self.show_afterhours = False

        headers = [
            "Day % Change\n(AH % Change)",
            "Symbol /\nNews",
            "Price",
            "Change ($)",
            "Volume",
            "Avg Volume",
            "Float",
            "Vol/Float",
            "Market Cap",
            "Day Range"
        ]

        self.table.setColumnCount(len(headers))
        self.table.setHorizontalHeaderLabels(headers)
        
        # Appearance
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.ExtendedSelection)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        
        # Header
        header = self.table.horizontalHeader()
        header.setStretchLastSection(True)
        header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Enable sorting
        self.table.setSortingEnabled(True)
        
        # Context menu
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.show_context_menu)

        # Single click to handle symbol column clicks
        self.table.cellClicked.connect(self.on_table_cell_clicked)

        # Double-click to view chart
        self.table.doubleClicked.connect(self.on_table_double_click)
    
    def refresh_data(self):
        """Refresh stock data"""
        if self.fetcher_thread and self.fetcher_thread.isRunning():
            return
        
        self.refresh_btn.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.status_label.setText("Fetching market data...")
        
        time_period = self.time_combo.currentText()
        limit = self.limit_spin.value()
        
        self.fetcher_thread = AdvancedStockDataFetcher(time_period, limit)
        self.fetcher_thread.data_ready.connect(self.on_data_ready)
        self.fetcher_thread.error_occurred.connect(self.on_error)
        self.fetcher_thread.progress_update.connect(self.on_progress_update)
        self.fetcher_thread.start()
    
    def on_progress_update(self, value: int, message: str):
        """Update progress bar"""
        self.progress_bar.setValue(value)
        self.progress_bar.setFormat(f"{value}% - {message}")

    def apply_filters(self, stocks: List[Dict]) -> List[Dict]:
        """Apply all user-defined filters to stock data"""
        filtered_stocks = []

        # Get filter values
        min_gain = self.min_gain_spin.value()
        max_gain = self.max_gain_spin.value()
        min_price = self.min_price_spin.value()
        max_price = self.max_price_spin.value()
        min_volume = self.min_volume_spin.value() * 1_000_000
        max_volume = self.max_volume_spin.value() * 1_000_000
        market_cap_filter = self.market_cap_combo.currentText()
        min_ah_gain = self.min_ah_gain_spin.value()
        max_ah_gain = self.max_ah_gain_spin.value()

        for stock in stocks:
            # Gain % filter
            change_pct = stock.get('change_percent', 0)
            if change_pct < min_gain or change_pct > max_gain:
                continue

            # Price filter
            price = stock.get('price', 0)
            if price < min_price or price > max_price:
                continue

            # Volume filter
            volume = stock.get('volume', 0)
            if volume < min_volume or volume > max_volume:
                continue

            # After-hours gain filter (only apply if after-hours data exists)
            postmarket_change_pct = stock.get('postmarket_change_percent', 0)
            # Only filter if there's actual after-hours data OR if user set non-default ranges
            if postmarket_change_pct != 0 or (min_ah_gain != -1000 or max_ah_gain != 1000):
                if postmarket_change_pct < min_ah_gain or postmarket_change_pct > max_ah_gain:
                    continue

            # Market cap filter
            market_cap = stock.get('market_cap', 0)
            if market_cap_filter == "Micro (<$300M)":
                if market_cap >= 300_000_000:
                    continue
            elif market_cap_filter == "Small ($300M-$2B)":
                if market_cap < 300_000_000 or market_cap >= 2_000_000_000:
                    continue
            elif market_cap_filter == "Mid ($2B-$10B)":
                if market_cap < 2_000_000_000 or market_cap >= 10_000_000_000:
                    continue
            elif market_cap_filter == "Large (>$10B)":
                if market_cap < 10_000_000_000:
                    continue
            # "All" - no filter

            filtered_stocks.append(stock)

        return filtered_stocks

    def update_current_time(self):
        """Update the current time display"""
        current_time = datetime.now().strftime("%I:%M:%S %p")
        self.current_time_label.setText(current_time)

    def on_data_ready(self, stocks: List[Dict]):
        """Handle received data"""
        # Apply all filters
        self.stocks_data = self.apply_filters(stocks)

        self.populate_advanced_table()
        
        # Update UI
        current_time = datetime.now().strftime("%H:%M:%S")
        self.status_label.setText(f"✓ Loaded {len(self.stocks_data)} stocks")
        self.time_label.setText(f"Last update: {current_time}")
        
        self.refresh_btn.setEnabled(True)
        self.progress_bar.setVisible(False)
        
        # Auto-clear status
        self.status_timer.start(5000)
        
        # Restart timer
        if self.auto_refresh:
            self.refresh_timer.start(self.refresh_interval * 1000)
    
    def on_error(self, error_msg: str):
        """Handle errors"""
        self.status_label.setText(f"❌ {error_msg}")
        self.refresh_btn.setEnabled(True)
        self.progress_bar.setVisible(False)
        
        QMessageBox.warning(self, "Data Fetch Error", error_msg)
    
    def populate_advanced_table(self):
        """Populate table with enhanced data"""
        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(self.stocks_data))
        
        for row, stock in enumerate(self.stocks_data):
            # Change percentage with color gradient
            change_pct = stock.get('change_percent', 0)
            postmarket_change_pct = stock.get('postmarket_change_percent', 0)

            # If after-hours is enabled and data exists, show both
            if self.show_afterhours and postmarket_change_pct != 0:
                change_text = f"{change_pct:.2f}% | AH: {postmarket_change_pct:+.2f}%"
                # Use the after-hours change for coloring if available
                display_value = postmarket_change_pct
            else:
                change_text = f"{change_pct:.2f}"
                display_value = change_pct

            change_item = self.create_colored_item(change_text, display_value)
            change_item.setData(Qt.ItemDataRole.UserRole, change_pct)
            change_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 0, change_item)
            
            # Symbol with news indicator
            symbol = stock.get('symbol', 'N/A')
            news_emoji = stock.get('has_news', '')
            symbol_text = f"{symbol} {news_emoji}" if news_emoji else symbol

            symbol_item = QTableWidgetItem(symbol_text)
            symbol_item.setData(Qt.ItemDataRole.UserRole, symbol)
            symbol_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            symbol_item.setFont(QFont("Arial", 10, QFont.Weight.Bold))
            # Make it look clickable
            symbol_item.setForeground(QColor(100, 180, 255))  # Light blue color
            symbol_item.setToolTip(f"Click to view {symbol} news")
            self.table.setItem(row, 1, symbol_item)
            
            # Price
            price = stock.get('price', 0)
            postmarket_price = stock.get('postmarket_price', 0)

            # If after-hours is enabled and data exists, show both
            if self.show_afterhours and postmarket_price > 0:
                price_text = f"${price:.2f} | ${postmarket_price:.2f}"
            else:
                price_text = f"${price:.2f}"

            price_item = QTableWidgetItem(price_text)
            price_item.setData(Qt.ItemDataRole.UserRole, price)
            price_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table.setItem(row, 2, price_item)

            # Change amount
            change_amt = stock.get('change', 0)
            postmarket_change = stock.get('postmarket_change', 0)

            # If after-hours is enabled and data exists, show both
            if self.show_afterhours and postmarket_change != 0:
                change_text = f"${change_amt:.2f} | ${postmarket_change:+.2f}"
                display_change = postmarket_change
            else:
                change_text = f"${change_amt:.2f}"
                display_change = change_amt

            change_amt_item = QTableWidgetItem(change_text)
            change_amt_item.setData(Qt.ItemDataRole.UserRole, change_amt)
            change_amt_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            if display_change > 0:
                change_amt_item.setForeground(QColor(0, 255, 0))
            elif display_change < 0:
                change_amt_item.setForeground(QColor(255, 100, 100))
            self.table.setItem(row, 3, change_amt_item)
            
            # Volume
            volume = stock.get('volume', 0)
            volume_item = QTableWidgetItem(self.format_number(volume))
            volume_item.setData(Qt.ItemDataRole.UserRole, volume)
            volume_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table.setItem(row, 4, volume_item)
            
            # Average volume
            avg_vol = stock.get('avg_volume', 0)
            avg_vol_item = QTableWidgetItem(self.format_number(avg_vol))
            avg_vol_item.setData(Qt.ItemDataRole.UserRole, avg_vol)
            avg_vol_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            
            # Highlight unusual volume
            if volume > avg_vol * 2:
                avg_vol_item.setBackground(QColor(255, 200, 0, 100))
            
            self.table.setItem(row, 5, avg_vol_item)
            
            # Float
            float_shares = stock.get('float', 0)
            float_item = QTableWidgetItem(self.format_number(float_shares))
            float_item.setData(Qt.ItemDataRole.UserRole, float_shares)
            float_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            
            # Color code low float
            if float_shares < 10_000_000:
                float_item.setBackground(QColor(100, 200, 255, 150))
            elif float_shares < 50_000_000:
                float_item.setBackground(QColor(150, 255, 150, 100))
            
            self.table.setItem(row, 6, float_item)
            
            # Vol/Float ratio
            vol_float = (volume / float_shares * 100) if float_shares > 0 else 0
            ratio_item = QTableWidgetItem(f"{vol_float:.1f}%")
            ratio_item.setData(Qt.ItemDataRole.UserRole, vol_float)
            ratio_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Highlight high ratios
            if vol_float > 100:
                ratio_item.setBackground(QColor(255, 100, 100))
            elif vol_float > 50:
                ratio_item.setBackground(QColor(255, 200, 0))
            
            self.table.setItem(row, 7, ratio_item)
            
            # Market cap
            market_cap = stock.get('market_cap', 0)
            cap_item = QTableWidgetItem(self.format_number(market_cap))
            cap_item.setData(Qt.ItemDataRole.UserRole, market_cap)
            cap_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table.setItem(row, 8, cap_item)
            
            # Day range
            day_low = stock.get('day_low', 0)
            day_high = stock.get('day_high', 0)
            range_item = QTableWidgetItem(f"${day_low:.2f} - ${day_high:.2f}")
            range_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 9, range_item)
        
        self.table.setSortingEnabled(True)
        self.table.sortItems(0, Qt.SortOrder.DescendingOrder)
    
    def create_colored_item(self, text: str, value: float) -> QTableWidgetItem:
        """Create table item with color based on value"""
        item = QTableWidgetItem(text)
        
        # Color gradient: green for gains
        if value > 0:
            intensity = min(255, int(abs(value) * 1.5))
            item.setBackground(QColor(0, intensity, 0, 120))
            item.setForeground(QColor(255, 255, 255))
        
        return item
    
    def format_number(self, num: float) -> str:
        """Format numbers with K/M/B suffixes"""
        if num >= 1_000_000_000:
            return f"{num/1_000_000_000:.2f}B"
        elif num >= 1_000_000:
            return f"{num/1_000_000:.2f}M"
        elif num >= 1_000:
            return f"{num/1_000:.2f}K"
        else:
            return f"{num:.0f}"
    
    def on_table_cell_clicked(self, row: int, column: int):
        """Handle cell click - if symbol column (1), open news"""
        if column == 1:
            # Get the symbol from the clicked cell's UserRole data
            symbol_item = self.table.item(row, column)
            if symbol_item:
                symbol = symbol_item.data(Qt.ItemDataRole.UserRole)
                if symbol:
                    self.view_news(symbol)

    def on_table_double_click(self, index):
        """Handle double-click on table"""
        row = index.row()
        # Get symbol from the Symbol column (column 1)
        symbol_item = self.table.item(row, 1)
        if symbol_item:
            symbol = symbol_item.data(Qt.ItemDataRole.UserRole)
            if symbol:
                self.view_chart(symbol)
    
    def show_context_menu(self, position):
        """Show enhanced context menu"""
        menu = QMenu()

        row = self.table.currentRow()
        if row < 0:
            return

        # Get symbol from the Symbol column (column 1)
        symbol_item = self.table.item(row, 1)
        if not symbol_item:
            return

        symbol = symbol_item.data(Qt.ItemDataRole.UserRole)
        if not symbol:
            return

        # Find the stock data for additional info
        stock = None
        for s in self.stocks_data:
            if s.get('symbol') == symbol:
                stock = s
                break

        if not stock:
            return
        
        # Actions
        chart_action = QAction(f"📈 View {symbol} Chart", self)
        chart_action.triggered.connect(lambda: self.view_chart(symbol))
        menu.addAction(chart_action)
        
        news_action = QAction(f"📰 View {symbol} News", self)
        news_action.triggered.connect(lambda: self.view_news(symbol))
        menu.addAction(news_action)
        
        info_action = QAction(f"ℹ️ Stock Info", self)
        info_action.triggered.connect(lambda: self.show_stock_info(stock))
        menu.addAction(info_action)
        
        menu.addSeparator()
        
        copy_action = QAction(f"📋 Copy Symbol ({symbol})", self)
        copy_action.triggered.connect(lambda: self.copy_to_clipboard(symbol))
        menu.addAction(copy_action)
        
        menu.exec(self.table.viewport().mapToGlobal(position))
    
    def view_chart(self, symbol: str):
        """Open chart in browser"""
        url = QUrl(f"https://finance.yahoo.com/chart/{symbol}")
        QDesktopServices.openUrl(url)
    
    def view_news(self, symbol: str):
        """Open news in browser"""
        url = QUrl(f"https://finance.yahoo.com/quote/{symbol}/news")
        QDesktopServices.openUrl(url)
    
    def show_stock_info(self, stock: Dict):
        """Show detailed stock information"""
        symbol = stock.get('symbol', 'N/A')
        info_text = f"""
Stock Information: {symbol}

Price: ${stock.get('price', 0):.2f}
Change: ${stock.get('change', 0):.2f} ({stock.get('change_percent', 0):.2f}%)

Volume: {self.format_number(stock.get('volume', 0))}
Average Volume: {self.format_number(stock.get('avg_volume', 0))}

Float Shares: {self.format_number(stock.get('float', 0))}
Market Cap: {self.format_number(stock.get('market_cap', 0))}

Day Range: ${stock.get('day_low', 0):.2f} - ${stock.get('day_high', 0):.2f}
Previous Close: ${stock.get('prev_close', 0):.2f}

News: {stock.get('has_news', '') if stock.get('has_news') else "None recent"}
        """
        
        QMessageBox.information(self, f"{symbol} Details", info_text)
    
    def copy_to_clipboard(self, text: str):
        """Copy to clipboard"""
        QApplication.clipboard().setText(text)
        self.status_label.setText(f"✓ Copied: {text}")
        self.status_timer.start(3000)
    
    def export_data(self):
        """Export to CSV"""
        if not self.stocks_data:
            QMessageBox.warning(self, "No Data", "No data to export")
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"stock_gainers_{timestamp}.csv"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                # Header
                f.write("Symbol,Price,Change%,Change$,Volume,Avg_Volume,Float,Vol/Float%,Market_Cap,Has_News\n")
                
                # Data
                for stock in self.stocks_data:
                    symbol = stock.get('symbol', '')
                    price = stock.get('price', 0)
                    change_pct = stock.get('change_percent', 0)
                    change_amt = stock.get('change', 0)
                    volume = stock.get('volume', 0)
                    avg_vol = stock.get('avg_volume', 0)
                    float_shares = stock.get('float', 0)
                    vol_float = (volume / float_shares * 100) if float_shares > 0 else 0
                    market_cap = stock.get('market_cap', 0)
                    has_news = stock.get('has_news', False)
                    
                    f.write(f"{symbol},{price:.2f},{change_pct:.2f},{change_amt:.2f},")
                    f.write(f"{volume},{avg_vol},{float_shares},{vol_float:.2f},")
                    f.write(f"{market_cap},{has_news}\n")
            
            self.status_label.setText(f"✓ Exported to {filename}")
            self.status_timer.start(5000)
            
            QMessageBox.information(self, "Export Complete", 
                                  f"Data exported successfully to:\n{filename}")
        
        except Exception as e:
            QMessageBox.critical(self, "Export Error", f"Failed to export: {str(e)}")
    
    def show_settings(self):
        """Show settings menu"""
        menu = QMenu(self)

        # Column visibility submenu
        columns_menu = menu.addMenu("📊 Show/Hide Columns")

        # Get all column headers
        headers = [
            "Day % Change (AH % Change)",
            "Symbol / News",
            "Price",
            "Change ($)",
            "Volume",
            "Avg Volume",
            "Float",
            "Vol/Float",
            "Market Cap",
            "Day Range"
        ]

        for col_idx, header in enumerate(headers):
            # Don't allow hiding the symbol column
            if col_idx == 1:
                continue

            action = QAction(header, self)
            action.setCheckable(True)
            action.setChecked(not self.table.isColumnHidden(col_idx))
            action.triggered.connect(lambda checked, idx=col_idx: self.toggle_column_visibility(idx, checked))
            columns_menu.addAction(action)

        menu.addSeparator()

        # Other settings (placeholder)
        info_action = QAction("ℹ️ About", self)
        info_action.triggered.connect(self.show_about)
        menu.addAction(info_action)

        # Show menu at button position
        menu.exec(self.settings_btn.mapToGlobal(self.settings_btn.rect().bottomLeft()))
    
    def toggle_column_visibility(self, column_idx: int, visible: bool):
        """Toggle column visibility"""
        self.table.setColumnHidden(column_idx, not visible)

    def show_about(self):
        """Show about dialog"""
        about_text = """
Advanced Stock Scanner - Top Gainers

Version: 2.0

Features:
• Real-time stock data from Yahoo Finance
• After-hours trading data
• News indicators (🔥 <24hrs, 📰 24-72hrs)
• Advanced filtering (price, volume, market cap, gains)
• Customizable column visibility
• Auto-refresh capability
• Export to CSV

Click on ticker symbols to view news
Double-click anywhere to view charts
        """
        QMessageBox.information(self, "About Stock Scanner", about_text)

    def clear_status(self):
        """Clear status message"""
        self.status_label.setText("Ready")
        self.status_timer.stop()
    
    def on_auto_refresh_toggled(self, checked: bool):
        """Handle auto-refresh toggle"""
        self.auto_refresh = checked
        if checked:
            self.refresh_timer.start(self.refresh_interval * 1000)
        else:
            self.refresh_timer.stop()
    
    def on_interval_changed(self, value: int):
        """Handle interval change"""
        self.refresh_interval = value
        if self.auto_refresh:
            self.refresh_timer.start(self.refresh_interval * 1000)

    def on_afterhours_toggled(self, checked: bool):
        """Handle after-hours display toggle"""
        self.show_afterhours = checked
        # Refresh the table display with current data
        if self.stocks_data:
            self.populate_advanced_table()
    
    def apply_professional_theme(self):
        """Apply professional dark theme"""
        stylesheet = """
            QMainWindow {
                background-color: #1a1a2e;
                color: #eaeaea;
            }
            QTableWidget {
                background-color: #16213e;
                alternate-background-color: #1a2332;
                color: #eaeaea;
                gridline-color: #2d3748;
                border: 1px solid #2d3748;
                selection-background-color: #0f4c75;
            }
            QTableWidget::item:hover {
                background-color: #1f3a5f;
            }
            QHeaderView::section {
                background-color: #0f3460;
                color: #eaeaea;
                padding: 8px;
                border: 1px solid #2d3748;
                font-weight: bold;
                font-size: 11px;
            }
            QHeaderView::section:hover {
                background-color: #16213e;
            }
            QPushButton {
                background-color: #0f4c75;
                color: #ffffff;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #1a6db8;
            }
            QPushButton:pressed {
                background-color: #0a3557;
            }
            QPushButton:disabled {
                background-color: #2d3748;
                color: #718096;
            }
            QComboBox, QSpinBox {
                background-color: #16213e;
                color: #eaeaea;
                border: 1px solid #2d3748;
                padding: 6px;
                border-radius: 4px;
                min-width: 80px;
            }
            QComboBox:hover, QSpinBox:hover {
                border-color: #0f4c75;
            }
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox::down-arrow {
                width: 12px;
                height: 12px;
            }
            QCheckBox {
                color: #eaeaea;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 20px;
                height: 20px;
                border: 2px solid #2d3748;
                border-radius: 4px;
                background-color: #16213e;
            }
            QCheckBox::indicator:checked {
                background-color: #0f4c75;
                border-color: #0f4c75;
            }
            QCheckBox::indicator:hover {
                border-color: #0f4c75;
            }
            QLabel {
                color: #eaeaea;
                font-size: 12px;
            }
            QProgressBar {
                border: 1px solid #2d3748;
                border-radius: 4px;
                text-align: center;
                color: #eaeaea;
                background-color: #16213e;
                height: 25px;
            }
            QProgressBar::chunk {
                background-color: #0f4c75;
                border-radius: 3px;
            }
            QStatusBar {
                background-color: #0f3460;
                color: #eaeaea;
                border-top: 1px solid #2d3748;
            }
            QMenu {
                background-color: #16213e;
                color: #eaeaea;
                border: 1px solid #2d3748;
                padding: 5px;
            }
            QMenu::item {
                padding: 8px 30px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: #0f4c75;
            }
            QScrollBar:vertical {
                background-color: #16213e;
                width: 14px;
                border: none;
            }
            QScrollBar::handle:vertical {
                background-color: #2d3748;
                border-radius: 7px;
                min-height: 30px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #0f4c75;
            }
        """
        
        self.setStyleSheet(stylesheet)
    
    def closeEvent(self, event):
        """Handle window close"""
        if self.fetcher_thread and self.fetcher_thread.isRunning():
            self.fetcher_thread.stop()
            self.fetcher_thread.wait(3000)
        event.accept()


def main():
    """Main entry point"""
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    app.setApplicationName("Advanced Stock Scanner")
    
    window = AdvancedStockScannerWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
