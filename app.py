from flask import Flask, request, jsonify, render_template
import requests
import threading
import time

app = Flask(__name__)

API_KEY = 'c42d0066-2d12-4e25-9c10-18504892293a'
BOT_ID = '5794474891:AAEAJ3wFk5knqqpyj01zd2VnWlPyxIUS-zs'
CHAT_ID = ''
COIN = 0
THRESHOLD = 0.0
RUNNING = False
INTERVAL = 30  # seconds

def get_crypto_info(coin_symbol):
    url = 'https://pro-api.coinmarketcap.com/v1/cryptocurrency/listings/latest'
    headers = {
        'X-CMC_PRO_API_KEY': API_KEY
    }
    response = requests.get(url, headers=headers)
    print(response)
    data = response.json()
    print(data)
    # Find the coin with the matching symbol
    for coin in data['data']:
        if coin['symbol'] == coin_symbol.upper():
            coin_name = coin['name']
            price = coin['quote']['USD']['price']
            return coin_name, price
    raise ValueError("Coin not found")


def send_message(chat_id, message):
    url = f"https://api.telegram.org/bot{BOT_ID}/sendMessage?chat_id={chat_id}&text={message}"
    requests.get(url)

def notifier():
    global RUNNING
    while RUNNING:
        try:
            coin_name, price = get_crypto_info(COIN)
            if price < THRESHOLD:
                msg = f'🔻 {coin_name} Price Drop Alert: ${price:.2f}'
            else:
                msg = f'📈 {coin_name} Price Above Threshold (${THRESHOLD}): ${price:.2f}'
            send_message(CHAT_ID, msg)
        except Exception as e:
            print("Error:", e)
        time.sleep(INTERVAL)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/start', methods=['POST'])
def start():
    global CHAT_ID, COIN, THRESHOLD, RUNNING
    if RUNNING:
        return jsonify({"status": "Notifier already running"}), 200
    data = request.json
    CHAT_ID = data['chat_id']
    COIN = data['coin'].upper()  # Symbol like "BTC"
    THRESHOLD = float(data['threshold'])
    RUNNING = True
    threading.Thread(target=notifier, daemon=True).start()
    return jsonify({"status": "Started"}), 200

@app.route('/stop', methods=['POST'])
def stop():
    global RUNNING
    RUNNING = False
    return jsonify({"status": "Stopped"}), 200

if __name__ == '__main__':
    app.run(debug=True)
