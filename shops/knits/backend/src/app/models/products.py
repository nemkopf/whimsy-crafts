from pydantic import BaseModel


class Product(BaseModel):
    id: str
    name: str
    category: str
    price: float
    description: str
    sizes: list[str]
    colors: list[str]
    in_stock: bool = True
    emoji: str = ""
    images: list[str] = []
    details: dict[str, str] = {}
    color_images: dict[str, int] = {}   # color name → image index (0-based)
