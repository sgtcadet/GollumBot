import MetaTrader5 as mt5
import re
import logging
import json
logging.basicConfig(format='[%(levelname) 5s/%(asctime)s] %(name)s: %(message)s',
                    level=logging.WARNING)

from telethon import TelegramClient, events

# Load credentials from config.json
with open("config.json","r") as file:
    config = json.load(file)

# Extract Credentials 
mt5_credentials = config["mt5"]
telegram_credentials = config["telegram"]


client = TelegramClient('anon', telegram_credentials['api_id'], telegram_credentials['api_hash'])

EVENT_CONSTANT = "GOLDEN SPIKES DETECTOR"

BUY_CONSTANT = "Buy"
SELL_CONSTANT = "Sell"

SYM_DESC_BOOM_1000_INDEX = "Boom 1000 Index"
SYM_DESC_BOOM_900_INDEX = "Boom 900 Index"
SYM_DESC_BOOM_600_INDEX = "Boom 600 Index"
SYM_DESC_BOOM_500_INDEX = "Boom 500 Index"
SYM_DESC_BOOM_300_INDEX = "Boom 300 Index"


SYM_DESC_CRASH_1000_INDEX = "Crash 1000 Index"
SYM_DESC_CRASH_900_INDEX = "Crash 900 Index"
SYM_DESC_CRASH_600_INDEX = "Crash 600 Index"
SYM_DESC_CRASH_500_INDEX = "Crash 500 Index"
SYM_DESC_CRASH_300_INDEX = "Crash 300 Index"

SYM_BOOM__300N = "BOOM300N"
SYM_BOOM__900N = "BOOM900N"
SYM_BOOM__500 = "BOOM500"
SYM_BOOM__600 = "BOOM600"
SYM_BOOM__1000 = "BOOM1000"

SYM_CRASH__300N = "CRASH300N"
SYM_CRASH__900 = "CRASH900"
SYM_CRASH__500 = "CRASH500"
SYM_CRASH__600 = "CRASH600"
SYM_CRASH__1000 = "CRASH1000"



# display data on the MetaTrader 5 package
print("MetaTrader5 package author: ", mt5.__author__)
print("MetaTrader5 package version: ", mt5.__version__)

# establish connection to the MetaTrader 5 terminal

if not mt5.initialize(login=mt5_credentials['account'],
                      server=mt5_credentials['server'],
                      password=mt5_credentials['password']):
# if not mt5.initialize():
    print("initialize() -- failed, error code =",mt5.last_error())
    mt5.shutdown()
    quit()
    


# display data on connection status, server name and trading account
# print(mt5.terminal_info())
#account=61911400
authorized=mt5.login(mt5_credentials['account'], 
                     mt5_credentials['password'],
                     mt5_credentials['server'])
bigTest = {}

if authorized:
    # display trading account data in the form of a list
    account_info_dict = mt5.account_info()._asdict()
    print("Acccount Login: {}".format(account_info_dict['login']))
else:
    print("failed to connect at account #{}, error code: {}".format(mt5_credentials['account'], mt5.last_error()))


@client.on(events.NewMessage)
async def my_event_handler(event):
    if EVENT_CONSTANT in event.raw_text: # If "GOLDEN SPIKES DETECTOR"
        orderDict = {
            "symbol": getSymbolRef(event.raw_text),
            "type": getOrderType(event.raw_text),
            "tp": getTP01(event.raw_text)
        }
        print("[INFO] - Constructing Order Object")
        print ("[INFO] [OBJECT] '{}".format(orderDict.values()))
        if orderDict["type"] != None and orderDict["symbol"] != None:
            await client.send_message(telegram_credentials['c2'],"Gollum V2 => Potential '{}' Order for '{}' detected".format(orderDict["type"],orderDict["symbol"]))

            print("[INFO] - Potential Order Detected")
            if orderDict["symbol"] != "[WARNING] NO SYMBOL DETECTED":
                
                print("[INFO] - Order structure formed")
                # prepare the request structure
                symbol = getSymbolRef(event.raw_text)
                #symbol = "Boom 1000 Index" #"USDJPY" 
                symbol_info = mt5.symbol_info(symbol)

                if symbol_info is None:
                    print(symbol, " not found, can not call order_check()")
                    mt5.shutdown() # I dont want to s
                    quit()

                # if the symbol is unavailable in MarketWatch, add it
                if not symbol_info.visible:
                    print(symbol, "is not visible, trying to switch on")
                    if not mt5.symbol_select(symbol,True):
                        print("symbol_select({}}) failed, exit",symbol)
                        mt5.shutdown()
                        quit()

                lot = symbol_info.volume_min
                point = mt5.symbol_info(symbol).point
                price = mt5.symbol_info_tick(symbol).ask
                deviation = 20 # Revisit

                 # **Calculate Stop Loss based on 1:1 Risk-Reward**
                sl_price = setStopLoss(orderDict["type"], price, float(orderDict["tp"]))

                # Needed for market execution (action,symbol,volume,type,type_filling, magic?, comment?)
                request = {
                    "action": mt5.TRADE_ACTION_DEAL,
                    "symbol": symbol,
                    "volume": lot,
                    "type": mt5.ORDER_TYPE_BUY if orderDict["type"] == 'BUY' else mt5.ORDER_TYPE_SELL,
                    "price": price,
                    "sl": sl_price,
                    "tp": (float(orderDict["tp"])),
                    "deviation": deviation,
                    "magic":234000,
                    "comment": "python script open",
                    "type_time": mt5.ORDER_TIME_GTC,
                    "type_filling": mt5.ORDER_FILLING_FOK,
                }

                # send a trading request
                try:
                    await sendOrder(request,symbol,lot,price)
                except Exception as err:
                    print("idk wtf happen")
                    print(f"Unexpected {err=}, {type(err)=}")
                    raise
            else:
                print("[INFO] - Order Structure Failed")
                
