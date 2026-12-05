# Keep the API Lambda warm so visitors don't wait ~2.5 s for a cold start.
#
# The function is looked up by name (data source) instead of referencing
# aws_lambda_function.api, so that applying these resources with -target can never
# pull Terraform's stale Lambda definition (STRIPE_ENV=test, old code) into the apply.
data "aws_lambda_function" "live" {
  function_name = "jewelry-api"
}

resource "aws_iam_role" "warmup_scheduler" {
  name = "jewelry-api-warmup-scheduler"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "scheduler.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy" "warmup_invoke" {
  name = "invoke-jewelry-api"
  role = aws_iam_role.warmup_scheduler.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = "lambda:InvokeFunction"
      Resource = data.aws_lambda_function.live.arn
    }]
  })
}

resource "aws_scheduler_schedule" "warmup" {
  name                = "jewelry-api-warmup"
  schedule_expression = "rate(5 minutes)"

  flexible_time_window {
    mode = "OFF"
  }

  target {
    arn      = data.aws_lambda_function.live.arn
    role_arn = aws_iam_role.warmup_scheduler.arn
    input    = jsonencode({ warmup = true }) # answered in app/main.py without touching FastAPI

    retry_policy {
      maximum_retry_attempts = 0
    }
  }
}
