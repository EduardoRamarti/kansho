
from math import ceil
from uuid import UUID, uuid4

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from kansho.models.genre import GenreORM


class GenreRepository:
    def __init__(self, db: Session):
        self.db = db

    def search_genres(self, genre_name: str | None, direction: str, page: int, limit: int ) -> tuple[int, list[GenreORM]]:
            
            results = select(GenreORM)
            
            if genre_name:
                genre_name = genre_name.strip()
                # Concatena dinámicamente la cláusula WHERE a la consulta base. Sobreescribimos 'results' porque .where() devuelve una consulta nueva.
                results = results.where(GenreORM.title.ilike(f"%{genre_name}%"))
        
        
            total = self.db.scalar(select(func.count()).select_from(results.subquery())) or 0
            # 4. Viaja a la BD, ejecuta la consulta y rompe la tupla resultante para darnos el número entero puro (ej. 15).
            # 3. Prepara la instrucción "SELECT COUNT(*)".
            # 2. Prepara la instrucción "FROM" indicando de dónde va a contar.
            # 1. Toma nuestra consulta base (con todos sus filtros WHERE), la encierra en paréntesis y la vuelve una "tabla temporal".
            # 5. Defensa de Python: Si el conteo por alguna razón falla y devuelve 'None', asigna '0' por defecto.
    
            total_pages = ceil(total/limit)
    
            if page > total_pages or total_pages == 0:
                return (total, [])
    
    
            # if order_by == "title":
            #     order_col = func.lower(GenreORM.title) # if order_by == "title" else func.lower(GenreORM.director)
            #     # Tomamos el objeto de la columna (order_col), le indicamos la dirección (.asc o .desc) y finalmente concatenamos este "ORDER BY" a nuestra consulta principal 'results'.
            #     results = results.order_by(order_col.asc() if direction == "asc" else order_col.desc())
            # else:
            #     order_col = func.lower(DirectorORM.name)
            #     results = results.join(GenreORM.director).order_by(order_col.asc() if direction == "asc" else order_col.desc())
            #     #.order_by(MovieORM.asc() if direction == "asc" else order_col.desc())
        
    
            skip = (page-1)*limit
            #db.execute(): Viaja a la BD y trae los registros (en formato de tuplas).
            # .scalars(): Rompe las tuplas y extrae el objeto MovieORM puro.
            # .all(): Recolecta todos los objetos puros y los mete en una lista de Python [MovieORM, MovieORM].
            items = self.db.execute(results.limit(limit).offset(skip)).scalars().all()
    
            return (total, items)

    def search_genre_by_id(self, genre_id:UUID):
        genre = self.db.get(GenreORM, genre_id)
        return genre

    def search_genre_by_name(self, genre_name: str):
        result = self.db.scalar(select(GenreORM).where(GenreORM.name.ilike(f"%{genre_name}%")))
        return result

    def create_genre(self, genres:list[dict]):
        genres_set= set()
        genres_list=[]
        for i in genres:
            genre_name = i['name'].strip().title()
            if genre_name in genres_set:
                continue
            genre = self.db.scalar(select(GenreORM).where(GenreORM.name.ilike(genre_name))) 
            genres_set.add(genre_name)
            if not genre:
                genre = GenreORM(
                    id=uuid4(),
                    name=genre_name
                )
            genres_list.append(genre)
        return genres_list
    
    def delete_genre(self, genre_id: UUID):
        delete_genre = delete(GenreORM).where(GenreORM.id == genre_id)
        result = self.db.execute(delete_genre)
        self.db.commit()
        return result.rowcount > 0

