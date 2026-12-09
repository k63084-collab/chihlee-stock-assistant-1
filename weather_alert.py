
import os
import requests
from datetime import datetime
from zoneinfo import ZoneInfo
from bs4 import BeautifulSoup

# ==============================
# 基本設定
# ==============================

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

LATITUDE = 24.999
LONGITUDE = 121.500
LOCATION = "新北市中和區"

WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
SUSPENSION_URL = "https://www.dgpa.gov.tw/typh/daily/nds.html"

TZ = ZoneInfo("Asia/Taipei")


# ==============================
# Telegram 傳送訊息
# ==============================

def send_telegram(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    response = requests.post(
        url,
        data={
            "chat_id": CHAT_ID,
            "text": message
        },
        timeout=20
    )

    response.raise_for_status()

    result = response.json()

    if not result.get("ok"):
        raise RuntimeError("Telegram 傳送失敗")

    print("Telegram 訊息傳送成功")


# ==============================
# 功能一：每日降雨提醒
# ==============================

def check_weather():

    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "daily": "precipitation_probability_max",
        "timezone": "Asia/Taipei",
        "forecast_days": 1
    }

    response = requests.get(
        WEATHER_URL,
        params=params,
        timeout=20
    )

    response.raise_for_status()

    data = response.json()

    date = data["daily"]["time"][0]
    probability = data["daily"]["precipitation_probability_max"][0]

    print(f"查詢日期：{date}")
    print(f"最高降雨機率：{probability}%")

    if probability is not None and probability > 60:

        message = (
            f"☔ 今日降雨提醒\n\n"
            f"地點：{LOCATION}\n"
            f"日期：{date}\n"
            f"最高降雨機率：{probability}%\n\n"
            f"降雨機率超過60%，記得攜帶雨傘！"
        )

        send_telegram(message)

    else:
        print("降雨機率未超過60%，不發送通知")


# ==============================
# 功能二：台灣停班停課通知
# ==============================

def check_suspension():

    response = requests.get(
        SUSPENSION_URL,
        headers={
            "User-Agent": "Mozilla/5.0"
        },
        timeout=20
    )

    response.raise_for_status()

    soup = BeautifulSoup(
        response.content,
        "html.parser"
    )

    page_text = soup.get_text(" ", strip=True)

    if "無停班停課訊息" in page_text:
        print("目前沒有停班停課公告")
        return

    # 尋找新北市公告所在的表格列
    for row in soup.find_all("tr"):

        cells = row.find_all(["th", "td"])

        if not cells:
            continue

        row_text = " ".join(
            cell.get_text(" ", strip=True)
            for cell in cells
        )

        if "新北市" not in row_text:
            continue

        if (
            "停止上班" in row_text
            or "停止上課" in row_text
        ):

            now = datetime.now(TZ).strftime(
                "%Y-%m-%d %H:%M"
            )

            message = (
                "📢 新北市停班停課公告\n\n"
                f"地區：新北市\n"
                f"公告內容：{row_text}\n"
                f"查詢時間：{now}\n\n"
                "請以政府官方最新公告為準：\n"
                f"{SUSPENSION_URL}"
            )

            send_telegram(message)

            print("已發現新北市停班停課公告")
            return

    print("目前未找到新北市停班停課公告")


# ==============================
# 主程式
# ==============================

if __name__ == "__main__":

    print("開始執行每日自動通知")

    check_weather()

    check_suspension()

    print("所有查詢工作完成")
