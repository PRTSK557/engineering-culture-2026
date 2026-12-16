"""Моделі даних сервісу."""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field

# Верхня межа опису. Анонсу події з місцем, часом і програмою вистачає двох
# тисяч символів; без межі один запит кладе в пам'ять процесу скільки завгодно.
DESCRIPTION_MAX_LENGTH = 2000


class ItemStatus(str, Enum):
    new = "new"
    in_progress = "in_progress"
    done = "done"


class ItemCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=DESCRIPTION_MAX_LENGTH)
    status: ItemStatus = ItemStatus.new


class ItemUpdate(BaseModel):
    """Часткове оновлення: змінюються тільки передані поля."""

    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=DESCRIPTION_MAX_LENGTH)
    status: ItemStatus | None = None


class Item(ItemCreate):
    id: int
    created_at: datetime
