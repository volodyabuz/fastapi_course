from sqlalchemy import insert, select, update, delete
from pydantic import BaseModel
from watchfiles import awatch

from src.schemas.hotels import Hotel


class BaseRepository:
    model = None
    schema: BaseModel = None

    def __init__(self, session):
        self.session = session

    async def get_filtered(self, **filters_by):
        query = select(self.model).filter_by(**filters_by)
        result = await self.session.execute(query)
        return [self.schema.model_validate(model) for model in result.scalars().all()]
        # model_validate - преобразовать в Pydantic-модель

    async def get_all(self, *args, **kwargs):
        return await self.get_filtered()
        # return result.scalars().all()  # scalars - вытащить объект из кортежа

    async def get_one_or_none(self, **filters_by):
        query = select(self.model).filter_by(**filters_by)
        result = await self.session.execute(query)

        model = result.scalars().one_or_none()
        if model is None:
            return None
        return self.schema.model_validate(model)

    async def add(self, data: BaseModel):
        add_stmt = insert(self.model).values(**data.model_dump()).returning(self.model)
        result = await self.session.execute(add_stmt)

        model = result.scalar_one()
        return self.schema.model_validate(model)

    async def edit(self, data: BaseModel, exclude_unset: bool = False, **filters_by) -> None:
        edit_stmt = (
            update(self.model)
            .values(**data.model_dump(exclude_unset=exclude_unset))
            .filter_by(**filters_by)
        )
        await self.session.execute(edit_stmt)

    async def delete(self, **filters_by) -> None:
        delete_stmt = delete(self.model).filter_by(**filters_by)
        await self.session.execute(delete_stmt)
