# IAM role
resource "aws_iam_role" "lambda_exec" {
  name = "knits-api-lambda-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
        Effect = "Allow"
        Action = "sts:AssumeRole"
        Principal = {
            Service = "lambda.amazonaws.com"
        }
    }]
  })
}

# CloudWatch logs
resource "aws_iam_role_policy_attachment" "lambda_logs" {
  role = aws_iam_role.lambda_exec.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

#DynamoDB access
resource "aws_iam_role_policy" "lambda_dynamo" {
  name = "knits_lambda_dynamo"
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
            data.aws_dynamodb_table.products.arn,
            data.aws_dynamodb_table.orders.arn
        ]
    }]
  })
}

# S3 access — allow Lambda to upload/delete product images
resource "aws_iam_role_policy" "lambda_s3" {
  name = "knits_lambda_s3"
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

#Lambda function
resource "aws_lambda_function" "api" {
  filename = "../backend/function.zip"
  source_code_hash = filebase64sha256("../backend/function.zip")
  function_name = "knits-api"
  role = aws_iam_role.lambda_exec.arn
  handler = "app.main.handler"
  runtime = "python3.12"
  timeout = 30
  memory_size = 256

  environment {
    variables = {
      PRODUCTS_TABLE = data.aws_dynamodb_table.products.name
      ORDERS_TABLE = data.aws_dynamodb_table.orders.name
      ENVIRONMENT = "prod"
      STRIPE_SECRET_KEY = var.stripe_secret_key
      STRIPE_WEBHOOK_SECRET = var.stripe_webhook_secret
      ADMIN_TOKEN = var.admin_token
      IMAGES_BUCKET = aws_s3_bucket.frontend.id
    }
  }
}
