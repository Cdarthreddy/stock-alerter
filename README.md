# Serverless Stock Portfolio Alerter

A fully serverless AWS pipeline that monitors NSE stock prices on a schedule
and sends an alert when a stock crosses a price threshold you set.

## Architecture

```
EventBridge (schedule) --> Lambda --> yfinance (price data)
                              |
                              +--> DynamoDB (watchlist + thresholds)
                              |
                              +--> SNS (alert delivery)
```

- **EventBridge** triggers the Lambda function every 15 minutes during NSE
  market hours (Mon-Fri).
- **Lambda** reads the watchlist from DynamoDB, fetches current prices via
  `yfinance`, and compares each against its configured thresholds.
- **DynamoDB** (`StockWatchlist`) stores the symbols being tracked and their
  high/low alert targets.
- **SNS** delivers the alert (email/SMS) when a threshold is crossed.

## Why yfinance instead of a broker API

This project originally targeted the Upstox broker API for live NSE data.
Upstox (like most Indian broker APIs) requires an active trading account with
KYC-verified segments enabled, which in turn requires Indian residency --
not available for an Ireland-based developer. Since this project only reads
public price data and never places trades, a broker account isn't actually
necessary: `yfinance` provides the same price data with no account, no
OAuth flow, and no residency requirement.

## Setup

1. **DynamoDB table**: partition key `symbol` (string). Each item also has
   `target_high`, `target_low`, and `last_alerted_at`.
2. **SNS topic**: create a topic and subscribe an email or phone number.
3. **Lambda**: Python 3.12, deployed as a zip including `yfinance` and its
   dependencies (built for `manylinux2014_x86_64` since Lambda runs Linux).
   `boto3` is provided by the Lambda runtime and excluded from the package.
4. **IAM role**: scoped to exactly `dynamodb:Scan` on the watchlist table and
   `sns:Publish` on the alert topic -- no broader permissions.
5. **EventBridge rule**: cron schedule targeting the Lambda function, with
   `lambda:InvokeFunction` permission granted to `events.amazonaws.com`.

## Environment variables

| Variable     | Description                          |
|--------------|---------------------------------------|
| `TABLE_NAME` | DynamoDB table name (`StockWatchlist`) |
| `TOPIC_ARN`  | SNS topic ARN for alerts               |

## Known limitations / next steps

- yfinance has no official SLA and can rate-limit under heavy use; a
  production version would add retry/backoff and consider a licensed data
  vendor.
- Error handling logs and skips individual symbol failures rather than
  failing the whole run.
- Next: migrate manual CLI deployment to Infrastructure-as-Code (SAM or
  Terraform) for full reproducibility.
