import customtkinter as ctk

from modules.attendance import open_attendance_window
from modules.qr_attendance import open_qr_attendance_window
from modules.members import open_members_window
from modules.employee import open_employee_window
from modules.trainer import open_trainer_window
from modules.equipment import open_equipment_window
from modules.payments import open_payments_window
from modules.dashboard import open_analytics_dashboard

from database.database import get_connection, verify_password


# ============================================================
# GLOBAL VARIABLES
# ============================================================

app = None
login_frame = None

username_entry = None
password_entry = None
message_label = None


# ============================================================
# COLORS
# ============================================================

BG_COLOR = "#0B1120"
SIDEBAR_COLOR = "#111827"
CARD_COLOR = "#1F2937"
CARD_HOVER = "#374151"
ACCENT_COLOR = "#2563EB"
SUCCESS_COLOR = "#16A34A"
WARNING_COLOR = "#F59E0B"
DANGER_COLOR = "#DC2626"
TEXT_COLOR = "#F9FAFB"
MUTED_COLOR = "#9CA3AF"


# ============================================================
# BUTTON HELPER
# ============================================================

def create_menu_button(parent, text, command):

    button = ctk.CTkButton(
        parent,
        text=text,
        width=210,
        height=45,
        corner_radius=8,
        fg_color="transparent",
        hover_color=CARD_HOVER,
        text_color=TEXT_COLOR,
        anchor="w",
        font=("Arial", 14),
        command=command
    )

    button.pack(
        padx=15,
        pady=5
    )

    return button


# ============================================================
# DASHBOARD
# ============================================================

