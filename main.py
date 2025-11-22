from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    create_engine,
    func,
    select,
    asc,
    desc,
)
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from datetime import datetime, date
from typing import Optional, List
from difflib import SequenceMatcher
import re

DATABASE_URL = "sqlite:///./animals.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base = declarative_base()


class Animal(Base):
    __tablename__ = "animals"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(30), unique=True, index=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


Base.metadata.create_all(bind=engine)


class AnimalNotFound(Exception):
    pass


class InvalidNameFormat(Exception):
    pass


class DuplicateName(Exception):
    pass


class InvalidSortParameter(Exception):
    pass


class SearchNotFound(Exception):
    pass


class AnimalCreate(BaseModel):
    name: str = Field(..., example="Burek")


class AnimalOut(BaseModel):
    id: int
    name: str
    created_at: datetime

    class Config:
        orm_mode = True


NAME_MAX_LEN = 30
NAME_MIN_LEN = 2


def validate_name_format(name: str):
    if len(name) < NAME_MIN_LEN or len(name) > NAME_MAX_LEN:
        raise InvalidNameFormat(f"Nazwa musi mieć od {NAME_MIN_LEN} do {NAME_MAX_LEN} znaków")
    if name.endswith(" "):
        raise InvalidNameFormat("Nazwa nie może mieć spacji na końcu")
    for ch in name:
        if ch == "-":
            continue
        if not ch.isalpha():
            raise InvalidNameFormat("Nazwa może zawierać tylko litery i myślniki")


def name_exists(db: Session, name: str, exclude_id: Optional[int] = None) -> bool:
    query = select(Animal).where(func.lower(Animal.name) == name.lower())
    if exclude_id is not None:
        query = query.where(Animal.id != exclude_id)
    return db.execute(query).first() is not None


def similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, a, b).ratio()


app = FastAPI(title="Animals API - Laboratory")


def error_response(error: str, message: str, status_code: int):
    return JSONResponse(status_code=status_code, content={"error": error, "message": message})


@app.exception_handler(AnimalNotFound)
async def animal_not_found_handler(request, exc: AnimalNotFound):
    return error_response("AnimalNotFound", str(exc), 404)


@app.exception_handler(InvalidNameFormat)
async def invalid_name_handler(request, exc: InvalidNameFormat):
    return error_response("InvalidNameFormat", str(exc), 400)


@app.exception_handler(DuplicateName)
async def duplicate_name_handler(request, exc: DuplicateName):
    return error_response("DuplicateName", str(exc), 400)


@app.exception_handler(InvalidSortParameter)
async def invalid_sort_handler(request, exc: InvalidSortParameter):
    return error_response("InvalidSortParameter", str(exc), 400)


@app.exception_handler(SearchNotFound)
async def search_not_found_handler(request, exc: SearchNotFound):
    return error_response("SearchNotFound", str(exc), 404)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/animals", response_model=List[AnimalOut])
def list_animals(
    sort: Optional[str] = Query(None, description="Sortowanie: name lub -name"),
    from_date: Optional[str] = Query(None, alias="from", description="YYYY-MM-DD"),
    to_date: Optional[str] = Query(None, alias="to", description="YYYY-MM-DD"),
    db: Session = Depends(get_db),
):
    if sort is not None and sort not in ("name", "-name"):
        raise InvalidSortParameter("Dozwolone parametry sort: name lub -name")

    stmt = select(Animal)

    if from_date:
        try:
            from_d = date.fromisoformat(from_date)
        except Exception:
            raise InvalidSortParameter("Parametr from musi byc w formacie YYYY-MM-DD")
        stmt = stmt.where(Animal.created_at >= datetime.combine(from_d, datetime.min.time()))

    if to_date:
        try:
            to_d = date.fromisoformat(to_date)
        except Exception:
            raise InvalidSortParameter("Parametr to musi byc w formacie YYYY-MM-DD")
        stmt = stmt.where(Animal.created_at <= datetime.combine(to_d, datetime.max.time()))

    if sort == "name":
        stmt = stmt.order_by(asc(Animal.name))
    elif sort == "-name":
        stmt = stmt.order_by(desc(Animal.name))
    else:
        stmt = stmt.order_by(asc(Animal.id))

    rows = db.execute(stmt).scalars().all()
    return rows


@app.get("/animals/{animal_id}", response_model=AnimalOut)
def get_animal(animal_id: int, db: Session = Depends(get_db)):
    animal = db.get(Animal, animal_id)
    if not animal:
        raise AnimalNotFound(f"Zwierzę o id={animal_id} nie istnieje")
    return animal


@app.post("/animals", response_model=AnimalOut, status_code=201)
def create_animal(payload: AnimalCreate, db: Session = Depends(get_db)):
    name = payload.name.strip()
    validate_name_format(name)
    if name_exists(db, name):
        raise DuplicateName(f"Nazwa '{name}' już istnieje")

    new = Animal(name=name)
    db.add(new)
    db.commit()
    db.refresh(new)
    return new


@app.delete("/animals/{animal_id}")
def delete_animal(animal_id: int, db: Session = Depends(get_db)):
    animal = db.get(Animal, animal_id)
    if not animal:
        raise AnimalNotFound(f"Zwierzę o id={animal_id} nie istnieje")
    db.delete(animal)
    db.commit()
    return {"message": "deleted"}


@app.put("/animals/{animal_id}", response_model=AnimalOut)
def update_animal(animal_id: int, payload: AnimalCreate, db: Session = Depends(get_db)):
    animal = db.get(Animal, animal_id)
    if not animal:
        raise AnimalNotFound(f"Zwierzę o id={animal_id} nie istnieje")
    new_name = payload.name.strip()
    validate_name_format(new_name)
    if name_exists(db, new_name, exclude_id=animal_id):
        raise DuplicateName(f"Nazwa '{new_name}' już istnieje")
    animal.name = new_name
    db.add(animal)
    db.commit()
    db.refresh(animal)
    return animal


@app.get("/animals/search", response_model=List[AnimalOut])
def search_animals(name: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    query = name.strip().lower()
    if not query:
        raise SearchNotFound("Parametr name nie może być pusty")

    stmt = select(Animal)
    animals = db.execute(stmt).scalars().all()

    results = []
    for a in animals:
        if query in a.name.lower():
            results.append((a, 1.0))

    for a in animals:
        if any(a.id == r[0].id for r in results):
            continue
        sim = similarity(query, a.name.lower())
        if sim >= 0.55:
            results.append((a, sim))

    if not results:
        raise SearchNotFound(f"Brak wyników dla zapytania: {name}")

    results.sort(key=lambda pair: (-pair[1], pair[0].name))
    return [pair[0] for pair in results]


@app.get("/")
def read_root():
    return {"message": "Animals API - użyj /docs aby zobaczyć API"}
