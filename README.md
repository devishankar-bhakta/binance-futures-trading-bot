# Binance Futures Testnet Trading Bot

A professional, modular Python-based architecture for securely executing trading orders directly against the Binance Futures Testnet environment. Built as a validated, object-oriented system leveraging `python-binance`, it now proudly features two state-of-the-art interactive user interfaces: a Web-based **Streamlit Dashboard** and an Interactive Terminal **CLI Tool**.

## 📦 Project Structure

The project directory is purposely isolated to ensure clear separation of concerns, scalability, and strict security constraints:

* **`app.py`**: The fully interactive, real-time graphical web dashboard powered by Streamlit.
* **`cli.py`**: The secondary lightning-fast Terminal interface utilizing `questionary` interactive arrow-key selection prompts.
* **`bot/client.py`**: An object-oriented client manager connecting to `testnet.binancefuture.com` securely managing API footprints dynamically or via `.env`. Implements advanced timestamp synchronization latency offsets mathematically.
* **`bot/validators.py`**: Input sanitization rules guarding against faulty data structures prior to deploying network requests.
* **`bot/orders.py`**: Exposes the execution wrappers seamlessly translating UI selections into Binance API formats (`MARKET`, `LIMIT`, and Futures `STOP` protocols).
* **`bot/logging_config.py`**: Robust diagnostic logger generating rotating debug archives tracking exchange exceptions tightly into `./logs/bot.log`. 

## 🛠 Setup & Installation

Please follow these steps exactly to configure your local trading environment securely.

### 1. Requirements

- Python 3.8+ required for modern asynchronous networking properties inside `python-binance` and `streamlit`.

### 2. Environment Initialization

Initialize a generic Python virtual environment so dependencies don't clutter your system defaults, then launch the package installer:

```bash
# Generate the virtual environment sandbox
python -m venv venv

# Activate the venv (Windows PowerShell)
.\venv\Scripts\activate.ps1

# Install core runtime UI and Backend packages
pip install -r requirements.txt
```

### 3. API Keys Configuration

You must register and attach secure credentials explicitly scoped to Binance's Testnet servers.

1. Navigate to the [Binance Futures Testnet](https://testnet.binancefuture.com/) portal and request generic testing API Keys.
2. Locate the `.env.example` template physically generated inside your project root.
3. Establish a localized copy securely renaming `.env.example` exactly to `.env`:
   ```bash
   cp .env.example .env
   ```
4. Insert your newly generated sandbox credentials over the generated dummy text inside the `.env` configuration file. *Note: You can also securely bypass the `.env` file entirely by typing your passwords directly into the Streamlit Web UI during runtime.*

---

## 🎨 Interface 1: The Streamlit Web Dashboard (Recommended)

The easiest, most beautiful way to visualize your portfolio and interact with the trading API real-time.

**To Launch:**
```bash
streamlit run app.py
```
*Your default internet browser will automatically launch a secure local web-server connected dynamically to Binance via port `8501:localhost`.*

**Features:**
- Real-time USDT Margin Accounts tracker widget.
- Secure sidebar natively masking typed API credentials visually using `type="password"`.
- Comprehensive Order-Routing Forms.
- Live-updating Embedded Pandas `DataFrame` tracking the final 12 diagnostic logs instantly mapped from `bot.log` to track exact API errors!

---

## 🚀 Interface 2: Interactive Terminal Wizard

For power-users who prefer lighting-fast deployments strictly over a command line terminal without launching a web-browser. We migrated away from confusing `argparse` typing strings and implemented a hyper-modern dropdown system!

**To Launch:**
```bash
python cli.py
```

**Workflow:**
- Your terminal will natively prompt you through highly-dynamic questions: *Trading Symbol? Order Side? Market vs Stop Limit?*
- Arrow-key navigation seamlessly constructs your request.
- Provides a final `Y/n` visual checkpoint outlining the layout topology before officially hitting Binance testing servers.

---

## 🛡️ Architecture & Error Handling

This application enforces multiple strategic checkpoints designed to manage volatility and unpredictable environments securely:

- **Local Validation Phase**: Before risking network time, parameters natively trip against formatting checkers (e.g. quantity boundaries, explicitly restricting missing parameters during `STOP_LIMIT` bounds, and numeric validation).
- **RecvWindow & Timestamp Math**: Time synchronization logic guarantees API requests never reach Binance labeled "in the future" by algorithmically mathematically subtracting exact 1-second latency buffers against `serverTime`. 
- **Controlled Exception Protocol**: Actual interaction is scoped inside a `try/except` sequence explicitly filtering `BinanceAPIException`. Exchange-side errors (like triggering 'reduce-only' faults, fractional tick failures, or hitting $100 Notional Value blocks) map flawlessly back into the logging system capturing the exact trace without crashing the application natively!
