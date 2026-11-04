import datetime
import enum
from typing import List, Optional
from sqlalchemy import String, BigInteger, ForeignKey, Boolean, Integer, Enum, DateTime, func, Numeric
from sqlalchemy.orm import declarative_base, Mapped, mapped_column, relationship

Base = declarative_base()


# Роли пользователей
class UserRole(str, enum.Enum):
    USER = "user"
    ADMIN = "admin"

# Статусы заявки
class PrintStatus(str, enum.Enum):
    PROCESSING = "processing"
    PRINTING = "printing"
    DONE = "done"



# Таблица пользователей
class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    last_name: Mapped[str] = mapped_column(String(255), nullable=False)
    first_name: Mapped[str] = mapped_column(String(255), nullable=False)
    middle_name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    phone_number: Mapped[str] = mapped_column(String(15), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, values_callable=lambda x: [e.value for e in x]),
        default=UserRole.USER
    )


    print_requests: Mapped[List["PrintRequest"]] = relationship(back_populates="user")


class PrintRequest(Base):
    __tablename__ = "print_requests"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False)

    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_uri: Mapped[str] = mapped_column(String(255), nullable=False)

    is_color: Mapped[bool] = mapped_column(Boolean, default=False)
    is_duplex: Mapped[bool] = mapped_column(Boolean, default=False)
    copies: Mapped[int] = mapped_column(Integer, default=1)

    pages_count: Mapped[int] = mapped_column(Integer, default=1)
    price: Mapped[float] = mapped_column(Numeric(10, 2), default=0.00)

    comment: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)
    status: Mapped[PrintStatus] = mapped_column(
        Enum(PrintStatus, values_callable=lambda x: [e.value for e in x]),
        default=PrintStatus.PROCESSING
    )

    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[Optional[datetime.datetime]] = mapped_column(DateTime, onupdate=func.now(), nullable=True)

    user: Mapped["User"] = relationship(back_populates="print_requests")