from datetime import datetime, timedelta
from postgres_driver import PostgresDriver
from backend import Backend

# CLI printing helpers

def print_users(users):
    print("\n--- Users ---")
    if not users:
        print("No users found.")
    for user in users:
        print(f"ID: {user.id}, name: {user.name}, phone: {user.phone}")

def print_tables(tables):
    print("\n--- Tables ---")
    if not tables:
        print("No tables found.")
    for table in tables:
        print(f"ID: {table.id}, number: {table.number}, capacity: {table.capacity}")

def print_bookings(bookings):
    print("\n--- Bookings ---")
    if not bookings:
        print("No active bookings.")
    for booking in bookings:
        print(
            f"ID: {booking.id}, table ID: {booking.table_id}, user ID: {booking.user_id}, "
            f"from {booking.start_time.strftime('%Y-%m-%d %H:%M')} to {booking.end_time.strftime('%Y-%m-%d %H:%M')}"
        )

def handle_user_menu(backend):
    """Handle all user related actions."""
    while True:
        print("\n--- User Management ---")
        print("1. Show all users")
        print("2. Create a user")
        print("3. Rename a user")
        print("4. Delete a user")
        print("0. Back to main menu")
        choice = input("Choose an option: ")
        if choice == '1':
            with backend.driver.get_session() as session:
                print_users(backend.get_all_users(session))
        elif choice == '2':
            name = input("Enter name: ")
            phone = input("Enter phone: ")
            backend.create_user(name, phone)
        elif choice == '3':
            user_id = int(input("Enter user ID to rename: "))
            new_name = input("Enter new name: ")
            if not backend.update_user(user_id, new_name):
                print("Failed to update user (not found?).")
        elif choice == '4':
            user_id = int(input("Enter user ID to delete: "))
            if not backend.delete_user(user_id):
                print("Failed to delete user (not found?).")
        elif choice == '0':
            break
        else:
            print("Unknown option.")

def handle_table_menu(backend):
    """Handle all table related actions."""
    while True:
        print("\n--- Table Management ---")
        print("1. Show all tables")
        print("2. Create a table")
        print("3. Update table capacity")
        print("4. Delete a table")
        print("0. Back to main menu")
        choice = input("Choose an option: ")
        if choice == '1':
            with backend.driver.get_session() as session:
                print_tables(backend.get_all_tables(session))
        elif choice == '2':
            number = int(input("Enter table number: "))
            capacity = int(input("Enter capacity: "))
            backend.create_table(number, capacity)
        elif choice == '3':
            table_id = int(input("Enter table ID to update: "))
            new_capacity = int(input("Enter new capacity: "))
            if not backend.update_table(table_id, new_capacity):
                print("Failed to update table (not found?).")
        elif choice == '4':
            table_id = int(input("Enter table ID to delete: "))
            if not backend.delete_table(table_id):
                print("Failed to delete table (not found?).")
        elif choice == '0':
            break
        else:
            print("Unknown option.")

def handle_booking_menu(backend):
    """Handle all booking related actions."""
    while True:
        print("\n--- Booking Management ---")
        print("1. Show all bookings")
        print("2. Create a booking")
        print("3. Check table availability")
        print("4. Delete a booking")
        print("5. Update booking time")
        print("0. Back to main menu")
        choice = input("Choose an option: ")

        if choice == '1':
            with backend.driver.get_session() as session:
                print_bookings(backend.get_all_bookings(session))
        elif choice == '2':
            user_id = int(input("Enter user ID: "))
            table_id = int(input("Enter table ID: "))
            start_str = input("Enter start time (YYYY-MM-DD HH:MM): ")
            duration_min = int(input("Enter duration in minutes: "))
            start_time = datetime.strptime(start_str, "%Y-%m-%d %H:%M")
            end_time = start_time + timedelta(minutes=duration_min)
            backend.create_booking(table_id, user_id, start_time, end_time)
        elif choice == '3':
            table_id = int(input("Enter table ID to check: "))
            start_str = input("Enter start time (YYYY-MM-DD HH:MM): ")
            duration_min = int(input("Enter duration in minutes: "))
            check_start = datetime.strptime(start_str, "%Y-%m-%d %H:%M")
            check_end = check_start + timedelta(minutes=duration_min)
            if backend.check_table_availability(table_id, check_start, check_end):
                print(f"Table {table_id} is available in that window.")
            else:
                print(f"Table {table_id} is occupied in that window.")
        elif choice == '4':
            booking_id = int(input("Enter booking ID to delete: "))
            if not backend.delete_booking(booking_id):
                print("Failed to delete booking (not found?).")
        elif choice == '5':
            booking_id = int(input("Enter booking ID to update: "))
            new_start_str = input("Enter new start time (YYYY-MM-DD HH:MM): ")
            new_duration_min = int(input("Enter new duration in minutes: "))
            new_start_time = datetime.strptime(new_start_str, "%Y-%m-%d %H:%M")
            new_end_time = new_start_time + timedelta(minutes=new_duration_min)
            backend.update_booking(booking_id, new_start_time, new_end_time)
        elif choice == '0':
            break
        else:
            print("Unknown option.")

def main():
    """Program entry point."""
    driver = PostgresDriver()
    backend = Backend(driver)
    backend.create_tables()
    while True:
        print("\n======= Main Menu =======")
        print("1. Manage users")
        print("2. Manage tables")
        print("3. Manage bookings")
        print("0. Exit")
        choice = input("Choose an option: ")
        try:
            if choice == '1':
                handle_user_menu(backend)
            elif choice == '2':
                handle_table_menu(backend)
            elif choice == '3':
                handle_booking_menu(backend)
            elif choice == '0':
                print("Goodbye.")
                break
            else:
                print("Unknown option.")
        except ValueError:
            print("Invalid number. Please ensure IDs and durations are numeric.")
        except Exception as exc:
            print(f"Unexpected error: {exc}")

if __name__ == "__main__":
    main()
