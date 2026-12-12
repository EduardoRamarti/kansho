
from math import ceil
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from kansho.api.v1.genres.repository import GenreRepository
from kansho.api.v1.genres.schemas import GenreCreate, GenrePublic, PaginatedGenres
from kansho.core.db import get_db
from kansho.core.security import get_current_user

router = APIRouter(prefix="/genres", tags=["genres"])

@router.post("",response_model=list[GenrePublic], response_description="Genre Created (ok)", status_code=status.HTTP_201_CREATED, description="Create Genres by sending a dictionary list")
def create_genre(genres: list[GenreCreate], db: Session = Depends(get_db), user = Depends(get_current_user)):
    repo = GenreRepository(db=db)
    genres = [genre.model_dump() for genre in genres if not repo.search_genre_by_name(genre)]
    
    try:
        gen_saved = []
        genres_created = repo.create_genre(genres=genres)
        for gen in genres_created:
            db.add(gen)
            gen_saved.append(gen)
        db.commit()
        return gen_saved
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(status_code=500, detail="Error while creating genre")

@router.get("", response_model=PaginatedGenres, status_code=status.HTTP_200_OK)
def list_genres(
    genre_name: str | None = Query(
        default=None,
        description="Search Genre by name",
        alias="search",
        min_length=3,
        max_length=50,
        pattern=r"^[\w\sáéíóúÁÉÍÓÚüÜ-]+$"
    ),
    # Set a limit for how manny movies show per page
    limit: int = Query(
        default=10,
        ge=1,
        le=50,
        description="Total results (1-50)"
    ),
    # Set where to start showing the movies, example: from which movie start
    page: int = Query(
        default=1,
        ge=1,
        description="Set page to show items"
    ),
    # Literal["id", "title"] restringe este parámetro para que SOLO acepte exactamente esas dos palabras.
    # Si el usuario intenta mandar "year" o cualquier otra cosa, FastAPI lo bloquea automáticamente con un error 422.
    # order_by: Literal["title", "director"] = Query(
    #     "title", description="Order by Movie title or Movie Director"
    # ),
    direction: Literal["asc", "desc"] = Query(
        "asc", description="Order direction"
    ),
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
    ):
    repo = GenreRepository(db)

    total, items = repo.search_genres(
        genre_name=genre_name,
        #order_by=order_by,
        direction=direction,
        page=page,
        limit=limit
    )
    total_pages = ceil(total/limit)
    if total_pages == 0:
        has_prev = False
        has_next = False
    else:
        has_prev = page > 1
        has_next = page < total_pages
        # PaginatedMovies(total=total, limit=limit, offset=offset, items=items)
    return PaginatedGenres(
        page=page,
        per_page=limit,
        total=total,
        total_pages=total_pages,
        has_prev=has_prev,
        has_next=has_next,
        #order_by=order_by,
        direction=direction,
        search=genre_name,
        items=items
    )

@router.put("")
def update_genre():
    pass

@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
def delete_genre(genre_id: UUID, db: Session = Depends(get_db), user = Depends(get_current_user)):
    repo = GenreRepository(db)

    if not repo.search_genre_by_id(genre_id):
        raise HTTPException(status_code=404, detail="Genre does not exist")

    try:
        repo.delete_genre(genre_id)
        return
    except SQLAlchemyError as e:
        db.rollback()
        print(f"ERROR DE SQLALCHEMY: {e}")
        raise HTTPException(status_code=500, detail="Error deleting this genre")
