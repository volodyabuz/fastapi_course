from fastapi import APIRouter, HTTPException
from watchfiles import awatch

from src.schemas.bookings import BookingAdd, BookingAddRequest
from src.api.dependencies import DBDep, UserIdDep


router = APIRouter(prefix="/bookings", tags=["Бронирования"])


@router.post("")
async def create_booking(booking_data: BookingAddRequest, db: DBDep, user_id: UserIdDep):
    if booking_data.date_to <= booking_data.date_from:
        raise HTTPException(status_code=400, detail="Дата выезда должна быть позже даты въезда")

    # Получаем стоимость бронирования
    room = await db.rooms.get_one_or_none(id=booking_data.room_id)
    price_room: int = room.price * (booking_data.date_to - booking_data.date_from).days

    # Добавляем бронирование
    _booking_data = BookingAdd(**booking_data.model_dump(), user_id=user_id, price=price_room)
    add_booking_stmt = await db.bookings.add(_booking_data)
    await db.commit()
    return {"status": "OK", "data": add_booking_stmt}


@router.get("")
async def get_bookings(db: DBDep):
    return await db.bookings.get_all()


@router.get("/me")
async def get_user_bookings(user_id: UserIdDep, db: DBDep):
    return await db.bookings.get_all(user_id=user_id)
