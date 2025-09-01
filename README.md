# Crypto Trading Bot

A Python-based cryptocurrency trading bot that interacts with Binance exchange to automate trading strategies.

## Features

- Real-time balance checking
- Automated trading strategies
- Web interface for monitoring and control
- Environment variable based configuration

## Prerequisites

- Python 3.8+
- Binance API key and secret
- Required Python packages (see [Installation](#installation))

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd crypto-trading-bot
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate  # On Windows
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file based on the `.env.example` and add your Binance API credentials:
   ```
   BINANCE_API_KEY=your_api_key_here
   BINANCE_API_SECRET=your_api_secret_here
   ```

## Usage

1. Start the web interface:
   ```bash
   python app.py
   ```

2. Open your browser and navigate to `http://localhost:5000`

3. Monitor your balances and trading activity through the web interface

## Project Structure

```
.
├── templates/           # HTML templates for the web interface
├── .env                # Environment variables (not versioned)
├── .env.example        # Example environment variables
├── .gitignore          # Git ignore file
├── app.py              # Main application entry point
├── binance_balance_checker.py  # Binance API integration
└── requirements.txt    # Python dependencies
```

## Configuration

All sensitive configuration should be set in the `.env` file. See `.env.example` for available configuration options.

## Security

- Never commit your `.env` file to version control
- Use API keys with appropriate permissions (read-only where possible)
- Consider using IP whitelisting for your API keys

## Contributing

1. Fork the repository
2. Create a new branch for your feature
3. Commit your changes
4. Push to the branch
5. Create a new Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Disclaimer

This software is for educational purposes only. Use at your own risk. The developers are not responsible for any financial losses incurred while using this software.
