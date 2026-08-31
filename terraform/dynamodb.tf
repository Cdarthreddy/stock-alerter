resource "aws_dynamodb_table" "watchlist" {
  name         = "StockWatchlist"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "symbol"

  attribute {
    name = "symbol"
    type = "S"
  }
}
