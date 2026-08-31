variable "aws_region" {
  description = "AWS region for all resources"
  type        = string
  default     = "ap-south-1"
}

variable "aws_account_id" {
  description = "Your AWS account ID"
  type        = string
  default     = "910560607524"
}

variable "deploy_bucket" {
  description = "S3 bucket holding the Lambda deployment zip"
  type        = string
  default     = "stock-alerter-deploy-siddharthreddy-10626"
}

variable "lambda_zip_key" {
  description = "S3 key of the Lambda deployment zip"
  type        = string
  default     = "lambda-deploy.zip"
}

variable "alert_email" {
  description = "Email address to subscribe to stock alerts"
  type        = string
  default     = ""
}
