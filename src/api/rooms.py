from fastapi import APIRouter
from fastapi.exceptions import HTTPException

from src.database import async_session_maker
from src.repositories.hotels import HotelsRepository
from src.repositories.rooms import RoomsRepository
from src.schemas.rooms import RoomAdd, RoomAddRequest, RoomPATCH


router = APIRouter(prefix="/hotels", tags=["Номера"])


@router.get("/{hotel_id}/rooms")
async def get_rooms(hotel_id: int):
    if hotel_id <= 0:
        raise HTTPException(status_code=400, detail="Hotel ID is invalid")
    async with async_session_maker() as session:
        return await RoomsRepository(session).get_filtered(hotel_id = hotel_id)


@router.get("/{hotel_id}/rooms/{room_id}")
async def get_currently_room(hotel_id: int, room_id: int):
    async with async_session_maker() as session:
        return await RoomsRepository(session).get_one_or_none(hotel_id=hotel_id, id=room_id) or []


@router.post('/{hotel_id}/rooms')
async def create_room(hotel_id: int, room_data: RoomAddRequest):
    _room = RoomAdd(**room_data.model_dump(), hotel_id=hotel_id)
    async with async_session_maker() as session:
        # Проверяем существование отеля
        hotel = await HotelsRepository(session).get_one_or_none(id=hotel_id)
        if not hotel:
            raise HTTPException(status_code=404, detail="Not Found")
        # Добавляем номер в отель
        add_room_stmt = await RoomsRepository(session).add(_room)
        await session.commit()
    return {"status": "OK", "data": add_room_stmt}


@router.put('/{hotel_id}/rooms/{room_id}')
async def edit_room(
        hotel_id: int,
        room_id: int,
        room_data: RoomAddRequest
):
    async with async_session_maker() as session:
        room = await room_is_exists(hotel_id=hotel_id, room_id=room_id)
        if not room:
            raise HTTPException(status_code=404, detail="Not Found")
        await RoomsRepository(session).edit(room_data, id=room_id, hotel_id=hotel_id)
        await session.commit()
    return {"status": "OK"}


@router.patch('/{hotel_id}/rooms/{room_id}')
async def partial_edit_room(
        hotel_id: int,
        room_id: int,
        room_data: RoomPATCH
):
    async with async_session_maker() as session:
        room = await room_is_exists(hotel_id=hotel_id, room_id=room_id)
        if not room:
            raise HTTPException(status_code=404, detail="Not Found")
        await RoomsRepository(session).edit(room_data, exclude_unset=True, id=room_id)
        await session.commit()
    return {"status": "OK"}


@router.delete('/{hotel_id}/rooms/{room_id}')
async def delete_room(hotel_id: int, room_id: int):
    async with async_session_maker() as session:
        room = await room_is_exists(hotel_id=hotel_id, room_id=room_id)
        if not room:
            raise HTTPException(status_code=404, detail="Not Found")
        await RoomsRepository(session).delete(id=room_id)
        await session.commit()
    return {"status": "OK"}


async def room_is_exists(hotel_id: int, room_id: int) -> bool:
    # Проверяет существование отеля/номера
    async with async_session_maker() as session:
        room = await RoomsRepository(session).get_one_or_none(hotel_id=hotel_id, id=room_id)
        return True if room else False
