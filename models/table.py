from sqlalchemy import Column, Integer
from sqlalchemy.orm import relationship
from .base import Base

class Table(Base):
    __tablename__ = 'tables'
    id = Column(Integer, primary_key=True)
    number = Column(Integer, unique=True, nullable=False)
    capacity = Column(Integer, nullable=False)

    bookings = relationship("Booking", back_populates="table")

    def __repr__(self):
        return f"Table(id={self.id}, number={self.number}, capacity={self.capacity})"