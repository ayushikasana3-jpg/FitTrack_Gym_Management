import customtkinter as ctk
from database.database import get_connection
from datetime import date


def open_analytics_dashboard(parent, role):

    window = ctk.CTkToplevel(parent)
    window.title("FitTrack - Analytics Dashboard")
    window.geometry("1100x700")
    window.grab_set()

    ctk.CTkLabel(
        window,
        text="FITTRACK ANALYTICS",
        font=("Arial", 30, "bold")
    ).pack(pady=(25, 5))

    ctk.CTkLabel(
        window,
        text=f"Logged in as: {role}",
        font=("Arial", 15)
    ).pack(pady=5)

    cards_frame = ctk.CTkFrame(window)
    cards_frame.pack(
        fill="x",
        padx=30,
        pady=30
    )

    # --------------------------------------------------
    # Get statistics
    # --------------------------------------------------

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM members")
    total_members = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM members
        WHERE status = 'active'
    """)
    active_members = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM employees")
    total_employees = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM trainers")
    total_trainers = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM payments
        WHERE status = 'Paid'
    """)
    revenue = cursor.fetchone()[0]

    today = date.today().isoformat()

    cursor.execute("""
        SELECT COUNT(*)
        FROM attendance
        WHERE attendance_date = ?
    """, (today,))

    today_attendance = cursor.fetchone()[0]

    connection.close()

    # --------------------------------------------------
    # Card function
    # --------------------------------------------------

    def create_card(parent, title, value, row, column):

        card = ctk.CTkFrame(
            parent,
            width=220,
            height=130
        )

        card.grid(
            row=row,
            column=column,
            padx=15,
            pady=15
        )

        card.grid_propagate(False)

        ctk.CTkLabel(
            card,
            text=title,
            font=("Arial", 15, "bold")
        ).pack(pady=(20, 5))

        ctk.CTkLabel(
            card,
            text=str(value),
            font=("Arial", 28, "bold")
        ).pack(pady=5)

    # --------------------------------------------------
    # Cards
    # --------------------------------------------------

    create_card(
        cards_frame,
        "Total Members",
        total_members,
        0,
        0
    )

    create_card(
        cards_frame,
        "Active Members",
        active_members,
        0,
        1
    )

    create_card(
        cards_frame,
        "Employees",
        total_employees,
        0,
        2
    )

    create_card(
        cards_frame,
        "Trainers",
        total_trainers,
        1,
        0
    )

    create_card(
        cards_frame,
        "Total Revenue",
        f"₹{revenue:.2f}",
        1,
        1
    )

    create_card(
        cards_frame,
        "Today's Attendance",
        today_attendance,
        1,
        2
    )

    # --------------------------------------------------
    # Summary
    # --------------------------------------------------

    summary = ctk.CTkFrame(window)
    summary.pack(
        fill="both",
        expand=True,
        padx=30,
        pady=20
    )

    ctk.CTkLabel(
        summary,
        text="Business Summary",
        font=("Arial", 22, "bold")
    ).pack(pady=20)

    summary_text = f"""
FITTRACK GYM MANAGEMENT SUMMARY

Total Members       : {total_members}
Active Members      : {active_members}
Employees           : {total_employees}
Trainers            : {total_trainers}
Total Revenue       : ₹{revenue:.2f}
Today's Attendance   : {today_attendance}

Dashboard Date      : {today}
"""

    ctk.CTkLabel(
        summary,
        text=summary_text,
        justify="left",
        font=("Consolas", 15)
    ).pack(pady=20)