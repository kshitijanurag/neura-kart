from pydantic import BaseModel, Field


class ProductInfo(BaseModel):
    link: str = Field(description="Link of the product")
    price: float = Field(description="Price")
