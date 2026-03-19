from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from app import models, schemas
from app.auth import get_password_hash
from datetime import datetime
import json

# ==================== User CRUD ====================
def get_user(db: Session, username: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.username == username).first()

def get_user_by_id(db: Session, user_id: int) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_users(db: Session) -> List[models.User]:
    return db.query(models.User).all()

def create_user(db: Session, user: schemas.UserCreate) -> models.User:
    db_user = models.User(
        username=user.username,
        password_hash=get_password_hash(user.password),
        role=user.role
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def update_user(db: Session, user_id: int, user_data: Dict[str, Any]) -> Optional[models.User]:
    db_user = get_user_by_id(db, user_id)
    if db_user:
        for key, value in user_data.items():
            if key != "password" and hasattr(db_user, key):
                setattr(db_user, key, value)
        db.commit()
        db.refresh(db_user)
    return db_user

# ==================== Supplier CRUD ====================
def get_supplier(db: Session, supplier_id: int) -> Optional[models.Supplier]:
    return db.query(models.Supplier).filter(models.Supplier.id == supplier_id).first()

def get_suppliers(
    db: Session, 
    skip: int = 0, 
    limit: int = 100,
    search: Optional[str] = None,
    supplier_type: Optional[str] = None
) -> List[models.Supplier]:
    query = db.query(models.Supplier)
    
    if search:
        query = query.filter(
            db.or_(
                models.Supplier.name.ilike(f"%{search}%"),
                models.Supplier.category.ilike(f"%{search}%"),
                models.Supplier.remarks.ilike(f"%{search}%")
            )
        )
    
    if supplier_type:
        query = query.filter(models.Supplier.type == supplier_type)
    
    return query.offset(skip).limit(limit).all()

def create_supplier(db: Session, supplier: schemas.SupplierCreate) -> models.Supplier:
    db_supplier = models.Supplier(**supplier.model_dump())
    db.add(db_supplier)
    db.commit()
    db.refresh(db_supplier)
    return db_supplier

def update_supplier(
    db: Session, 
    supplier_id: int, 
    supplier_data: Dict[str, Any],
    user_id: int,
    reason: Optional[str] = None
) -> Optional[models.Supplier]:
    db_supplier = get_supplier(db, supplier_id)
    if db_supplier:
        old_data = {
            "name": db_supplier.name,
            "type": db_supplier.type,
            "category": db_supplier.category,
            "contract_start": str(db_supplier.contract_start) if db_supplier.contract_start else None,
            "contract_end": str(db_supplier.contract_end) if db_supplier.contract_end else None,
            "sla": db_supplier.sla,
            "remarks": db_supplier.remarks,
            "is_active": db_supplier.is_active
        }
        
        for key, value in supplier_data.items():
            if value is not None and hasattr(db_supplier, key):
                if getattr(db_supplier, key) != value:
                    log_change(
                        db, 
                        "suppliers", 
                        supplier_id, 
                        key, 
                        str(old_data.get(key)), 
                        str(value), 
                        user_id,
                        reason or "常规更新"
                    )
                setattr(db_supplier, key, value)
        
        db.commit()
        db.refresh(db_supplier)
    return db_supplier

def delete_supplier(db: Session, supplier_id: int, user_id: int, reason: Optional[str] = None) -> bool:
    db_supplier = get_supplier(db, supplier_id)
    if db_supplier:
        log_change(
            db, 
            "suppliers", 
            supplier_id, 
            "_all_", 
            json.dumps({"name": db_supplier.name}), 
            "deleted", 
            user_id,
            reason or "删除供应商"
        )
        db.delete(db_supplier)
        db.commit()
        return True
    return False

# ==================== Contact CRUD ====================
def get_contact(db: Session, contact_id: int) -> Optional[models.Contact]:
    return db.query(models.Contact).options(
        models.Contact.supplier
    ).filter(models.Contact.id == contact_id).first()

def get_contacts(
    db: Session, 
    skip: int = 0, 
    limit: int = 100,
    search: Optional[str] = None,
    supplier_id: Optional[int] = None
) -> List[models.Contact]:
    query = db.query(models.Contact).options(models.Contact.supplier)
    
    if search:
        query = query.filter(
            db.or_(
                models.Contact.name.ilike(f"%{search}%"),
                models.Contact.position.ilike(f"%{search}%"),
                models.Contact.phone.ilike(f"%{search}%"),
                models.Contact.email.ilike(f"%{search}%"),
                models.Contact.responsible_scope.ilike(f"%{search}%")
            )
        )
    
    if supplier_id:
        query = query.filter(models.Contact.supplier_id == supplier_id)
    
    return query.offset(skip).limit(limit).all()

def create_contact(db: Session, contact: schemas.ContactCreate) -> models.Contact:
    db_contact = models.Contact(**contact.model_dump())
    db.add(db_contact)
    db.commit()
    db.refresh(db_contact)
    return db_contact

def update_contact(
    db: Session, 
    contact_id: int, 
    contact_data: Dict[str, Any],
    user_id: int,
    reason: Optional[str] = None
) -> Optional[models.Contact]:
    db_contact = get_contact(db, contact_id)
    if db_contact:
        old_data = {
            "name": db_contact.name,
            "position": db_contact.position,
            "phone": db_contact.phone,
            "email": db_contact.email,
            "fixed_phone": db_contact.fixed_phone,
            "responsible_scope": db_contact.responsible_scope,
            "is_primary": db_contact.is_primary,
            "remarks": db_contact.remarks
        }
        
        for key, value in contact_data.items():
            if key != "supplier_id" and value is not None and hasattr(db_contact, key):
                if getattr(db_contact, key) != value:
                    log_change(
                        db, 
                        "contacts", 
                        contact_id, 
                        key, 
                        str(old_data.get(key)), 
                        str(value), 
                        user_id,
                        reason or "常规更新"
                    )
                setattr(db_contact, key, value)
        
        db.commit()
        db.refresh(db_contact)
    return db_contact

def delete_contact(db: Session, contact_id: int, user_id: int, reason: Optional[str] = None) -> bool:
    db_contact = get_contact(db, contact_id)
    if db_contact:
        log_change(
            db, 
            "contacts", 
            contact_id, 
            "_all_", 
            json.dumps({"name": db_contact.name, "phone": db_contact.phone}), 
            "deleted", 
            user_id,
            reason or "删除联系人"
        )
        db.delete(db_contact)
        db.commit()
        return True
    return False

# ==================== ChangeLog ====================
def get_change_logs(
    db: Session, 
    table_name: Optional[str] = None,
    record_id: Optional[int] = None,
    operator_id: Optional[int] = None,
    days: Optional[int] = None,
    skip: int = 0,
    limit: int = 100
) -> List[models.ChangeLog]:
    query = db.query(models.ChangeLog).join(models.User, models.ChangeLog.operator_id == models.User.id)
    
    if table_name:
        query = query.filter(models.ChangeLog.table_name == table_name)
    if record_id:
        query = query.filter(models.ChangeLog.record_id == record_id)
    if operator_id:
        query = query.filter(models.ChangeLog.operator_id == operator_id)
    if days:
        from datetime import timedelta
        since = datetime.utcnow() - timedelta(days=days)
        query = query.filter(models.ChangeLog.created_at >= since)
    
    return query.order_by(models.ChangeLog.created_at.desc()).offset(skip).limit(limit).all()

def log_change(
    db: Session,
    table_name: str,
    record_id: int,
    field_name: str,
    old_value: str,
    new_value: str,
    user_id: int,
    reason: str = "常规更新"
) -> models.ChangeLog:
    db_log = models.ChangeLog(
        table_name=table_name,
        record_id=record_id,
        change_type="update",
        old_value=f"{field_name}: {old_value}",
        new_value=f"{field_name}: {new_value}",
        operator_id=user_id,
        reason=reason
    )
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    return db_log

# ==================== Export Helper ====================
def export_suppliers_to_csv(suppliers: List[models.Supplier]) -> str:
    import csv
    from io import StringIO
    
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "名称", "类型", "分类", "合同开始", "合同结束", "SLA", "备注", "状态"])
    
    for s in suppliers:
        writer.writerow([
            s.id,
            s.name,
            s.type,
            s.category or "",
            s.contract_start.strftime("%Y-%m-%d") if s.contract_start else "",
            s.contract_end.strftime("%Y-%m-%d") if s.contract_end else "",
            s.sla or "",
            s.remarks or "",
            "在职" if s.is_active else "离职"
        ])
    
    return output.getvalue()

def export_contacts_to_csv(contacts: List[models.Contact]) -> str:
    import csv
    from io import StringIO
    
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "供应商 ID", "姓名", "职务", "手机", "邮箱", "固话", "负责范围", "主要联系人", "备注"])
    
    for c in contacts:
        writer.writerow([
            c.id,
            c.supplier_id,
            c.name,
            c.position or "",
            c.phone or "",
            c.email or "",
            c.fixed_phone or "",
            c.responsible_scope or "",
            "是" if c.is_primary else "否",
            c.remarks or ""
        ])
    
    return output.getvalue()
