## Overview
This Python script integrates MetaTrader 5 (MT5) with Telegram to receive trade signals and automatically execute trades on the MT5 trading platform. It listens for specific messages on Telegram that match a defined pattern, extracts relevant trading details (such as the asset, order type, and take profit level), and then sends trade orders to MT5.

### Key Functionalities
1. #### Imports and Logging Setup
  * Uses MetaTrader5 (mt5) for trading operations.
  * Uses telethon to connect to Telegram.
  * Configures logging for debugging purposes.

2. #### MetaTrader 5 Connection
  * Tries to initialize an MT5 connection using specified account credentials.
  * Retrieves and prints account information if successfully connected.

3. #### Telegram Client Setup
  * Connects to Telegram using the TelegramClient from telethon.
  * Listens for messages containing a specific phrase ("GOLDEN SPIKES DETECTOR").

4. #### Message Parsing & Trade Execution
  * When a matching message is received, the bot:
    * Extracts the symbol (e.g., "Boom 1000 Index").
    * Extracts the order type (Buy/Sell).
    * Extracts the take profit (TP) level.
  * Constructs an order dictionary.
  * Sends an alert message to Telegram.
  * If valid, submits the trade request to MT5.

5. #### Trade Execution in MT5
  * Prepares an order_send request with:
    * Symbol
    * Lot size
    * Order type (Buy/Sell)
    * Take Profit (TP)
  * Executes the trade using mt5.order_send(request).
  * Logs and handles errors.

6. #### Helper Functions
  * getOrderType(event_string): Determines if the order is a Buy or Sell.
  * getSymbolRef(event_string): Extracts the asset name.
  * extract_numbers(input_string): Extracts TP values from the message.
  * getTP01(event_string): Extracts the first take-profit value.
  * setStopLoss(orderType, price, tp): Calculates stop-loss levels.

7. #### Asynchronous Handling
  * The script uses async functions (my_event_handler, sendOrder) to process orders efficiently.

8. #### Main Execution
  * Starts the Telegram client.
  * Runs the bot until manually stopped.
