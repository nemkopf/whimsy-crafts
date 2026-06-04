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

# SSM access — allow Lambda to read secrets from Parameter Store
resource "aws_iam_role_policy" "lambda_ssm" {
  name = "knits_lambda_ssm"
  role = aws_iam_role.lambda_exec.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Action = ["ssm:GetParameter"]
      Resource = [
        "arn:aws:ssm:us-east-1:*:parameter/knits/admin-token",
        "arn:aws:ssm:us-east-1:*:parameter/knits/stripe/test/secret_key",
        "arn:aws:ssm:us-east-1:*:parameter/knits/stripe/test/webhook_secret",
        "arn:aws:ssm:us-east-1:*:parameter/knits/stripe/prod/secret_key",
        "arn:aws:ssm:us-east-1:*:parameter/knits/stripe/prod/webhook_secret",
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
      ORDERS_TABLE   = data.aws_dynamodb_table.orders.name
      ENVIRONMENT    = "prod"
      STRIPE_ENV     = var.stripe_env
      IMAGES_BUCKET  = aws_s3_bucket.frontend.id
      SHOP_EMAIL     = "hello@whimsy-crafts.com"
    }
  }
}