def open_dashboard(role):

    global login_frame

    if login_frame is not None:
        login_frame.destroy()

    # Clear existing widgets
    for widget in app.winfo_children():
        widget.destroy()

    # ========================================================
    # MAIN CONTAINER
    # ========================================================

    main_container = ctk.CTkFrame(
        app,
        fg_color=BG_COLOR,
        corner_radius=0
    )

    main_container.pack(
        fill="both",
        expand=True
    )

    # ========================================================
    # SIDEBAR
    # ========================================================

    sidebar = ctk.CTkFrame(
        main_container,
        width=240,
        fg_color=SIDEBAR_COLOR,
        corner_radius=0
    )

    sidebar.pack(
        side="left",
        fill="y"
    )

    sidebar.pack_propagate(False)

    # Logo

    logo = ctk.CTkLabel(
        sidebar,
        text="FITTRACK",
        font=("Arial", 27, "bold"),
        text_color=TEXT_COLOR
    )

    logo.pack(pady=(35, 2))

    logo_subtitle = ctk.CTkLabel(
        sidebar,
        text="GYM MANAGEMENT",
        font=("Arial", 10, "bold"),
        text_color=MUTED_COLOR
    )

    logo_subtitle.pack(pady=(0, 30))

    # Sidebar menu

    create_menu_button(
        sidebar,
        "  🏠   Dashboard",
        lambda: open_dashboard(role)
    )

    create_menu_button(
        sidebar,
        "  👥   Members",
        lambda: open_members_window(app)
    )

    create_menu_button(
        sidebar,
        "  📅   Attendance",
        lambda: open_attendance_window(app)
    )

    create_menu_button(
        sidebar,
        "  📱   QR Attendance",
        lambda: open_qr_attendance_window(app)
    )

    create_menu_button(
        sidebar,
        "  💳   Payments",
        lambda: open_payments_window(app)
    )

    create_menu_button(
        sidebar,
        "  👨‍💼   Employees",
        lambda: open_employee_window(app)
    )

    create_menu_button(
        sidebar,
        "  🏋️   Trainers",
        lambda: open_trainer_window(app)
    )

    create_menu_button(
        sidebar,
        "  ⚙️   Equipment",
        lambda: open_equipment_window(app)
    )

    create_menu_button(
        sidebar,
        "  📊   Analytics",
        lambda: open_analytics_dashboard(app, role)
    )

    # Logout

    logout_button = ctk.CTkButton(
        sidebar,
        text="  🚪   Logout",
        width=210,
        height=45,
        corner_radius=8,
        fg_color=DANGER_COLOR,
        hover_color="#B91C1C",
        text_color="white",
        anchor="w",
        font=("Arial", 14, "bold"),
        command=logout
    )

    logout_button.pack(
        side="bottom",
        padx=15,
        pady=25
    )

    # ========================================================
    # CONTENT AREA
    # ========================================================

    content = ctk.CTkFrame(
        main_container,
        fg_color=BG_COLOR,
        corner_radius=0
    )

    content.pack(
        side="left",
        fill="both",
        expand=True
    )

    # ========================================================
    # TOP BAR
    # ========================================================

    top_bar = ctk.CTkFrame(
        content,
        fg_color="transparent"
    )

    top_bar.pack(
        fill="x",
        padx=35,
        pady=(30, 10)
    )

    welcome = ctk.CTkLabel(
        top_bar,
        text="Welcome back 👋",
        font=("Arial", 28, "bold"),
        text_color=TEXT_COLOR
    )

    welcome.pack(side="left")

    user_info = ctk.CTkLabel(
        top_bar,
        text=f"●  {role.upper()}",
        font=("Arial", 13, "bold"),
        text_color=SUCCESS_COLOR
    )

    user_info.pack(
        side="right",
        padx=10
    )

    # ========================================================
    # DATE / DESCRIPTION
    # ========================================================

    subtitle = ctk.CTkLabel(
        content,
        text="Manage your gym operations from one place.",
        font=("Arial", 14),
        text_color=MUTED_COLOR
    )

    subtitle.pack(
        anchor="w",
        padx=35
    )

    # ========================================================
    # STATISTICS
    # ========================================================

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            "SELECT COUNT(*) FROM members"
        )
        total_members = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM members
            WHERE status = 'active'
        """)
        active_members = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM trainers"
        )
        total_trainers = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM payments
            WHERE status = 'Paid'
        """)
        revenue = cursor.fetchone()[0]

    except Exception:

        total_members = 0
        active_members = 0
        total_trainers = 0
        revenue = 0

    finally:

        connection.close()

    # ========================================================
    # STAT CARDS
    # ========================================================

    stats_frame = ctk.CTkFrame(
        content,
        fg_color="transparent"
    )

    stats_frame.pack(
        fill="x",
        padx=35,
        pady=30
    )

    stats_frame.grid_columnconfigure(
        (0, 1, 2, 3),
        weight=1
    )

    def stat_card(
        column,
        title,
        value,
        icon,
        accent
    ):

        card = ctk.CTkFrame(
            stats_frame,
            fg_color=CARD_COLOR,
            corner_radius=15,
            height=135
        )

        card.grid(
            row=0,
            column=column,
            padx=8,
            sticky="nsew"
        )

        card.grid_propagate(False)

        icon_label = ctk.CTkLabel(
            card,
            text=icon,
            font=("Arial", 25)
        )

        icon_label.pack(
            anchor="w",
            padx=18,
            pady=(15, 0)
        )

        title_label = ctk.CTkLabel(
            card,
            text=title,
            font=("Arial", 12),
            text_color=MUTED_COLOR
        )

        title_label.pack(
            anchor="w",
            padx=18
        )

        value_label = ctk.CTkLabel(
            card,
            text=str(value),
            font=("Arial", 25, "bold"),
            text_color=accent
        )

        value_label.pack(
            anchor="w",
            padx=18,
            pady=(3, 10)
        )

    stat_card(
        0,
        "TOTAL MEMBERS",
        total_members,
        "👥",
        ACCENT_COLOR
    )

    stat_card(
        1,
        "ACTIVE MEMBERS",
        active_members,
        "✓",
        SUCCESS_COLOR
    )

    stat_card(
        2,
        "TRAINERS",
        total_trainers,
        "🏋",
        WARNING_COLOR
    )

    stat_card(
        3,
        "TOTAL REVENUE",
        f"₹{revenue:,.0f}",
        "₹",
        SUCCESS_COLOR
    )

    # ========================================================
    # QUICK ACTIONS
    # ========================================================

    section_title = ctk.CTkLabel(
        content,
        text="Quick Actions",
        font=("Arial", 21, "bold"),
        text_color=TEXT_COLOR
    )

    section_title.pack(
        anchor="w",
        padx=35,
        pady=(5, 15)
    )

    actions_frame = ctk.CTkFrame(
        content,
        fg_color="transparent"
    )

    actions_frame.pack(
        fill="x",
        padx=35
    )

    actions_frame.grid_columnconfigure(
        (0, 1, 2, 3),
        weight=1
    )

    def action_card(
        column,
        title,
        subtitle_text,
        command,
        color
    ):

        card = ctk.CTkButton(
            actions_frame,
            text=f"{title}\n{subtitle_text}",
            width=200,
            height=90,
            corner_radius=12,
            fg_color=color,
            hover_color=CARD_HOVER,
            font=("Arial", 14, "bold"),
            command=command
        )

        card.grid(
            row=0,
            column=column,
            padx=8,
            sticky="ew"
        )

    action_card(
        0,
        "Members",
        "Manage members",
        lambda: open_members_window(app),
        ACCENT_COLOR
    )

    action_card(
        1,
        "Attendance",
        "Mark attendance",
        lambda: open_attendance_window(app),
        SUCCESS_COLOR
    )

    action_card(
        2,
        "Payments",
        "Manage payments",
        lambda: open_payments_window(app),
        WARNING_COLOR
    )

    action_card(
        3,
        "Analytics",
        "View reports",
        lambda: open_analytics_dashboard(app, role),
        "#7C3AED"
    )

    # ========================================================
    # FOOTER
    # ========================================================

    footer = ctk.CTkLabel(
        content,
        text="FitTrack Gym Management System  •  Desktop Application",
        font=("Arial", 11),
        text_color=MUTED_COLOR
    )

    footer.pack(
        side="bottom",
        pady=15
    )