async def sendOrder(request, symbol,lot,price):
    result = mt5.order_send(request)
    # check the execution result
    print("1. order_send(): Symbol {} {} lots at {}".format(symbol,lot,price))
    if result.retcode != mt5.TRADE_RETCODE_DONE:
        print("2. order_send failed, retcode={}".format(result.retcode))
        # request the result as a dictionary and display it element by element
        result_dict=result._asdict()
        for field in result_dict.keys():
            print("   {}={}".format(field,result_dict[field]))
            # if this is a trading request structure, display it element by element as well
            if field=="request":
                traderequest_dict=result_dict[field]._asdict()
                for tradereq_filed in traderequest_dict:
                    print("       traderequest: {}={}".format(tradereq_filed,traderequest_dict[tradereq_filed]))
        print("shutdown() and quit")

        mt5.shutdown()
        quit()

    print("2. order_send done, ", result)
    await client.send_message(telegram_credentials['c2'],"Gollum => Order sent: Symbol '{}' {} lots at {} - {}".format(symbol,lot,price,result.order))
    print("   opened position with POSITION_TICKET={}".format(result.order))
   
def getOrderType(event_string):
    if BUY_CONSTANT in event_string:
        return "BUY"
    elif SELL_CONSTANT in event_string:
        return "SELL"

def setStopLoss(orderType, price, tp):
    """
    Set Stop Loss (SL) based on a 1:1 Risk-Reward Ratio (RRR).
    
    :param orderType: "BUY" or "SELL"
    :param price: Entry price
    :param tp: Take Profit price
    :return: Stop Loss price
    """
    risk_distance = abs(tp - price)  # Calculate distance between price and TP

    if orderType == "BUY":
        sl = price - risk_distance  # Stop loss is below entry price
    else:
        sl = price + risk_distance  # Stop loss is above entry price
    
    return round(sl, 5)  # Round SL to match price precision

# ----- START of Old Implementation -----
# def setStopLoss(orderType, price,tp):
#     diffInPrice = 0
#     stopDivisor = 2 # RR 1:2
#     devisedVal = 0
#     sl = 0

#     if orderType == "BUY":
#         diffInPrice = tp - price
#         devisedVal = diffInPrice / stopDivisor
#         sl = price - devisedVal
#     else:
#         diffInPrice = price - tp
#         devisedVal = diffInPrice / stopDivisor
#         sl = price + devisedVal
#     return float(sl)
# ----- END of Old Implementation -----

def getSymbolRef(event_string):
    if SYM_DESC_BOOM_1000_INDEX in event_string:
        return SYM_DESC_BOOM_1000_INDEX
    elif SYM_DESC_BOOM_300_INDEX in event_string:
        return SYM_DESC_BOOM_300_INDEX
    elif SYM_DESC_BOOM_500_INDEX in event_string:
        return SYM_DESC_BOOM_500_INDEX
    elif SYM_DESC_CRASH_300_INDEX in event_string:
        return SYM_DESC_CRASH_300_INDEX
    elif SYM_DESC_CRASH_500_INDEX in event_string:
        return SYM_DESC_CRASH_500_INDEX
    elif SYM_DESC_CRASH_1000_INDEX in event_string:
        return SYM_DESC_CRASH_1000_INDEX
    elif SYM_DESC_CRASH_900_INDEX in event_string:
        return SYM_DESC_CRASH_900_INDEX
    elif SYM_DESC_BOOM_900_INDEX in event_string:
        return SYM_DESC_BOOM_900_INDEX
    elif SYM_DESC_CRASH_600_INDEX in event_string:
        return SYM_DESC_CRASH_600_INDEX
    elif SYM_DESC_BOOM_600_INDEX in event_string:
        return SYM_DESC_BOOM_600_INDEX
    else:
        return "[WARNING] NO SYMBOL DETECTED"
    

def extract_numbers(input_string):
    # Use regex to find all numeric parts in the string
    numbers = re.findall(r'\d+', input_string)
    return int(numbers[1]) if numbers else None
    
def getTP01(event_string):
    tp = ""
    lines = event_string.splitlines()
    tp_line = lines[len(lines) - 2]
    if "TP" in tp_line: 
        #tp = tp_line[8:].strip()
        tp = extract_numbers(tp_line)
    return tp

def getTP02(event_string):
    tp = ""
    lines = event_string.splitlines()
    tp_line = lines[len(lines) - 1]
    if "TP" in tp_line: 
        #tp = tp_line[8:].strip()
        tp = extract_numbers(tp_line)
    return tp  
        
client.start()
client.run_until_disconnected()


#event_string = "🔔 GOLDEN SPIKES DETECTOR \n📊 Crash 500 Index\n🕛 M5\n📶 Sell\n🎯 TP 1: 4145\n🎯 TP 2: 4134"

#event_string = "📣 GOLDEN SPIKES DETECTOR\n💥 Buy Boom 500 Index\n🏧 TP 1: 6949\n🏧 TP 2: 6969"

#event_string = "🔔 GOLDEN SPIKES DETECTOR\nCrash 900 Index Sell\n  TP 1: 13365\n  TP 2: 13344"
