import os
from datetime import date
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from database import Base, engine, get_db, wait_for_db
import models
import schemas

wait_for_db()
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Vereins-Inventarverwaltung API")

cors_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def serialize_loan(loan: models.Loan) -> schemas.LoanRead:
    is_overdue = loan.returned_at is None and loan.due_date < date.today()
    return schemas.LoanRead(
        id=loan.id,
        item_id=loan.item_id,
        borrower_name=loan.borrower_name,
        borrowed_at=loan.borrowed_at,
        due_date=loan.due_date,
        returned_at=loan.returned_at,
        is_overdue=is_overdue,
    )


def serialize_item(item: models.Item, include_history: bool = False):
    open_loan = next((loan for loan in item.loans if loan.returned_at is None), None)
    data = {
        "id": item.id,
        "inventory_number": item.inventory_number,
        "name": item.name,
        "category": item.category,
        "location": item.location,
        "description": item.description,
        "created_at": item.created_at,
        "status": "ausgeliehen" if open_loan else "verfügbar",
        "current_loan": serialize_loan(open_loan) if open_loan else None,
    }
    if include_history:
        return schemas.ItemDetailRead(
            **data,
            loans=[serialize_loan(loan) for loan in item.loans],
        )
    return schemas.ItemRead(**data)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/items", response_model=list[schemas.ItemRead])
def list_items(db: Session = Depends(get_db)):
    items = (
        db.query(models.Item)
        .options(selectinload(models.Item.loans))
        .order_by(models.Item.inventory_number.asc())
        .all()
    )
    return [serialize_item(item) for item in items]


@app.post("/items", response_model=schemas.ItemRead, status_code=status.HTTP_201_CREATED)
def create_item(payload: schemas.ItemCreate, db: Session = Depends(get_db)):
    existing = (
        db.query(models.Item)
        .filter(models.Item.inventory_number == payload.inventory_number)
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Inventarnummer '{payload.inventory_number}' existiert bereits.",
        )

    item = models.Item(**payload.model_dump())
    try:
        db.add(item)
        db.commit()
        db.refresh(item)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inventarnummer muss eindeutig sein.",
        )
    return serialize_item(item)


@app.get("/items/{item_id}", response_model=schemas.ItemDetailRead)
def get_item(item_id: int, db: Session = Depends(get_db)):
    item = (
        db.query(models.Item)
        .options(selectinload(models.Item.loans))
        .filter(models.Item.id == item_id)
        .first()
    )
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Gegenstand nicht gefunden.",
        )
    return serialize_item(item, include_history=True)


@app.put("/items/{item_id}", response_model=schemas.ItemRead)
def update_item(item_id: int, payload: schemas.ItemUpdate, db: Session = Depends(get_db)):
    item = (
        db.query(models.Item)
        .options(selectinload(models.Item.loans))
        .filter(models.Item.id == item_id)
        .first()
    )
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Gegenstand nicht gefunden.",
        )

    duplicate = (
        db.query(models.Item)
        .filter(
            models.Item.inventory_number == payload.inventory_number,
            models.Item.id != item_id,
        )
        .first()
    )
    if duplicate:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Inventarnummer '{payload.inventory_number}' wird bereits verwendet.",
        )

    for key, value in payload.model_dump().items():
        setattr(item, key, value)

    try:
        db.commit()
        db.refresh(item)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inventarnummer muss eindeutig sein.",
        )
    return serialize_item(item)


@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_item(item_id: int, db: Session = Depends(get_db)):
    try:
        item = (
            db.query(models.Item)
            .filter(models.Item.id == item_id)
            .with_for_update()
            .first()
        )
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Gegenstand nicht gefunden.",
            )

        open_loan = (
            db.query(models.Loan)
            .filter(models.Loan.item_id == item_id, models.Loan.returned_at.is_(None))
            .first()
        )
        if open_loan:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Ein Gegenstand mit offener Ausleihe darf nicht gelöscht werden.",
            )

        db.delete(item)
        db.commit()
    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise


@app.post("/items/{item_id}/borrow", response_model=schemas.LoanRead, status_code=status.HTTP_201_CREATED)
def borrow_item(item_id: int, payload: schemas.LoanCreate, db: Session = Depends(get_db)):
    try:
        # Sperrt den Gegenstand innerhalb der Transaktion (InnoDB Row-Lock)
        item = (
            db.query(models.Item)
            .filter(models.Item.id == item_id)
            .with_for_update()
            .first()
        )
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Gegenstand nicht gefunden.",
            )

        open_loan = (
            db.query(models.Loan)
            .filter(models.Loan.item_id == item_id, models.Loan.returned_at.is_(None))
            .first()
        )
        if open_loan:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Gegenstand ist bereits ausgeliehen.",
            )

        loan = models.Loan(
            item_id=item_id,
            borrower_name=payload.borrower_name,
            due_date=payload.due_date,
        )
        db.add(loan)
        db.commit()
        db.refresh(loan)
        return serialize_loan(loan)
    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise


@app.post("/items/{item_id}/return", response_model=schemas.LoanRead)
def return_item(item_id: int, db: Session = Depends(get_db)):
    try:
        item = (
            db.query(models.Item)
            .filter(models.Item.id == item_id)
            .with_for_update()
            .first()
        )
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Gegenstand nicht gefunden.",
            )

        open_loan = (
            db.query(models.Loan)
            .filter(models.Loan.item_id == item_id, models.Loan.returned_at.is_(None))
            .with_for_update()
            .first()
        )
        if not open_loan:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Für diesen Gegenstand existiert keine offene Ausleihe.",
            )

        open_loan.returned_at = models.utc_now()
        db.commit()
        db.refresh(open_loan)
        return serialize_loan(open_loan)
    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise


@app.get("/loans/overdue", response_model=list[schemas.OverdueLoanRead])
def list_overdue_loans(db: Session = Depends(get_db)):
    today = date.today()
    overdue_loans = (
        db.query(models.Loan)
        .options(selectinload(models.Loan.item))
        .filter(models.Loan.returned_at.is_(None), models.Loan.due_date < today)
        .order_by(models.Loan.due_date.asc())
        .all()
    )
    return [
        schemas.OverdueLoanRead(
            loan_id=loan.id,
            item_id=loan.item_id,
            inventory_number=loan.item.inventory_number,
            item_name=loan.item.name,
            borrower_name=loan.borrower_name,
            borrowed_at=loan.borrowed_at,
            due_date=loan.due_date,
            days_overdue=(today - loan.due_date).days,
        )
        for loan in overdue_loans
    ]