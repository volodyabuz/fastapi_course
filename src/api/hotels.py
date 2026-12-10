from fastapi import Query, APIRouter, Body
from fastapi.exceptions import HTTPException

from src.api.dependencies import PaginationDep, DBDep
from src.schemas.hotels import HotelPATCH, HotelAdd


router = APIRouter(prefix="/hotels", tags=["Отели"])


@router.get(
    "",
    summary="Получение данных об отеле",
    description="Можно указать <b>id</b> или <b>title</b> для фильтрации"
)
async def get_hotels(
        pagination: PaginationDep,
        db: DBDep,
        title: str | None = Query(None, description="Название отеля"),
        location: str | None = Query(None, description="Адрес отеля")
):
    per_page = pagination.per_page or 5

    return await db.hotels.get_all(
        title=title,
        location=location,
        limit=per_page,
        offset=per_page * (pagination.page - 1)
    )


@router.get(
    "/{hotel_id}",
    summary="Получение данных о конкретном отеле",
    description="Необходимо передать id отеля"
)
async def get_hotel(hotel_id: int, db: DBDep):
    return await db.hotels.get_one_or_none(id=hotel_id) or []


@router.post(
    "",
    summary="Добавление отеля",
    description="Добавляем данные об отеле: <b>title</b> и <b>name</b> обязательны!"
)
async def create_hotel(
        db: DBDep,
        hotel_data: HotelAdd = Body(openapi_examples={
            "1": {"summary": "Сочи", "value": {"title": "Отель Rich 5 звезд у моря", "location": "Сочи, ул. Моря, 1"}},
            "2": {"summary": "Дубай", "value": {"title": "Отель Deluxe у фонтана", "location": "Дубай, ул. Шейха, 2"}}
        })
):
    # Ниже строку убрать в ПРОДЕ
    # print(add_hotel_stmt.compile(compile_kwargs={"literal_binds": True})) # param: compile_kwargs=показать данные в консоль
    add_hotel_stmt = await db.hotels.add(hotel_data)
    # print(add_hotel_stmt.compile(engine,
    #                              compile_kwargs={"literal_binds": True}))  # param: engine - явное указание СУБД
    await db.commit() # оставляем
    return {"status": "OK", "data1": add_hotel_stmt}


@router.put(
    "/{hotel_id}",
    summary="Полное обновление данных об отеле",
    description="Обновляем данные об отеле: <b>title</b> и <b>name</b> обязательны!"
)
async def full_update_hotel(hotel_id: int, hotel_data: HotelAdd, db: DBDep):
    get_this_hotel = await db.hotels.get_one_or_none(id=hotel_id)
    if get_this_hotel:
        await db.hotels.edit(hotel_data, id=hotel_id)
        await db.commit()
    else:
        raise HTTPException(status_code=404, detail="Not Found")
    return {"status": "OK"}


@router.patch(
    "/{hotel_id}",
    summary="Частичное обновление данных об отеле",
    description="Обновляем данные об отеле: можно title, можно name"
)
async def partial_update_hotel(hotel_id: int, hotel_data: HotelPATCH, db: DBDep):
    get_this_hotel = await db.hotels.get_one_or_none(id=hotel_id)
    if get_this_hotel:
        await db.hotels.edit(hotel_data, exclude_unset=True, id=hotel_id)
        await db.commit()
    else:
        raise HTTPException(status_code=404, detail="Not Found")
    return {"status": "OK"}


@router.delete(
    "/{hotel_id}",
    summary="Удаление отеля",
    description="Удалится отель с указанным <i>hotel_id</i>"
)
async def delete_hotel(hotel_id: int, db: DBDep):
    get_this_hotel = await db.hotels.get_one_or_none(id=hotel_id)
    if get_this_hotel:
        await db.hotels.delete(id=hotel_id)
        await db.commit()
    else:
        raise HTTPException(status_code=404, detail="Not Found")
    return {"status": "OK"}
