output "api_url" {
  description = "API Gateway endpoint — paste into frontend/.env.production as VITE_API_URL"
  value = aws_apigatewayv2_stage.default.invoke_url
}