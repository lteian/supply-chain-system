from sqlalchemy import Column, Integer, String, Boolean, Text, ForeignKey, Enum, Date
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.sql import func
import enum

Base = declarative_base()

# Enums
class UserRole(str, enum.Enum):
    ADMIN = "admin"
    USER = "user"
    READONLY = "readonly"

class SupplierType(str, enum.Enum):
    SOFTWARE = "软件厂商"
    HARDWARE = "硬件供应商"
    MAINTENANCE = "维保服务商"
    SECURITY_AUDIT = "安全审计"
    OTHER = "其他"

class ChangeAction(str, enum.Enum):
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"

# Tables
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), default=UserRole.USER.value)
    created_at = Column(DateTime, server_default=func.now())
    changes = relationship("ChangeLog", back_populates="operator", foreign_keys="ChangeLog.operator_id")

class Supplier(Base):
    __tablename__ = "suppliers"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    type = Column(String(50), default=SupplierType.SOFTWARE.value)
    category = Column(String(100))  # 服务分类
    contract_start = Column(Date)
    contract_end = Column(Date)
    sla = Column(String(200))  # 服务级别协议
    remarks = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    contacts = relationship("Contact", back_populates="supplier", cascade="all, delete-orphan")
    changes = relationship("ChangeLog", back_populates="supplier_record")

class Contact(Base):
    __tablename__ = "contacts"
    id = Column(Integer, primary_key=True, index=True)
    supplier_id = Column(Integer, ForeignKey("suppliers.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(100), nullable=False)
    position = Column(String(100))
    phone = Column(String(20))
    email = Column(String(100))
    fixed_phone = Column(String(20))
    responsible_scope = Column(Text)  # 负责的系统/硬件
    is_primary = Column(Boolean, default=False)  # 是否主要联系人
    remarks = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    supplier = relationship("Supplier", back_populates="contacts")
    changes = relationship("ChangeLog", back_populates="contact_record")

class ChangeLog(Base):
    __tablename__ = "change_logs"
    id = Column(Integer, primary_key=True, index=True)
    table_name = Column(String(50), nullable=False)  # 'suppliers' or 'contacts'
    record_id = Column(Integer, nullable=False)
    change_type = Column(String(20), nullable=False)  # create/update/delete
    old_value = Column(Text)  # JSON 字符串
    new_value = Column(Text)  # JSON 字符串
    operator_id = Column(Integer, ForeignKey("users.id"))
    reason = Column(Text)  # 变更原因
    created_at = Column(DateTime, server_default=func.now())
    
    operator = relationship("User", back_populates="changes", foreign_keys=[operator_id])
    supplier_record = relationship("Supplier", back_populates="changes", foreign_keys=[record_id])
    contact_record = relationship("Contact", back_populates="changes", foreign_keys=[record_id])

from sqlalchemy import DateTime
