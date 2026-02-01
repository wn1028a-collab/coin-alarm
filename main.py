import os
import requests
import yfinance as yf
from datetime import datetime

# 깃허브 금고에서 꺼내오기 (수정하지 마세요!)
BOT_TOKEN = os.environ['MY_TOKEN']
CHAT_ID = os.environ['MY_ID']

def send_telegram(msg):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = {'chat_id': CHAT_ID, 'text': msg, 'parse_mode': 'Markdown'}
    try:
        requests.post(url, data=data)
    except Exception as e:
        print(f"전송 실패: {e}")

# 데이터 조회
print("데이터 조회 중...")
btc = yf.download('BTC-USD', period='3mo', progress=False)
ionq = yf.download('IONQ', period='1wk', progress=False)

# 지표 계산 (BTC 20일 이평선)
btc['MA20'] = btc['Close'].rolling(window=20).mean()

# 값 추출
btc_close = float(btc['Close'].iloc[-1])
btc_ma = float(btc['MA20'].iloc[-1])
prev_btc = float(btc['Close'].iloc[-2])
prev_ma = float(btc['MA20'].iloc[-2])
ionq_price = float(ionq['Close'].iloc[-1])

# 신호 판단
msg = ""
status = ""

if prev_btc <= prev_ma and btc_close > btc_ma:
    status = "🚀 *[강력 매수 신호]*"
    msg = "비트코인 상승장 진입! IONQ를 매수하세요."
elif prev_btc >= prev_ma and btc_close < btc_ma:
    status = "📉 *[전량 매도 신호]*"
    msg = "비트코인 하락장 진입! 현금화하세요."
else:
    # 매일 알림 (상승장/하락장 지속)
    if btc_close > btc_ma:
        status = "🔥 *[상승장 지속 중]*"
        msg = "추세가 좋습니다. 계속 보유(Hold)하세요."
    else:
        status = "❄️ *[하락장 지속 중]*"
        msg = "아직 하락세입니다. 관망(현금 보유)하세요."

final_msg = f"{status}\n\n📊 BTC: ${btc_close:,.0f} (기준선 ${btc_ma:,.0f})\n💎 IONQ: ${ionq_price:.2f}\n\n💬 {msg}"
print(final_msg)
send_telegram(final_msg)
