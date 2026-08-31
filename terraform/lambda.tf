resource "aws_lambda_function" "alerter" {
  function_name = "stock-alerter"
  role          = aws_iam_role.lambda_role.arn
  handler       = "lambda_function.lambda_handler"
  runtime       = "python3.12"
  timeout       = 30
  memory_size   = 256
  architectures = ["x86_64"]

  s3_bucket = var.deploy_bucket
  s3_key    = var.lambda_zip_key

  environment {
    variables = {
      TABLE_NAME = aws_dynamodb_table.watchlist.name
      TOPIC_ARN  = aws_sns_topic.alerts.arn
    }
  }
}
