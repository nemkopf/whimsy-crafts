data "aws_dynamodb_table" "products" {
  name = "knits-products"
}

data "aws_dynamodb_table" "orders" {
  name = "knits-orders"
}
