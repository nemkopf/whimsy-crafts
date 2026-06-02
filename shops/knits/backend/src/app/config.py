from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # AWS
    aws_region: str = "us-east-1"
    products_table: str = "knits-products"
    orders_table: str = "knits-orders"

    # Stripe
    stripe_secret_key: str = ""
    stripe_webhook_secret: str = ""

    # Admin
    admin_token: str = ""

    # S3 — bucket that holds frontend assets + product images
    images_bucket: str = "knits.whimsy-crafts.com"

    # Environment
    environment: str = "dev"

    class Config:
        env_file = ".env"


settings = Settings()
