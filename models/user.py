from sqlalchemy import Column, Integer, String, Text
from sqlalchemy.orm import relationship
from .base import Base

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    phone = Column(Text, unique=True)

    bookings = relationship("Booking", back_populates="user")

    def __repr__(self):
        return f"User(id={self.id}, name='{self.name}')"