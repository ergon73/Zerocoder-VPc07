import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime, timedelta
from postgres_driver import PostgresDriver
from backend import Backend

class BookingGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Система бронирования столиков")
        self.root.geometry("800x600")
        
        # Инициализация бэкенда
        try:
            self.driver = PostgresDriver()
            self.backend = Backend(self.driver)
            self.backend.create_tables()
        except Exception as e:
            messagebox.showerror("Ошибка подключения", f"Не удалось подключиться к базе данных: {e}")
            self.root.destroy()
            return
        
        # Создание вкладок
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Вкладки
        self.create_users_tab()
        self.create_tables_tab()
        self.create_bookings_tab()
        
        # Обновляем данные при запуске
        self.refresh_all_data()
    
    def create_users_tab(self):
        """Создает вкладку для управления пользователями"""
        users_frame = ttk.Frame(self.notebook)
        self.notebook.add(users_frame, text="Пользователи")
        
        # Кнопки управления
        buttons_frame = ttk.Frame(users_frame)
        buttons_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Button(buttons_frame, text="Добавить пользователя", 
                  command=self.add_user).pack(side='left', padx=5)
        ttk.Button(buttons_frame, text="Обновить", 
                  command=self.refresh_users).pack(side='left', padx=5)
        
        # Таблица пользователей
        columns = ('ID', 'Имя', 'Телефон')
        self.users_tree = ttk.Treeview(users_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.users_tree.heading(col, text=col)
            self.users_tree.column(col, width=150)
        
        # Скроллбар для таблицы
        users_scrollbar = ttk.Scrollbar(users_frame, orient='vertical', command=self.users_tree.yview)
        self.users_tree.configure(yscrollcommand=users_scrollbar.set)
        
        self.users_tree.pack(side='left', fill='both', expand=True, padx=(10, 0), pady=10)
        users_scrollbar.pack(side='right', fill='y', pady=10)
        
        # Привязка событий
        self.users_tree.bind('<Double-1>', self.edit_user)
    
    def create_tables_tab(self):
        """Создает вкладку для управления столиками"""
        tables_frame = ttk.Frame(self.notebook)
        self.notebook.add(tables_frame, text="Столики")
        
        # Кнопки управления
        buttons_frame = ttk.Frame(tables_frame)
        buttons_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Button(buttons_frame, text="Добавить столик", 
                  command=self.add_table).pack(side='left', padx=5)
        ttk.Button(buttons_frame, text="Обновить", 
                  command=self.refresh_tables).pack(side='left', padx=5)
        
        # Таблица столиков
        columns = ('ID', 'Номер', 'Вместимость')
        self.tables_tree = ttk.Treeview(tables_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.tables_tree.heading(col, text=col)
            self.tables_tree.column(col, width=150)
        
        # Скроллбар для таблицы
        tables_scrollbar = ttk.Scrollbar(tables_frame, orient='vertical', command=self.tables_tree.yview)
        self.tables_tree.configure(yscrollcommand=tables_scrollbar.set)
        
        self.tables_tree.pack(side='left', fill='both', expand=True, padx=(10, 0), pady=10)
        tables_scrollbar.pack(side='right', fill='y', pady=10)
        
        # Привязка событий
        self.tables_tree.bind('<Double-1>', self.edit_table)
    
    def create_bookings_tab(self):
        """Создает вкладку для управления бронированиями"""
        bookings_frame = ttk.Frame(self.notebook)
        self.notebook.add(bookings_frame, text="Бронирования")
        
        # Кнопки управления
        buttons_frame = ttk.Frame(bookings_frame)
        buttons_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Button(buttons_frame, text="Создать бронирование", 
                  command=self.create_booking).pack(side='left', padx=5)
        ttk.Button(buttons_frame, text="Изменить бронирование", 
                  command=self.edit_booking_manual).pack(side='left', padx=5)
        ttk.Button(buttons_frame, text="Проверить доступность", 
                  command=self.check_availability).pack(side='left', padx=5)
        ttk.Button(buttons_frame, text="Удалить бронирование", 
                  command=self.delete_booking).pack(side='left', padx=5)
        ttk.Button(buttons_frame, text="Обновить", 
                  command=self.refresh_bookings).pack(side='left', padx=5)
        
        # Таблица бронирований
        columns = ('ID', 'Столик', 'Пользователь', 'Начало', 'Конец')
        self.bookings_tree = ttk.Treeview(bookings_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.bookings_tree.heading(col, text=col)
            self.bookings_tree.column(col, width=120)
        
        # Скроллбар для таблицы
        bookings_scrollbar = ttk.Scrollbar(bookings_frame, orient='vertical', command=self.bookings_tree.yview)
        self.bookings_tree.configure(yscrollcommand=bookings_scrollbar.set)
        
        self.bookings_tree.pack(side='left', fill='both', expand=True, padx=(10, 0), pady=10)
        bookings_scrollbar.pack(side='right', fill='y', pady=10)
        
        # Привязка событий
        self.bookings_tree.bind('<Double-1>', self.edit_booking)
    
    def refresh_all_data(self):
        """Обновляет все данные во всех вкладках"""
        self.refresh_users()
        self.refresh_tables()
        self.refresh_bookings()
    
    def refresh_users(self):
        """Обновляет список пользователей"""
        try:
            print("Обновляем список пользователей...")
            # Очищаем таблицу
            for item in self.users_tree.get_children():
                self.users_tree.delete(item)
            
            # Загружаем данные
            with self.driver.get_session() as session:
                users = self.backend.get_all_users(session)
                print(f"Загружено пользователей: {len(users)}")
                for user in users:
                    self.users_tree.insert('', 'end', values=(user.id, user.name, user.phone))
        except Exception as e:
            print(f"Ошибка при обновлении пользователей: {e}")
            messagebox.showerror("Ошибка", f"Не удалось загрузить пользователей: {e}")
    
    def refresh_tables(self):
        """Обновляет список столиков"""
        try:
            print("Обновляем список столиков...")
            # Очищаем таблицу
            for item in self.tables_tree.get_children():
                self.tables_tree.delete(item)
            
            # Загружаем данные
            with self.driver.get_session() as session:
                tables = self.backend.get_all_tables(session)
                print(f"Загружено столиков: {len(tables)}")
                for table in tables:
                    self.tables_tree.insert('', 'end', values=(table.id, table.number, table.capacity))
        except Exception as e:
            print(f"Ошибка при обновлении столиков: {e}")
            messagebox.showerror("Ошибка", f"Не удалось загрузить столики: {e}")
    
    def refresh_bookings(self):
        """Обновляет список бронирований"""
        try:
            # Очищаем таблицу
            for item in self.bookings_tree.get_children():
                self.bookings_tree.delete(item)
            
            # Загружаем данные
            with self.driver.get_session() as session:
                bookings = self.backend.get_all_bookings(session)
                for booking in bookings:
                    start_str = booking.start_time.strftime('%Y-%m-%d %H:%M')
                    end_str = booking.end_time.strftime('%Y-%m-%d %H:%M')
                    self.bookings_tree.insert('', 'end', values=(
                        booking.id, booking.table_id, booking.user_id, start_str, end_str
                    ))
        except Exception as e:
            print(f"Ошибка при обновлении бронирований: {e}")
            messagebox.showerror("Ошибка", f"Не удалось загрузить бронирования: {e}")
    
    def add_user(self):
        """Добавляет нового пользователя"""
        dialog = UserDialog(self.root, "Добавить пользователя")
        self.root.wait_window(dialog.dialog)  # Ждем закрытия диалога
        print(f"Диалог завершен, результат: {dialog.result}")
        if dialog.result:
            name, phone = dialog.result
            print(f"Создаем пользователя: {name}, {phone}")
            try:
                result = self.backend.create_user(name, phone)
                print(f"Результат создания пользователя: {result}")
                if result:
                    messagebox.showinfo("Успех", f"Пользователь '{name}' добавлен")
                    print("Обновляем список пользователей...")
                    self.refresh_users()
                else:
                    messagebox.showerror("Ошибка", "Не удалось добавить пользователя")
            except Exception as e:
                print(f"Исключение при создании пользователя: {e}")
                messagebox.showerror("Ошибка", f"Ошибка при добавлении пользователя: {e}")
        else:
            print("Диалог отменен или пустой результат")
    
    def add_table(self):
        """Добавляет новый столик"""
        dialog = TableDialog(self.root, "Добавить столик")
        self.root.wait_window(dialog.dialog)  # Ждем закрытия диалога
        print(f"Диалог завершен, результат: {dialog.result}")
        if dialog.result:
            number, capacity = dialog.result
            print(f"Создаем столик: {number}, {capacity}")
            try:
                result = self.backend.create_table(number, capacity)
                print(f"Результат создания столика: {result}")
                if result:
                    messagebox.showinfo("Успех", f"Столик №{number} добавлен")
                    print("Обновляем список столиков...")
                    self.refresh_tables()
                else:
                    messagebox.showerror("Ошибка", "Не удалось добавить столик")
            except Exception as e:
                print(f"Исключение при создании столика: {e}")
                messagebox.showerror("Ошибка", f"Ошибка при добавлении столика: {e}")
        else:
            print("Диалог отменен или пустой результат")
    
    def create_booking(self):
        """Создает новое бронирование"""
        dialog = BookingDialog(self.root, "Создать бронирование", self.backend)
        self.root.wait_window(dialog.dialog)  # Ждем закрытия диалога
        print(f"Диалог бронирования завершен, результат: {dialog.result}")
        if dialog.result:
            table_id, user_id, start_time, end_time = dialog.result
            print(f"Создаем бронирование: столик={table_id}, пользователь={user_id}, время={start_time}-{end_time}")
            try:
                result = self.backend.create_booking(table_id, user_id, start_time, end_time)
                print(f"Результат создания бронирования: {result}")
                if result:
                    messagebox.showinfo("Успех", "Бронирование создано")
                    print("Обновляем список бронирований...")
                    self.refresh_bookings()
                else:
                    messagebox.showerror("Ошибка", "Не удалось создать бронирование")
            except Exception as e:
                print(f"Исключение при создании бронирования: {e}")
                messagebox.showerror("Ошибка", f"Ошибка при создании бронирования: {e}")
        else:
            print("Диалог бронирования отменен или пустой результат")
    
    def check_availability(self):
        """Проверяет доступность столика"""
        dialog = AvailabilityDialog(self.root, "Проверить доступность", self.backend)
        self.root.wait_window(dialog.dialog)  # Ждем закрытия диалога
        print(f"Диалог проверки завершен, результат: {dialog.result}")
        if dialog.result:
            table_id, start_time, end_time, is_available = dialog.result
            if is_available:
                messagebox.showinfo("Результат", f"✅ Столик {table_id} свободен в это время")
            else:
                messagebox.showwarning("Результат", f"❌ Столик {table_id} занят в это время")
        else:
            print("Диалог проверки отменен")
    
    def edit_user(self, event):
        """Редактирует пользователя"""
        item = self.users_tree.selection()[0]
        user_id, name, phone = self.users_tree.item(item, 'values')
        
        new_name = simpledialog.askstring("Редактировать", f"Новое имя для {name}:", initialvalue=name)
        if new_name and new_name != name:
            if self.backend.update_user(int(user_id), new_name):
                messagebox.showinfo("Успех", "Пользователь обновлен")
                self.refresh_users()
            else:
                messagebox.showerror("Ошибка", "Не удалось обновить пользователя")
    
    def edit_table(self, event):
        """Редактирует столик"""
        item = self.tables_tree.selection()[0]
        table_id, number, capacity = self.tables_tree.item(item, 'values')
        
        new_capacity = simpledialog.askinteger("Редактировать", 
                                             f"Новая вместимость для столика №{number}:", 
                                             initialvalue=int(capacity))
        if new_capacity and new_capacity != int(capacity):
            if self.backend.update_table(int(table_id), new_capacity):
                messagebox.showinfo("Успех", "Столик обновлен")
                self.refresh_tables()
            else:
                messagebox.showerror("Ошибка", "Не удалось обновить столик")
    
    def edit_booking(self, event):
        """Редактирует бронирование"""
        try:
            item = self.bookings_tree.selection()[0]
            booking_id, table_id, user_id, start_str, end_str = self.bookings_tree.item(item, 'values')
            
            print(f"Редактируем бронирование ID {booking_id}: {start_str} - {end_str}")
            
            # Вычисляем длительность из времени начала и окончания
            start_time = datetime.strptime(start_str, "%Y-%m-%d %H:%M")
            end_time = datetime.strptime(end_str, "%Y-%m-%d %H:%M")
            duration_minutes = int((end_time - start_time).total_seconds() / 60)
            
            print(f"Длительность: {duration_minutes} минут")
            
            dialog = BookingDialog(self.root, "Изменить бронирование", self.backend, 
                                  initial_start=start_str, initial_duration=duration_minutes,
                                  initial_table_id=int(table_id), initial_user_id=int(user_id))
            self.root.wait_window(dialog.dialog)  # Ждем закрытия диалога
            
            print(f"Диалог редактирования завершен, результат: {dialog.result}")
            if dialog.result:
                new_table_id, _, new_start_time, new_end_time = dialog.result
                print(f"Обновляем бронирование: столик={new_table_id}, время={new_start_time}-{new_end_time}")
                
                # Проверяем доступность столика в новое время (исключая текущее бронирование)
                try:
                    # Получаем все бронирования для этого столика
                    with self.driver.get_session() as session:
                        all_bookings = self.backend.get_all_bookings(session)
                        table_bookings = [b for b in all_bookings if b.table_id == new_table_id and b.id != int(booking_id)]
                        
                        # Проверяем пересечения
                        for existing_booking in table_bookings:
                            if (new_start_time < existing_booking.end_time and 
                                new_end_time > existing_booking.start_time):
                                print(f"Конфликт с бронированием ID {existing_booking.id}: {existing_booking.start_time} - {existing_booking.end_time}")
                                messagebox.showerror("Ошибка", 
                                                   f"Время пересекается с существующим бронированием!\n"
                                                   f"Конфликт: {existing_booking.start_time.strftime('%Y-%m-%d %H:%M')} - "
                                                   f"{existing_booking.end_time.strftime('%Y-%m-%d %H:%M')}")
                                return
                    
                    # Если конфликтов нет, обновляем бронирование
                    result = self.backend.update_booking(int(booking_id), new_start_time, new_end_time)
                    print(f"Результат обновления бронирования: {result}")
                    if result:
                        messagebox.showinfo("Успех", "Бронирование обновлено")
                        print("Обновляем список бронирований...")
                        self.refresh_bookings()
                    else:
                        messagebox.showerror("Ошибка", "Не удалось обновить бронирование")
                        
                except Exception as e:
                    print(f"Исключение при обновлении бронирования: {e}")
                    messagebox.showerror("Ошибка", f"Ошибка при обновлении бронирования: {e}")
            else:
                print("Диалог редактирования отменен")
        except Exception as e:
            print(f"Ошибка при редактировании бронирования: {e}")
            messagebox.showerror("Ошибка", f"Ошибка при редактировании: {e}")
    
    def delete_booking(self):
        """Удаляет выбранное бронирование"""
        try:
            selection = self.bookings_tree.selection()
            if not selection:
                messagebox.showwarning("Предупреждение", "Выберите бронирование для удаления")
                return
            
            item = selection[0]
            booking_id, table_id, user_id, start_str, end_str = self.bookings_tree.item(item, 'values')
            
            print(f"Удаляем бронирование ID {booking_id}: {start_str} - {end_str}")
            
            # Подтверждение удаления
            if messagebox.askyesno("Подтверждение", 
                                 f"Вы уверены, что хотите удалить бронирование?\n"
                                 f"Столик: {table_id}, Время: {start_str} - {end_str}"):
                try:
                    result = self.backend.delete_booking(int(booking_id))
                    print(f"Результат удаления бронирования: {result}")
                    if result:
                        messagebox.showinfo("Успех", "Бронирование удалено")
                        print("Обновляем список бронирований...")
                        self.refresh_bookings()
                    else:
                        messagebox.showerror("Ошибка", "Не удалось удалить бронирование")
                except Exception as e:
                    print(f"Исключение при удалении бронирования: {e}")
                    messagebox.showerror("Ошибка", f"Ошибка при удалении бронирования: {e}")
        except Exception as e:
            print(f"Ошибка при удалении бронирования: {e}")
            messagebox.showerror("Ошибка", f"Ошибка при удалении: {e}")
    
    def edit_booking_manual(self):
        """Редактирует выбранное бронирование по кнопке"""
        try:
            selection = self.bookings_tree.selection()
            if not selection:
                messagebox.showwarning("Предупреждение", "Выберите бронирование для редактирования")
                return
            
            item = selection[0]
            booking_id, table_id, user_id, start_str, end_str = self.bookings_tree.item(item, 'values')
            
            print(f"Редактируем бронирование ID {booking_id}: {start_str} - {end_str}")
            
            # Вычисляем длительность из времени начала и окончания
            start_time = datetime.strptime(start_str, "%Y-%m-%d %H:%M")
            end_time = datetime.strptime(end_str, "%Y-%m-%d %H:%M")
            duration_minutes = int((end_time - start_time).total_seconds() / 60)
            
            print(f"Длительность: {duration_minutes} минут")
            
            dialog = BookingDialog(self.root, "Изменить бронирование", self.backend, 
                                  initial_start=start_str, initial_duration=duration_minutes,
                                  initial_table_id=int(table_id), initial_user_id=int(user_id))
            self.root.wait_window(dialog.dialog)  # Ждем закрытия диалога
            
            print(f"Диалог редактирования завершен, результат: {dialog.result}")
            if dialog.result:
                new_table_id, _, new_start_time, new_end_time = dialog.result
                print(f"Обновляем бронирование: столик={new_table_id}, время={new_start_time}-{new_end_time}")
                
                # Проверяем доступность столика в новое время (исключая текущее бронирование)
                try:
                    # Получаем все бронирования для этого столика
                    with self.driver.get_session() as session:
                        all_bookings = self.backend.get_all_bookings(session)
                        table_bookings = [b for b in all_bookings if b.table_id == new_table_id and b.id != int(booking_id)]
                        
                        # Проверяем пересечения
                        for existing_booking in table_bookings:
                            if (new_start_time < existing_booking.end_time and 
                                new_end_time > existing_booking.start_time):
                                print(f"Конфликт с бронированием ID {existing_booking.id}: {existing_booking.start_time} - {existing_booking.end_time}")
                                messagebox.showerror("Ошибка", 
                                                   f"Время пересекается с существующим бронированием!\n"
                                                   f"Конфликт: {existing_booking.start_time.strftime('%Y-%m-%d %H:%M')} - "
                                                   f"{existing_booking.end_time.strftime('%Y-%m-%d %H:%M')}")
                                return
                    
                    # Если конфликтов нет, обновляем бронирование
                    result = self.backend.update_booking(int(booking_id), new_start_time, new_end_time)
                    print(f"Результат обновления бронирования: {result}")
                    if result:
                        messagebox.showinfo("Успех", "Бронирование обновлено")
                        print("Обновляем список бронирований...")
                        self.refresh_bookings()
                    else:
                        messagebox.showerror("Ошибка", "Не удалось обновить бронирование")
                        
                except Exception as e:
                    print(f"Исключение при обновлении бронирования: {e}")
                    messagebox.showerror("Ошибка", f"Ошибка при обновлении бронирования: {e}")
            else:
                print("Диалог редактирования отменен")
        except Exception as e:
            print(f"Ошибка при редактировании бронирования: {e}")
            messagebox.showerror("Ошибка", f"Ошибка при редактировании: {e}")


class UserDialog:
    def __init__(self, parent, title):
        self.result = None
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("300x200")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Поля ввода
        ttk.Label(self.dialog, text="Имя:").pack(pady=5)
        self.name_entry = ttk.Entry(self.dialog, width=30)
        self.name_entry.pack(pady=5)
        
        ttk.Label(self.dialog, text="Телефон:").pack(pady=5)
        self.phone_entry = ttk.Entry(self.dialog, width=30)
        self.phone_entry.pack(pady=5)
        
        # Кнопки
        buttons_frame = ttk.Frame(self.dialog)
        buttons_frame.pack(pady=10)
        
        ttk.Button(buttons_frame, text="OK", command=self.ok_clicked).pack(side='left', padx=5)
        ttk.Button(buttons_frame, text="Отмена", command=self.cancel_clicked).pack(side='left', padx=5)
        
        self.name_entry.focus()
    
    def cancel_clicked(self):
        self.result = None
        self.dialog.destroy()
    
    def ok_clicked(self):
        name = self.name_entry.get().strip()
        phone = self.phone_entry.get().strip()
        
        print(f"Пользователь ввел: имя='{name}', телефон='{phone}'")
        
        if name and phone:
            self.result = (name, phone)
            print(f"Устанавливаем результат: {self.result}")
            self.dialog.destroy()  # Закрываем диалог
        else:
            print("Пустые поля, показываем ошибку")
            messagebox.showerror("Ошибка", "Заполните все поля")


class TableDialog:
    def __init__(self, parent, title):
        self.result = None
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("300x200")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Поля ввода
        ttk.Label(self.dialog, text="Номер столика:").pack(pady=5)
        self.number_entry = ttk.Entry(self.dialog, width=30)
        self.number_entry.pack(pady=5)
        
        ttk.Label(self.dialog, text="Вместимость:").pack(pady=5)
        self.capacity_entry = ttk.Entry(self.dialog, width=30)
        self.capacity_entry.pack(pady=5)
        
        # Кнопки
        buttons_frame = ttk.Frame(self.dialog)
        buttons_frame.pack(pady=10)
        
        ttk.Button(buttons_frame, text="OK", command=self.ok_clicked).pack(side='left', padx=5)
        ttk.Button(buttons_frame, text="Отмена", command=self.cancel_clicked).pack(side='left', padx=5)
        
        self.number_entry.focus()
    
    def cancel_clicked(self):
        self.result = None
        self.dialog.destroy()
    
    def ok_clicked(self):
        try:
            number = int(self.number_entry.get().strip())
            capacity = int(self.capacity_entry.get().strip())
            
            print(f"Пользователь ввел: номер={number}, вместимость={capacity}")
            
            if number > 0 and capacity > 0:
                self.result = (number, capacity)
                print(f"Устанавливаем результат: {self.result}")
                self.dialog.destroy()  # Закрываем диалог
            else:
                print("Отрицательные числа, показываем ошибку")
                messagebox.showerror("Ошибка", "Номер и вместимость должны быть положительными числами")
        except ValueError as e:
            print(f"Ошибка преобразования: {e}")
            messagebox.showerror("Ошибка", "Введите корректные числа")


class BookingDialog:
    def __init__(self, parent, title, backend, initial_start=None, initial_duration=None, 
                 initial_table_id=None, initial_user_id=None):
        self.result = None
        self.backend = backend
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("400x350")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Получаем списки пользователей и столиков
        with backend.driver.get_session() as session:
            users = backend.get_all_users(session)
            tables = backend.get_all_tables(session)
        
        # Поля ввода
        ttk.Label(self.dialog, text="Пользователь:").pack(pady=5)
        self.user_var = tk.StringVar()
        user_combo = ttk.Combobox(self.dialog, textvariable=self.user_var, width=30, state="readonly")
        user_combo['values'] = [f"{u.id} - {u.name}" for u in users]
        user_combo.pack(pady=5)
        
        ttk.Label(self.dialog, text="Столик:").pack(pady=5)
        self.table_var = tk.StringVar()
        table_combo = ttk.Combobox(self.dialog, textvariable=self.table_var, width=30, state="readonly")
        table_combo['values'] = [f"{t.id} - №{t.number} ({t.capacity} мест)" for t in tables]
        table_combo.pack(pady=5)
        
        # Предзаполняем выбранные значения
        if initial_user_id:
            for user in users:
                if user.id == initial_user_id:
                    self.user_var.set(f"{user.id} - {user.name}")
                    break
        
        if initial_table_id:
            for table in tables:
                if table.id == initial_table_id:
                    self.table_var.set(f"{table.id} - №{table.number} ({table.capacity} мест)")
                    break
        
        ttk.Label(self.dialog, text="Время начала (ГГГГ-ММ-ДД ЧЧ:ММ):").pack(pady=5)
        self.start_entry = ttk.Entry(self.dialog, width=30)
        self.start_entry.pack(pady=5)
        if initial_start:
            self.start_entry.insert(0, initial_start)
        
        ttk.Label(self.dialog, text="Длительность (минуты):").pack(pady=5)
        self.duration_entry = ttk.Entry(self.dialog, width=30)
        self.duration_entry.pack(pady=5)
        if initial_duration:
            self.duration_entry.insert(0, str(initial_duration))
        else:
            self.duration_entry.insert(0, "120")  # По умолчанию 2 часа
        
        # Кнопки
        buttons_frame = ttk.Frame(self.dialog)
        buttons_frame.pack(pady=10)
        
        ttk.Button(buttons_frame, text="OK", command=self.ok_clicked).pack(side='left', padx=5)
        ttk.Button(buttons_frame, text="Отмена", command=self.cancel_clicked).pack(side='left', padx=5)
        
        self.start_entry.focus()
    
    def cancel_clicked(self):
        self.result = None
        self.dialog.destroy()
    
    def ok_clicked(self):
        try:
            # Парсим выбранные значения
            user_text = self.user_var.get()
            table_text = self.table_var.get()
            
            print(f"Пользователь выбрал: пользователь='{user_text}', столик='{table_text}'")
            
            if not user_text or not table_text:
                print("Не выбраны пользователь или столик")
                messagebox.showerror("Ошибка", "Выберите пользователя и столик")
                return
            
            user_id = int(user_text.split(' - ')[0])
            table_id = int(table_text.split(' - ')[0])
            
            # Парсим время и длительность
            start_time = datetime.strptime(self.start_entry.get().strip(), "%Y-%m-%d %H:%M")
            duration_minutes = int(self.duration_entry.get().strip())
            end_time = start_time + timedelta(minutes=duration_minutes)
            
            print(f"Время: {start_time} + {duration_minutes} мин = {end_time}")
            
            if duration_minutes <= 0:
                print("Отрицательная длительность")
                messagebox.showerror("Ошибка", "Длительность должна быть положительной")
                return
            
            self.result = (table_id, user_id, start_time, end_time)
            print(f"Устанавливаем результат: {self.result}")
            self.dialog.destroy()
            
        except ValueError as e:
            print(f"Ошибка преобразования: {e}")
            messagebox.showerror("Ошибка", f"Неверный формат данных: {e}")


class AvailabilityDialog:
    def __init__(self, parent, title, backend):
        self.result = None
        self.backend = backend
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("400x300")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Получаем список столиков
        with backend.driver.get_session() as session:
            tables = backend.get_all_tables(session)
        
        # Поля ввода
        ttk.Label(self.dialog, text="Столик:").pack(pady=5)
        self.table_var = tk.StringVar()
        table_combo = ttk.Combobox(self.dialog, textvariable=self.table_var, width=30, state="readonly")
        table_combo['values'] = [f"{t.id} - №{t.number} ({t.capacity} мест)" for t in tables]
        table_combo.pack(pady=5)
        
        ttk.Label(self.dialog, text="Время начала (ГГГГ-ММ-ДД ЧЧ:ММ):").pack(pady=5)
        self.start_entry = ttk.Entry(self.dialog, width=30)
        self.start_entry.pack(pady=5)
        
        ttk.Label(self.dialog, text="Длительность (минуты):").pack(pady=5)
        self.duration_entry = ttk.Entry(self.dialog, width=30)
        self.duration_entry.pack(pady=5)
        self.duration_entry.insert(0, "120")  # По умолчанию 2 часа
        
        # Кнопки
        buttons_frame = ttk.Frame(self.dialog)
        buttons_frame.pack(pady=10)
        
        ttk.Button(buttons_frame, text="Проверить", command=self.check_clicked).pack(side='left', padx=5)
        ttk.Button(buttons_frame, text="Отмена", command=self.dialog.destroy).pack(side='left', padx=5)
        
        self.start_entry.focus()
    
    def check_clicked(self):
        try:
            table_text = self.table_var.get()
            
            print(f"Проверяем доступность столика: '{table_text}'")
            
            if not table_text:
                print("Не выбран столик")
                messagebox.showerror("Ошибка", "Выберите столик")
                return
            
            table_id = int(table_text.split(' - ')[0])
            
            # Парсим время и длительность
            start_time = datetime.strptime(self.start_entry.get().strip(), "%Y-%m-%d %H:%M")
            duration_minutes = int(self.duration_entry.get().strip())
            end_time = start_time + timedelta(minutes=duration_minutes)
            
            print(f"Проверяем время: {start_time} + {duration_minutes} мин = {end_time}")
            
            if duration_minutes <= 0:
                print("Отрицательная длительность")
                messagebox.showerror("Ошибка", "Длительность должна быть положительной")
                return
            
            # Проверяем доступность
            is_available = self.backend.check_table_availability(table_id, start_time, end_time)
            print(f"Результат проверки: {is_available}")
            
            self.result = (table_id, start_time, end_time, is_available)
            self.dialog.destroy()
            
        except ValueError as e:
            print(f"Ошибка преобразования: {e}")
            messagebox.showerror("Ошибка", f"Неверный формат данных: {e}")


def main():
    root = tk.Tk()
    app = BookingGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
