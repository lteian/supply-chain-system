from fastapi import FastAPI, Depends, HTTPException, status, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import StreamingResponse
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from typing import List, Optional
import os
import json

from app import config, models, schemas, auth, crud

# Database setup
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./supply_chain.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create tables
models.Base.metadata.create_all(bind=engine)

# Create default admin
def init_default_admin():
    db = SessionLocal()
    try:
        if not crud.get_user(db, "admin"):
            admin = crud.create_user(db, schemas.UserCreate(username="admin", password="admin123", role="admin"))
            print(f"✓ Default admin created: {admin.username} / admin123")
            
            # Create sample data
            supplier = crud.create_supplier(db, schemas.SupplierCreate(
                name="示例供应商 - 华为技术有限公司",
                type="硬件供应商",
                category="网络设备",
                remarks="示例数据，可删除"
            ))
            print(f"✓ Sample supplier created: {supplier.name}")
    finally:
        db.close()

init_default_admin()

# App
app = FastAPI(
    title="供应链管理系统",
    description="供应商和联系人信息管理平台 - Phase 1 MVP",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ==================== Auth ====================
@app.post("/api/auth/login", response_model=schemas.Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: sessionmaker = Depends(get_db)):
    user = crud.get_user(db, username=form_data.username)
    if not user or not auth.verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    
    access_token = auth.create_access_token(
        data={"sub": user.username, "role": user.role},
        expires_delta=config.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/api/auth/me", response_model=schemas.UserResponse)
async def get_current_user_info(current_user: dict = Depends(auth.get_current_user)):
    return current_user

# ==================== Users ====================
@app.get("/api/users", response_model=List[schemas.UserResponse])
async def list_users(current_user: dict = Depends(auth.get_current_user), db: sessionmaker = Depends(get_db)):
    auth.require_admin(current_user)
    return crud.get_users(db)

# ==================== Suppliers ====================
@app.get("/api/suppliers", response_model=List[schemas.SupplierResponse])
async def list_suppliers(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    supplier_type: Optional[str] = None,
    current_user: dict = Depends(auth.get_current_user),
    db: sessionmaker = Depends(get_db)
):
    suppliers = crud.get_suppliers(db, skip, limit, search, supplier_type)
    return suppliers

@app.post("/api/suppliers", response_model=schemas.SupplierResponse, status_code=201)
async def create_supplier(
    supplier: schemas.SupplierCreate,
    current_user: dict = Depends(auth.get_current_user),
    db: sessionmaker = Depends(get_db)
):
    auth.require_admin(current_user)
    return crud.create_supplier(db, supplier)

@app.get("/api/suppliers/{supplier_id}", response_model=schemas.SupplierResponse)
async def get_supplier(supplier_id: int, current_user: dict = Depends(auth.get_current_user), db: sessionmaker = Depends(get_db)):
    supplier = crud.get_supplier(db, supplier_id)
    if not supplier:
        raise HTTPException(status_code=404, detail="供应商不存在")
    
    contact_count = db.query(models.Contact).filter(models.Contact.supplier_id == supplier_id).count()
    supplier.contact_count = contact_count
    return supplier

@app.put("/api/suppliers/{supplier_id}", response_model=schemas.SupplierResponse)
async def update_supplier(
    supplier_id: int,
    supplier: schemas.SupplierUpdate,
    reason: Optional[str] = None,
    current_user: dict = Depends(auth.get_current_user),
    db: sessionmaker = Depends(get_db)
):
    auth.require_admin(current_user)
    result = crud.update_supplier(db, supplier_id, supplier.model_dump(exclude_unset=True), current_user.get("id"), reason)
    if not result:
        raise HTTPException(status_code=404, detail="供应商不存在")
    return result

@app.delete("/api/suppliers/{supplier_id}", status_code=204)
async def delete_supplier(
    supplier_id: int,
    reason: Optional[str] = None,
    current_user: dict = Depends(auth.get_current_user),
    db: sessionmaker = Depends(get_db)
):
    auth.require_admin(current_user)
    if not crud.delete_supplier(db, supplier_id, current_user.get("id"), reason):
        raise HTTPException(status_code=404, detail="供应商不存在")

# ==================== Contacts ====================
@app.get("/api/contacts", response_model=List[schemas.ContactResponse])
async def list_contacts(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    supplier_id: Optional[int] = None,
    current_user: dict = Depends(auth.get_current_user),
    db: sessionmaker = Depends(get_db)
):
    contacts = crud.get_contacts(db, skip, limit, search, supplier_id)
    return contacts

@app.post("/api/contacts", response_model=schemas.ContactResponse, status_code=201)
async def create_contact(
    contact: schemas.ContactCreate,
    current_user: dict = Depends(auth.get_current_user),
    db: sessionmaker = Depends(get_db)
):
    auth.require_admin(current_user)
    return crud.create_contact(db, contact)

@app.get("/api/contacts/{contact_id}", response_model=schemas.ContactResponse)
async def get_contact(contact_id: int, current_user: dict = Depends(auth.get_current_user), db: sessionmaker = Depends(get_db)):
    contact = crud.get_contact(db, contact_id)
    if not contact:
        raise HTTPException(status_code=404, detail="联系人不存在")
    return contact

@app.put("/api/contacts/{contact_id}", response_model=schemas.ContactResponse)
async def update_contact(
    contact_id: int,
    contact: schemas.ContactUpdate,
    reason: Optional[str] = None,
    current_user: dict = Depends(auth.get_current_user),
    db: sessionmaker = Depends(get_db)
):
    auth.require_admin(current_user)
    result = crud.update_contact(db, contact_id, contact.model_dump(exclude_unset=True), current_user.get("id"), reason)
    if not result:
        raise HTTPException(status_code=404, detail="联系人不存在")
    return result

@app.delete("/api/contacts/{contact_id}", status_code=204)
async def delete_contact(
    contact_id: int,
    reason: Optional[str] = None,
    current_user: dict = Depends(auth.get_current_user),
    db: sessionmaker = Depends(get_db)
):
    auth.require_admin(current_user)
    if not crud.delete_contact(db, contact_id, current_user.get("id"), reason):
        raise HTTPException(status_code=404, detail="联系人不存在")

# ==================== Change Logs ====================
@app.get("/api/logs", response_model=List[schemas.ChangeLogResponse])
async def get_logs(
    table_name: Optional[str] = None,
    record_id: Optional[int] = None,
    days: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    current_user: dict = Depends(auth.get_current_user),
    db: sessionmaker = Depends(get_db)
):
    if table_name or record_id:
        auth.require_admin(current_user)
    return crud.get_change_logs(db, table_name, record_id, current_user.get("id"), days, skip, limit)

@app.get("/api/logs/suppliers/{supplier_id}", response_model=List[schemas.ChangeLogResponse])
async def get_supplier_logs(supplier_id: int, current_user: dict = Depends(auth.get_current_user), db: sessionmaker = Depends(get_db)):
    return crud.get_change_logs(db, "suppliers", supplier_id, None, None, 0, 100)

@app.get("/api/logs/contacts/{contact_id}", response_model=List[schemas.ChangeLogResponse])
async def get_contact_logs(contact_id: int, current_user: dict = Depends(auth.get_current_user), db: sessionmaker = Depends(get_db)):
    return crud.get_change_logs(db, "contacts", contact_id, None, None, 0, 100)

# ==================== Export ====================
@app.get("/api/export/suppliers")
async def export_suppliers(
    format: str = "csv",
    current_user: dict = Depends(auth.get_current_user),
    db: sessionmaker = Depends(get_db)
):
    suppliers = crud.get_suppliers(db)
    csv_data = crud.export_suppliers_to_csv(suppliers)
    return StreamingResponse(
        iter([csv_data]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=suppliers.csv"}
    )

@app.get("/api/export/contacts")
async def export_contacts(
    format: str = "csv",
    current_user: dict = Depends(auth.get_current_user),
    db: sessionmaker = Depends(get_db)
):
    contacts = crud.get_contacts(db)
    csv_data = crud.export_contacts_to_csv(contacts)
    return StreamingResponse(
        iter([csv_data]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=contacts.csv"}
    )

# ==================== Health ====================
@app.get("/health")
async def health():
    return {"status": "healthy", "version": "1.0.0-phase1"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
