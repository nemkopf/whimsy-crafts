from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # AWS
    aws_region: str = "us-east-1"
    products_table: str = "jewelry-products"
    orders_table: str = "jewelry-orders"

    # Stripe env — which key set to use: 'test' or 'prod'
    stripe_env: str = "test"

    # S3 — bucket that holds frontend assets + product images
    images_bucket: str = "jewelry.whimsy-crafts.com"

    # Email
    shop_email: str = "hello@whimsy-crafts.com"
    # Extra new-order recipients, comma-separated (Lambda env NOTIFY_EMAILS; kept out of the repo)
    notify_emails: str = ""

    # Environment
    environment: str = "dev"

    class Config:
        env_file = ".env"


settings = Settings()
