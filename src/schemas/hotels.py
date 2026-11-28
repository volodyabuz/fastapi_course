from pydantic import BaseModel, ConfigDict


class HotelAdd(BaseModel):
    title: str
    location: str


class Hotel(HotelAdd):
    id: int

    model_config = ConfigDict(from_attributes=True)
    # from_attributes - вытащить атрибуты и преобразовать в словарь


class HotelPATCH(BaseModel):
    title: str | None = None
    location: str | None = None
