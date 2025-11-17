from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta
from passlib.context import CryptContext
from jose import JWTError, jwt

from .database import engine, Base, get_db
from .models import Asset, User, Category
from .models.asset import AssetStatus
from .models.user import UserRole

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="IT Asset Management API",
    description="API for managing IT assets",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT settings
SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


# Pydantic schemas
from pydantic import BaseModel
from typing import Optional


class AssetCreate(BaseModel):
    name: str
    category: str
    serial_number: Optional[str] = None
    purchase_date: Optional[datetime] = None
    purchase_price: Optional[float] = None
    assigned_to: Optional[str] = None
    status: AssetStatus = AssetStatus.AVAILABLE
    location: Optional[str] = None
    notes: Optional[str] = None


class AssetResponse(BaseModel):
    id: str
    name: str
    category: str
    serial_number: Optional[str]
    purchase_date: Optional[datetime]
    purchase_price: Optional[float]
    assigned_to: Optional[str]
    status: str
    location: Optional[str]
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserCreate(BaseModel):
    email: str
    name: str
    password: str
    role: UserRole = UserRole.USER


class UserResponse(BaseModel):
    id: str
    email: str
    name: str
    role: str
    created_at: datetime

    class Config:
        from_attributes = True


class LoginRequest(BaseModel):
    email: str
    password: str


# Asset CRUD endpoints
@app.get("/api/assets", response_model=List[AssetResponse])
def get_assets(db: Session = Depends(get_db)):
    assets = db.query(Asset).all()
    return [
        AssetResponse(
            id=asset.id,
            name=asset.name,
            category=asset.category.name if asset.category else "Unknown",
            serial_number=asset.serial_number,
            purchase_date=asset.purchase_date,
            purchase_price=asset.purchase_price,
            assigned_to=asset.assigned_to.name if asset.assigned_to else None,
            status=asset.status.value,
            location=asset.location,
            notes=asset.notes,
            created_at=asset.created_at,
            updated_at=asset.updated_at,
        )
        for asset in assets
    ]


@app.get("/api/assets/{asset_id}", response_model=AssetResponse)
def get_asset(asset_id: str, db: Session = Depends(get_db)):
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    return AssetResponse(
        id=asset.id,
        name=asset.name,
        category=asset.category.name if asset.category else "Unknown",
        serial_number=asset.serial_number,
        purchase_date=asset.purchase_date,
        purchase_price=asset.purchase_price,
        assigned_to=asset.assigned_to.name if asset.assigned_to else None,
        status=asset.status.value,
        location=asset.location,
        notes=asset.notes,
        created_at=asset.created_at,
        updated_at=asset.updated_at,
    )


@app.post("/api/assets", response_model=AssetResponse, status_code=status.HTTP_201_CREATED)
def create_asset(asset_data: AssetCreate, db: Session = Depends(get_db)):
    # Get or create category
    category = db.query(Category).filter(Category.name == asset_data.category).first()
    if not category:
        category = Category(name=asset_data.category)
        db.add(category)
        db.flush()

    asset = Asset(
        name=asset_data.name,
        category_id=category.id,
        serial_number=asset_data.serial_number,
        purchase_date=asset_data.purchase_date,
        purchase_price=asset_data.purchase_price,
        status=asset_data.status,
        location=asset_data.location,
        notes=asset_data.notes,
    )
    db.add(asset)
    db.commit()
    db.refresh(asset)

    return AssetResponse(
        id=asset.id,
        name=asset.name,
        category=category.name,
        serial_number=asset.serial_number,
        purchase_date=asset.purchase_date,
        purchase_price=asset.purchase_price,
        assigned_to=None,
        status=asset.status.value,
        location=asset.location,
        notes=asset.notes,
        created_at=asset.created_at,
        updated_at=asset.updated_at,
    )


@app.put("/api/assets/{asset_id}", response_model=AssetResponse)
def update_asset(asset_id: str, asset_data: AssetCreate, db: Session = Depends(get_db)):
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    # Update category if needed
    category = db.query(Category).filter(Category.name == asset_data.category).first()
    if not category:
        category = Category(name=asset_data.category)
        db.add(category)
        db.flush()

    asset.name = asset_data.name
    asset.category_id = category.id
    asset.serial_number = asset_data.serial_number
    asset.purchase_date = asset_data.purchase_date
    asset.purchase_price = asset_data.purchase_price
    asset.status = asset_data.status
    asset.location = asset_data.location
    asset.notes = asset_data.notes
    asset.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(asset)

    return AssetResponse(
        id=asset.id,
        name=asset.name,
        category=category.name,
        serial_number=asset.serial_number,
        purchase_date=asset.purchase_date,
        purchase_price=asset.purchase_price,
        assigned_to=asset.assigned_to.name if asset.assigned_to else None,
        status=asset.status.value,
        location=asset.location,
        notes=asset.notes,
        created_at=asset.created_at,
        updated_at=asset.updated_at,
    )


@app.delete("/api/assets/{asset_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_asset(asset_id: str, db: Session = Depends(get_db)):
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    db.delete(asset)
    db.commit()
    return None


# User endpoints
@app.get("/api/users", response_model=List[UserResponse])
def get_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return users


@app.post("/api/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user_data: UserCreate, db: Session = Depends(get_db)):
    # Check if user exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed_password = pwd_context.hash(user_data.password)
    user = User(
        email=user_data.email,
        name=user_data.name,
        hashed_password=hashed_password,
        role=user_data.role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return user


# Categories endpoint
@app.get("/api/categories")
def get_categories(db: Session = Depends(get_db)):
    categories = db.query(Category).all()
    return [{"id": c.id, "name": c.name, "description": c.description} for c in categories]


# Auth endpoints
@app.post("/api/auth/login")
def login(request: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == request.email).first()
    if not user or not pwd_context.verify(request.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Create JWT token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    expire = datetime.utcnow() + access_token_expires
    to_encode = {"sub": user.email, "exp": expire}
    access_token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    return {
        "token": access_token,
        "user": UserResponse(
            id=user.id,
            email=user.email,
            name=user.name,
            role=user.role.value,
            created_at=user.created_at,
        ),
    }


# Health check
@app.get("/health")
def health_check():
    return {"status": "healthy"}


# Root endpoint
@app.get("/")
def root():
    return {
        "message": "IT Asset Management API",
        "version": "1.0.0",
        "docs": "/docs"
    }
