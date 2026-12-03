# IAM role
resource "aws_iam_role" "lambda_exec" {
  name = "jewelry-api-lambda-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Action    = "sts:AssumeRole"
      Principal = { Service = "lambda.amazonaws.com" }
    }]
  })
}

# CloudWatch logs
resource "aws_iam_role_policy_attachment" "lambda_logs" {
  role       = aws_iam_role.lambda_exec.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

# DynamoDB access
resource "aws_iam_role_policy" "lambda_dynamo" {
  name = "jewelry_lambda_dynamo"
  role = aws_iam_role.lambda_exec.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Action = [
        "dynamodb:GetItem",
        "dynamodb:PutItem",
        "dynamodb:UpdateItem",
        "dynamodb:DeleteItem",
        "dynamodb:Query",
        "dynamodb:Scan"
      ]
      Resource = [
        aws_dynamodb_table.products.arn,
        aws_dynamodb_table.orders.arn
      ]
    }]
  })
}

# SSM access
resource "aws_iam_role_policy" "lambda_ssm" {
  name = "jewelry_lambda_ssm"
  role = aws_iam_role.lambda_exec.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Action = ["ssm:GetParameter"]
      Resource = [
        "arn:aws:ssm:us-east-1:*:parameter/jewelry/admin-token",
        "arn:aws:ssm:us-east-1:*:parameter/jewelry/stripe/test/secret_key",
        "arn:aws:ssm:us-east-1:*:parameter/jewelry/stripe/test/webhook_secret",
        "arn:aws:ssm:us-east-1:*:parameter/jewelry/stripe/prod/secret_key",
        "arn:aws:ssm:us-east-1:*:parameter/jewelry/stripe/prod/webhook_secret",
      ]
    }]
  })
}

# SES access
resource "aws_iam_role_policy" "lambda_ses" {
  name = "jewelry_lambda_ses"
  role = aws_iam_role.lambda_exec.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = ["ses:SendEmail", "ses:SendRawEmail"]
      Resource = "*"
    }]
  })
}

# S3 access — product images
resource "aws_iam_role_policy" "lambda_s3" {
  name = "jewelry_lambda_s3"
  role = aws_iam_role.lambda_exec.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = ["s3:PutObject", "s3:DeleteObject"]
      Resource = "${aws_s3_bucket.frontend.arn}/images/products/*"
    }]
  })
}

# Lambda function
resource "aws_lambda_function" "api" {
  filename         = "../backend/function.zip"
  source_code_hash = filebase64sha256("../backend/function.zip")
  function_name    = "jewelry-api"
  role             = aws_iam_role.lambda_exec.arn
  handler          = "app.main.handler"
  runtime          = "python3.12"
  timeout          = 30
  memory_size      = 256

  environment {
    variables = {
      PRODUCTS_TABLE = aws_dynamodb_table.products.name
      ORDERS_TABLE   = aws_dynamodb_table.orders.name
      ENVIRONMENT    = "prod"
      STRIPE_ENV     = var.stripe_env
      IMAGES_BUCKET  = aws_s3_bucket.frontend.id
      SHOP_EMAIL     = "hello@whimsy-crafts.com"
    }
  }
}
