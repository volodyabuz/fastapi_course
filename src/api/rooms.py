from fastapi import APIRouter
from fastapi.exceptions import HTTPException

from src.api.dependencies import DBDep
from src.schemas.rooms import RoomAdd, RoomAddRequest, RoomPATCH


router = APIRouter(prefix="/hotels", tags=["Номера"])


@router.get("/{hotel_id}/rooms")
async def get_rooms(hotel_id: int, db: DBDep):
    if hotel_id <= 0:
        raise HTTPException(status_code=400, detail="Hotel ID is invalid")
    return await db.rooms.get_filtered(hotel_id = hotel_id)


@router.get("/{hotel_id}/rooms/{room_id}")
async def get_currently_room(hotel_id: int, room_id: int, db: DBDep):
        return await db.rooms.get_one_or_none(hotel_id=hotel_id, id=room_id) or []


@router.post('/{hotel_id}/rooms')
async def create_room(hotel_id: int, room_data: RoomAddRequest, db: DBDep):
    _room = RoomAdd(**room_data.model_dump(), hotel_id=hotel_id)
    # Проверяем существование отеля
    hotel = await db.hotels.get_one_or_none(id=hotel_id)
    if not hotel:
        raise HTTPException(status_code=404, detail="Not Found")
    # Добавляем номер в отель
    add_room_stmt = await db.rooms.add(_room)
    await db.commit()
    return {"status": "OK", "data": add_room_stmt}


@router.put('/{hotel_id}/rooms/{room_id}')
async def edit_room(
        hotel_id: int,
        room_id: int,
        room_data: RoomAddRequest,
        db: DBDep
):
    room = await room_is_exists(hotel_id=hotel_id, room_id=room_id, db=db)
    if not room:
        raise HTTPException(status_code=404, detail="Not Found")
    await db.rooms.edit(room_data, id=room_id, hotel_id=hotel_id)
    await db.commit()
    return {"status": "OK"}


@router.patch('/{hotel_id}/rooms/{room_id}')
async def partial_edit_room(
        hotel_id: int,
        room_id: int,
        room_data: RoomPATCH,
        db: DBDep
):
    room = await room_is_exists(hotel_id=hotel_id, room_id=room_id, db=db)
    if not room:
        raise HTTPException(status_code=404, detail="Not Found")
    await db.rooms.edit(room_data, exclude_unset=True, id=room_id)
    await db.commit()
    return {"status": "OK"}


@router.delete('/{hotel_id}/rooms/{room_id}')
async def delete_room(hotel_id: int, room_id: int, db: DBDep):
    room = await room_is_exists(hotel_id=hotel_id, room_id=room_id, db=db)
    if not room:
        raise HTTPException(status_code=404, detail="Not Found")
    await db.rooms.delete(id=room_id)
    await db.commit()
    return {"status": "OK"}


async def room_is_exists(hotel_id: int, room_id: int, db: DBDep) -> bool:
    # Проверяет существование отеля/номера
    room = await db.rooms.get_one_or_none(hotel_id=hotel_id, id=room_id)
    return True if room else False
