from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from models import Base, User, Table, Booking

class Backend:
    def __init__(self, driver):
        self.driver = driver
        self.engine = driver.engine

    def create_tables(self):
        Base.metadata.create_all(self.engine)
        print("Таблицы успешно созданы (если их не было).")

    # --- CRUD для User ---
    # ... (методы create_user, get_all_users, update_user, delete_user без изменений) ...
    def create_user(self, name, phone):
        with self.driver.get_session() as session:
            try:
                new_user = User(name=name, phone=phone)
                session.add(new_user)
                session.commit()
                print(f"Пользователь '{name}' создан с ID: {new_user.id}")
                return True
            except IntegrityError as e:
                session.rollback()
                print(f"Ошибка: Пользователь с телефоном {phone} уже существует. {e}")
                return False
            except Exception as e:
                session.rollback()
                print(f"Ошибка при создании пользователя: {e}")
                return False

    def get_all_users(self, session: Session):
        users = session.query(User).order_by(User.id).all()
        print(f"Найдено пользователей: {len(users)}")
        return users
        
    def update_user(self, user_id, new_name):
        with self.driver.get_session() as session:
            user = session.get(User, user_id)
            if user:
                user.name = new_name
                session.commit()
                print(f"Имя пользователя с ID {user_id} обновлено на '{new_name}'.")
                return True
            return False

    def delete_user(self, user_id):
        with self.driver.get_session() as session:
            user = session.get(User, user_id)
            if user:
                session.delete(user)
                session.commit()
                print(f"Пользователь с ID {user_id} и все его бронирования удалены.")
                return True
            return False

    # --- CRUD для Table ---
    # ... (методы create_table, get_all_tables, update_table, delete_table без изменений) ...
    def create_table(self, number, capacity):
        with self.driver.get_session() as session:
            try:
                new_table = Table(number=number, capacity=capacity)
                session.add(new_table)
                session.commit()
                print(f"Столик №{number} создан с ID: {new_table.id}")
                return True
            except IntegrityError as e:
                session.rollback()
                print(f"Ошибка: Столик с номером {number} уже существует. {e}")
                return False
            except Exception as e:
                session.rollback()
                print(f"Ошибка при создании столика: {e}")
                return False

    def get_all_tables(self, session: Session):
        tables = session.query(Table).order_by(Table.number).all()
        print(f"Найдено столиков: {len(tables)}")
        return tables

    def update_table(self, table_id, new_capacity):
        with self.driver.get_session() as session:
            table = session.get(Table, table_id)
            if table:
                table.capacity = new_capacity
                session.commit()
                print(f"Вместимость столика ID {table_id} обновлена на {new_capacity}.")
                return True
            return False

    def delete_table(self, table_id):
        with self.driver.get_session() as session:
            table = session.get(Table, table_id)
            if table:
                session.delete(table)
                session.commit()
                print(f"Столик с ID {table_id} и его бронирования удалены.")
                return True
            return False

    # --- CRUD для Booking ---
    # ... (методы create_booking, get_all_bookings, delete_booking без изменений) ...
    def create_booking(self, table_id, user_id, start_time, end_time):
        if not self.check_table_availability(table_id, start_time, end_time):
            print(f"❌ Ошибка: Столик {table_id} уже занят в это время.")
            return False
        with self.driver.get_session() as session:
            new_booking = Booking(table_id=table_id, user_id=user_id, start_time=start_time, end_time=end_time)
            session.add(new_booking)
            session.commit()
            print(f"✅ Бронирование для столика ID {table_id} успешно создано.")
            return True
    
    def get_all_bookings(self, session: Session):
        return session.query(Booking).order_by(Booking.start_time).all()

    def update_booking(self, booking_id, new_start_time, new_end_time):
        with self.driver.get_session() as session:
            booking = session.get(Booking, booking_id)
            if not booking:
                print(f"Ошибка: Бронирование с ID {booking_id} не найдено.")
                return False

            # Проверяем доступность нового времени, ИСКЛЮЧАЯ ТЕКУЩУЮ БРОНЬ
            is_available = self.check_table_availability(
                booking.table_id, new_start_time, new_end_time, booking_id_to_exclude=booking_id
            )

            if not is_available:
                print(f"❌ Ошибка: Новое время для столика {booking.table_id} занято.")
                return False
            
            booking.start_time = new_start_time
            booking.end_time = new_end_time
            session.commit()
            print(f"✅ Бронирование ID {booking_id} успешно обновлено.")
            return True

    def delete_booking(self, booking_id):
        with self.driver.get_session() as session:
            booking = session.get(Booking, booking_id)
            if booking:
                session.delete(booking)
                session.commit()
                print(f"Бронирование с ID {booking_id} отменено.")
                return True
            return False

    # --- Проверка доступности ---
    def check_table_availability(self, table_id, start_time, end_time, booking_id_to_exclude=None):
        with self.driver.get_session() as session:
            query = session.query(Booking).filter(
                Booking.table_id == table_id,
                Booking.start_time < end_time,
                Booking.end_time > start_time
            )
            if booking_id_to_exclude:
                query = query.filter(Booking.id != booking_id_to_exclude)
            
            return query.count() == 0