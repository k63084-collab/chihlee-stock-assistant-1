import requests
from bs4 import BeautifulSoup
import os
import time

# 要爬取的股票
stock = ["1101", "2330"]

# Telegram 設定：稍後由 GitHub Secrets 提供
token = os.environ["BOT_TOKEN"]
chat_id = os.environ["CHAT_ID"]

for i in range(len(stock)):

    # 現在處理的股票
    stockid = stock[i]

    # 網址塞入股票編號
    url = "https://tw.stock.yahoo.com/quote/" + stockid + ".TW"

    # 發送請求
    r = requests.get(url, headers={
        "User-Agent": "Mozilla/5.0"
    }, timeout=20)

    # 解析回應的 HTML
    soup = BeautifulSoup(r.text, "html.parser")

    # 定位股價
    price = soup.find(
        "span",
        class_=[
            "Fz(32px) Fw(b) Lh(1) Mend(16px) D(f) Ai(c) C($c-trend-down)",
            "Fz(32px) Fw(b) Lh(1) Mend(16px) D(f) Ai(c)",
            "Fz(32px) Fw(b) Lh(1) Mend(16px) D(f) Ai(c) C($c-trend-up)"
        ]
    )

    if price is None:
        print("無法取得股票 " + stockid + " 的股價")
        continue

    price = price.getText()

    # 回報的訊息
    message = "股票 " + stockid + " 即時股價為 " + price

    # Telegram Bot 回報股價
    telegram_url = (
        "https://api.telegram.org/bot"
        + token
        + "/sendMessage"
    )

    payload = {
        "chat_id": chat_id,
        "text": message
    }

    response = requests.post(
        telegram_url,
        data=payload,
        timeout=20
    )

    print(response.text)

    # 每次暫停 3 秒
    time.sleep(3)
