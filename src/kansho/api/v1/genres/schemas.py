from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class GenrePublic(BaseModel):
    id: UUID
    name: str = Field(
        ..., 
        min_length=3, 
        max_length=30, 
        description="Movie's genre", 
        examples=["Drama"]
        )
    model_config = ConfigDict(from_attributes=True)

class GenreCreate(BaseModel):
    name: str = Field(
            ..., 
            min_length=3, 
            max_length=30, 
            description="Movie's genre", 
            examples=["Drama"]
            )
    model_config = ConfigDict(from_attributes=True)

class GenreUpdate(BaseModel):
    name: str = Field(
            ..., 
            min_length=3, 
            max_length=30, 
            description="Movie's genre", 
            examples=["Drama"]
            )

class GenreInUse(GenrePublic):
    uses: int

class PaginatedGenres(BaseModel):
    page: int
    per_page: int
    total: int
    total_pages: int
    has_prev: bool
    has_next: bool
    #order_by: str
    direction: str
    search: str | None
    items: list[GenrePublic]
