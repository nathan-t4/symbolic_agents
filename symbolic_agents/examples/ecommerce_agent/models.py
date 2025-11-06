from pydantic import BaseModel
from typing import List

class Product(BaseModel):
    id: str
    name: str
    price: float

class ProductList(BaseModel):
    products: List[Product]

class CartItem(BaseModel):
    product: Product
    quantity: int

class Cart(BaseModel):
    items: List[CartItem]