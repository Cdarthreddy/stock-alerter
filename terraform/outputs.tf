resource "aws_sns_topic_subscription" "email" {
  count     = var.alert_email == "" ? 0 : 1
  topic_arn = aws_sns_topic.alerts.arn
  protocol  = "email"
  endpoint  = var.alert_email
}

output "lambda_function_arn" {
  value = aws_lambda_function.alerter.arn
}

output "dynamodb_table_name" {
  value = aws_dynamodb_table.watchlist.name
}

output "sns_topic_arn" {
  value = aws_sns_topic.alerts.arn
}

output "eventbridge_rule_arn" {
  value = aws_cloudwatch_event_rule.schedule.arn
}
