resource "aws_dynamodb_table" "products" {
  name         = "jewelry-products"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "id"

  attribute {
    name = "id"
    type = "S"
  }

  tags = {
    Shop = "jewelry"
  }
}

resource "aws_dynamodb_table" "orders" {
  name         = "jewelry-orders"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "order_id"

  attribute {
    name = "order_id"
    type = "S"
  }

  tags = {
    Shop = "jewelry"
  }
}