# ============================================================
# LOGOUT
# ============================================================

def logout():

    global app

    app.destroy()

    start_application()


# ============================================================
# LOGIN
# ============================================================

def login():

    username = username_entry.get().strip()
    password = password_entry.get()

    if username == "" or password == "":

        message_label.configure(
            text="Please enter username and password",
            text_color=WARNING_COLOR
        )

        return

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT username, password, role, status
        FROM users
        WHERE username = ?
    """, (username,))

    user = cursor.fetchone()

    connection.close()

    if user is None:

        message_label.configure(
            text="Invalid username or password",
            text_color=DANGER_COLOR
        )

        return

    stored_password = user[1]
    role = user[2]
    status = user[3]

    if status != "active":

        message_label.configure(
            text="This account is inactive",
            text_color=DANGER_COLOR
        )

        return

    if verify_password(
        password,
        stored_password
    ):

        open_dashboard(role)

    else:

        message_label.configure(
            text="Invalid username or password",
            text_color=DANGER_COLOR
        )


# ============================================================
# START APPLICATION
# ============================================================

def start_application():

    global app
    global login_frame
    global username_entry
    global password_entry
    global message_label

    ctk.set_appearance_mode("dark")

    ctk.set_default_color_theme("blue")

    app = ctk.CTk()

    app.title(
        "FitTrack - Gym Management System"
    )

    app.geometry(
        "1200x700"
    )

    app.minsize(
        1050,
        650
    )

    app.configure(
        fg_color=BG_COLOR
    )

    # ========================================================
    # LOGIN CARD
    # ========================================================

    login_frame = ctk.CTkFrame(
        app,
        width=440,
        height=500,
        corner_radius=20,
        fg_color=SIDEBAR_COLOR
    )

    login_frame.place(
        relx=0.5,
        rely=0.5,
        anchor="center"
    )

    login_frame.pack_propagate(False)

    # Logo

    title = ctk.CTkLabel(
        login_frame,
        text="FITTRACK",
        font=("Arial", 38, "bold"),
        text_color=TEXT_COLOR
    )

    title.pack(
        pady=(55, 5)
    )

    subtitle = ctk.CTkLabel(
        login_frame,
        text="GYM MANAGEMENT SYSTEM",
        font=("Arial", 13, "bold"),
        text_color=MUTED_COLOR
    )

    subtitle.pack()

    # Login heading

    login_title = ctk.CTkLabel(
        login_frame,
        text="Sign in to continue",
        font=("Arial", 18, "bold")
    )

    login_title.pack(
        pady=(35, 15)
    )

    # Username

    username_entry = ctk.CTkEntry(
        login_frame,
        width=320,
        height=45,
        corner_radius=10,
        placeholder_text="Username"
    )

    username_entry.pack(
        pady=8
    )

    # Password

    password_entry = ctk.CTkEntry(
        login_frame,
        width=320,
        height=45,
        corner_radius=10,
        placeholder_text="Password",
        show="*"
    )

    password_entry.pack(
        pady=8
    )

    # Login button

    login_button = ctk.CTkButton(
        login_frame,
        width=320,
        height=45,
        corner_radius=10,
        text="LOGIN",
        font=("Arial", 14, "bold"),
        fg_color=ACCENT_COLOR,
        hover_color="#1D4ED8",
        command=login
    )

    login_button.pack(
        pady=20
    )

    # Message

    message_label = ctk.CTkLabel(
        login_frame,
        text="",
        font=("Arial", 12)
    )

    message_label.pack()

    # Footer

    footer = ctk.CTkLabel(
        login_frame,
        text="Secure Gym Management • FitTrack",
        font=("Arial", 11),
        text_color=MUTED_COLOR
    )

    footer.pack(
        side="bottom",
        pady=20
    )

    password_entry.bind(
        "<Return>",
        lambda event: login()
    )

    username_entry.focus()

    app.mainloop()


# ============================================================
# PROGRAM START
# ============================================================

if __name__ == "__main__":

    start_application()