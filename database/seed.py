from database import create_users_table, create_user


create_users_table()

create_user(
    username="admin",
    password="Admin@123",
    role="Admin",
    phone="9999999999"
)