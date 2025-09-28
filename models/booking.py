from sqlalchemy import Column, Integer, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from .base import Base

class Booking(Base):
    __tablename__ = 'bookings'
    id = Column(Integer, primary_key=True)
    table_id = Column(Integer, ForeignKey('tables.id'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)

    table = relationship("Table", back_populates="bookings")
    user = relationship("User", back_populates="bookings")

    def __repr__(self):
        return f"Booking(id={self.id}, table_id={self.table_id}, user_id={self.user_id})"