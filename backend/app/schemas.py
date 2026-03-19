from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime, date
from app.models import UserRole

# ==================== User Schemas ====================
class UserBase(BaseModel):
    username: str
    role: str = UserRole.USER.value

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    username: Optional[str] = None
    role: Optional[str] = None

class UserResponse(UserBase):
    id: int
    created_at: datetime
    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

# ==================== Supplier Schemas ====================
class SupplierBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    type: str = "软件厂商"  # 软件厂商/硬件供应商/维保服务商/安全审计/其他
    category: Optional[str] = None  # 服务分类
    contract_start: Optional[date] = None
    contract_end: Optional[date] = None
    sla: Optional[str] = None  # 服务级别协议
    remarks: Optional[str] = None
    is_active: bool = True

class SupplierCreate(SupplierBase):
    pass

class SupplierUpdate(BaseModel):
    name: Optional[str] = None
    type: Optional[str] = None
    category: Optional[str] = None
    contract_start: Optional[date] = None
    contract_end: Optional[date] = None
    sla: Optional[str] = None
    remarks: Optional[str] = None
    is_active: Optional[bool] = None

class SupplierResponse(SupplierBase):
    id: int
    created_at: datetime
    updated_at: datetime
    contact_count: Optional[int] = None
    class Config:
        from_attributes = True

# ==================== Contact Schemas ====================
class ContactBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    supplier_id: int = Field(..., gt=0)
    position: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    fixed_phone: Optional[str] = None
    responsible_scope: Optional[str] = None
    is_primary: bool = False
    remarks: Optional[str] = None

class ContactCreate(ContactBase):
    pass

class ContactUpdate(BaseModel):
    name: Optional[str] = None
    position: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    fixed_phone: Optional[str] = None
    responsible_scope: Optional[str] = None
    is_primary: Optional[bool] = None
    remarks: Optional[str] = None

class ContactResponse(ContactBase):
    id: int
    supplier_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    class Config:
        from_attributes = True

class ContactWithSupplier(ContactResponse):
    supplier: Optional[SupplierResponse] = None

# ==================== ChangeLog Schemas ====================
class ChangeLogBase(BaseModel):
    table_name: str
    record_id: int
    change_type: str
    old_value: Optional[str] = None
    new_value: Optional[str] = None
    reason: Optional[str] = None

class ChangeLogResponse(ChangeLogBase):
    id: int
    operator_id: Optional[int] = None
    operator_username: Optional[str] = None
    created_at: datetime
    class Config:
        from_attributes = True
