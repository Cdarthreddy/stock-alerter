"""
Lambda handler for the stock alerter.

Reads the watchlist from DynamoDB, checks current prices via yfinance,
and publishes to SNS if a threshold is crossed.

This will be deployed to AWS Lambda -- EventBridge triggers it on a schedule.
"""

import boto3
import yfinance as yf
import os

REGION = os.environ.get("AWS_REGION", "ap-south-1")
TABLE_NAME = os.environ.get("TABLE_NAME", "StockWatchlist")
TOPIC_ARN = os.environ.get("TOPIC_ARN")  # set this as a Lambda env variable

dynamodb = boto3.resource("dynamodb", region_name=REGION)
table = dynamodb.Table(TABLE_NAME)
sns = boto3.client("sns", region_name=REGION)


def get_watchlist():
    response = table.scan()
    return response["Items"]


def get_current_price(symbol):
    ticker = yf.Ticker(symbol)
    data = ticker.history(period="1d")
    if data.empty:
        return None
    return float(data["Close"].iloc[-1])


def check_thresholds(item, current_price):
    target_high = float(item["target_high"])
    target_low = float(item["target_low"])
    symbol = item["symbol"]

    if current_price >= target_high:
        return f"{symbol} hit {current_price:.2f} -- at or above your high target of {target_high:.2f}"
    if current_price <= target_low:
        return f"{symbol} dropped to {current_price:.2f} -- at or below your low target of {target_low:.2f}"
    return None


def send_alert(message):
    sns.publish(
        TopicArn=TOPIC_ARN,
        Subject="Stock alert triggered",
        Message=message,
    )


def lambda_handler(event, context):
    watchlist = get_watchlist()
    alerts_sent = []

    for item in watchlist:
        symbol = item["symbol"]
        price = get_current_price(symbol)

        if price is None:
            print(f"{symbol}: could not fetch price, skipping")
            continue

        print(f"{symbol}: current price = {price:.2f}")

        alert_message = check_thresholds(item, price)
        if alert_message:
            print(f"  -> sending alert: {alert_message}")
            send_alert(alert_message)
            alerts_sent.append(alert_message)
        else:
            print(f"  -> within range, no alert")

    return {
        "statusCode": 200,
        "alerts_sent": alerts_sent,
    }


# Allows local testing without deploying to Lambda first
if __name__ == "__main__":
    result = lambda_handler({}, None)
    print("\nResult:", result)
