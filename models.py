from pydantic import BaseModel, Field,RootModel
from typing import List, Dict, Optional, Union


# ---------- Price ----------
class Price(BaseModel):
    name: str
    currencyCode: Optional[str] = None
    price: float


# ---------- Specifications ----------
class SpecItem(BaseModel):
    key: str
    value: Optional[str]


class SpecificationGroup(BaseModel):
    key: str
    value: List[SpecItem]


# ---------- Rating ----------
class Rating(BaseModel):
    key: str
    value: float


# ---------- Review Graph ----------
class ReviewGraphItem(BaseModel):
    stars: int
    percentage: int
    color: str


# ---------- Reviews ----------
class Review(BaseModel):
    reviewer: Optional[str]
    title: Optional[str]
    comment: Optional[str]
    date: Optional[str]


class Reviews(RootModel[Dict[Union[int, str], List[Review]]]):
    pass


# ---------- Highlights ----------
class HighlightItem(BaseModel):
    key: Optional[str]
    value: Optional[str]


class Highlights(BaseModel):
    key: str
    value: List[HighlightItem]


# ---------- Similar Products ----------
class SimilarPrice(BaseModel):
    name: str
    price: float


class SimilarProduct(BaseModel):
    product_id: Union[int, str]
    img: Optional[str]
    prices: List[SimilarPrice]


# ---------- Colors & Sizes ----------
class OptionItem(BaseModel):
    key: str
    value: Optional[str]


class OptionGroup(BaseModel):
    key: str
    value: List[OptionItem]


# ---------- Stores ----------
class Store(BaseModel):
    code: str
    name: str
    open_time: Optional[str]
    close_time: Optional[str]
    phone_number: Optional[str]
    url: Optional[str]
    store_distance: Optional[str]

class Delivery(BaseModel):
    promis: Optional[str]   # keeping your API spelling
    image: Optional[str]
    benifits: Optional[List[str]]

# ---------- Main Product ----------
class Product(BaseModel):
    productid: int
    name: str
    modelname: str
    brandname: str

    prices: List[Price]
    specifictions: List[SpecificationGroup]

    images: List[str]
    videos: List[str]

    rating: Rating
    reviewgraph: List[ReviewGraphItem]
    reviews: Dict[Union[int, str], List[Review]]

    highlights: Optional[Highlights]

    similar_product: List[SimilarProduct]

    all_colors: Optional[OptionGroup]
    all_sizes: Optional[OptionGroup]

    stores: Optional[List[Store]]

    delivery: Optional[Delivery] 