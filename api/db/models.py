import datetime
import enum
from typing import List, Optional

from sqlalchemy import String, BigInteger, ForeignKey, Boolean, Integer, Enum, DateTime, func
from sqlalchemy.orm import declarative_base, Mapped, mapped_column, relationship

Base = declarative_base()

# Роли пользователей
class UserRole(str, enum.Enum):
    STUDENT = "STUDENT"
    TEACHER = "TEACHER"
    STAFF = "STAFF"
    ADMIN = "ADMIN"

# Статусы заказов печати
class PrintStatus(str, enum.Enum):
    QUEUED = "QUEUED"
    PRINTING = "PRINTING"
    DONE = "DONE"
    REJECTED = "REJECTED"

# Статусы выдачи справок
class CertificateStatus(str, enum.Enum):
    SUBMITTED = "SUBMITTED"
    PROCESSING = "PROCESSING"
    READY = "READY"
    REJECTED = "REJECTED"


# Группы студентов (справочник)
class Group(Base):
    __tablename__ = "groups"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(7), unique=True, nullable=False)

    users: Mapped[List["User"]] = relationship(back_populates="group")


# Пользователи системы (студенты, преподаватели, сотрудники, админы)
class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    last_name: Mapped[str] = mapped_column(String(255), nullable=False)
    first_name: Mapped[str] = mapped_column(String(255), nullable=False)
    middle_name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    phone_number: Mapped[str] = mapped_column(String(15), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    group_id: Mapped[Optional[int]] = mapped_column(BigInteger, ForeignKey("groups.id"), nullable=True)
    position: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), nullable=False)

    group: Mapped[Optional["Group"]] = relationship(back_populates="users")
    print_requests: Mapped[List["PrintRequest"]] = relationship(back_populates="user")
    certificate_requests: Mapped[List["CertificateRequest"]] = relationship(back_populates="user")


# Справочник типов справок
class CertificateType(Base):
    __tablename__ = "certificate_types"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    processing_days: Mapped[int] = mapped_column(Integer, nullable=False)
    processing_text: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    certificate_requests: Mapped[List["CertificateRequest"]] = relationship(back_populates="type")


# Заявки на печать документов
class PrintRequest(Base):
    __tablename__ = "print_requests"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False)
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_uri: Mapped[str] = mapped_column(String(255), nullable=False)
    is_color: Mapped[bool] = mapped_column(Boolean, default=False)
    is_duplex: Mapped[bool] = mapped_column(Boolean, default=False)
    copies: Mapped[int] = mapped_column(Integer, default=1)
    comment: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    status: Mapped[PrintStatus] = mapped_column(Enum(PrintStatus), default=PrintStatus.QUEUED)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, server_default=func.now())

    user: Mapped["User"] = relationship(back_populates="print_requests")


# Заявки на получение справок
class CertificateRequest(Base):
    __tablename__ = "certificate_requests"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False)
    type_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("certificate_types.id"), nullable=False)
    comment: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    status: Mapped[CertificateStatus] = mapped_column(Enum(CertificateStatus), default=CertificateStatus.SUBMITTED)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime, onupdate=func.now(), nullable=True)

    user: Mapped["User"] = relationship(back_populates="certificate_requests")
    type: Mapped["CertificateType"] = relationship(back_populates="certificate_requests")