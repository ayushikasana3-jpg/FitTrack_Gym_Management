import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime, date

from database.database import get_connection


def open_attendance_window(parent):

    window = ctk.CTkToplevel(parent)
    window.title("FitTrack - Attendance Management")
    window.geometry("1100x750")
    window.grab_set()

    # =====================================================
    # TITLE
    # =====================================================

    title = ctk.CTkLabel(
        window,
        text="ATTENDANCE MANAGEMENT",
        font=("Arial", 28, "bold")
    )
    title.pack(pady=20)

    # =====================================================
    # INPUT FRAME
    # =====================================================

    input_frame = ctk.CTkFrame(window)
    input_frame.pack(
        padx=30,
        pady=10,
        fill="x"
    )

    member_id_entry = ctk.CTkEntry(
        input_frame,
        width=300,
        height=40,
        placeholder_text="Enter Member ID"
    )

    member_id_entry.pack(
        side="left",
        padx=15,
        pady=15
    )

    # =====================================================
    # ATTENDANCE DISPLAY
    # =====================================================

    attendance_textbox = ctk.CTkTextbox(
        window,
        font=("Consolas", 13)
    )

    attendance_textbox.pack(
        padx=30,
        pady=20,
        fill="both",
        expand=True
    )

    # =====================================================
    # DISPLAY ATTENDANCE
    # =====================================================

    def display_attendance(records):

        attendance_textbox.delete(
            "1.0",
            "end"
        )

        if not records:

            attendance_textbox.insert(
                "end",
                "\nNo attendance records found."
            )

            return

        for record in records:

            (
                member_id,
                name,
                attendance_date,
                check_in,
                check_out,
                status
            ) = record

            attendance_textbox.insert(
                "end",
                f"""
Member ID    : {member_id}
Name         : {name}
Date         : {attendance_date}
Check In     : {check_in}
Check Out    : {check_out or "Not checked out"}
Status       : {status}
------------------------------------------------------------

"""
            )

    # =====================================================
    # GET MEMBER
    # =====================================================

    def get_member(member_id):

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                member_id,
                name,
                membership_end,
                status
            FROM members
            WHERE member_id = ?
            """,
            (member_id,)
        )

        member = cursor.fetchone()

        connection.close()

        return member

    # =====================================================
    # CHECK IN
    # =====================================================

    def check_in():

        member_id = member_id_entry.get().strip()

        if not member_id:

            messagebox.showwarning(
                "Validation",
                "Please enter Member ID."
            )

            return

        member = get_member(member_id)

        if member is None:

            messagebox.showerror(
                "Member Not Found",
                "No member exists with this Member ID."
            )

            return

        member_id, name, membership_end, status = member

        today = date.today()

        # -------------------------------------------------
        # CHECK MEMBERSHIP EXPIRY
        # -------------------------------------------------

        membership_end_date = date.fromisoformat(
            membership_end
        )

        if membership_end_date < today:

            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute(
                """
                UPDATE members
                SET status = 'expired'
                WHERE member_id = ?
                """,
                (member_id,)
            )

            connection.commit()
            connection.close()

            messagebox.showwarning(
                "Membership Expired",
                f"{name}'s membership has expired.\n"
                "Attendance is not allowed."
            )

            return

        # -------------------------------------------------
        # CHECK MEMBER STATUS
        # -------------------------------------------------

        if status.lower() != "active":

            messagebox.showwarning(
                "Attendance Denied",
                f"Member status is '{status}'.\n"
                "Attendance is not allowed."
            )

            return

        # -------------------------------------------------
        # CHECK DUPLICATE ATTENDANCE
        # -------------------------------------------------

        connection = get_connection()
        cursor = connection.cursor()

        today_string = today.isoformat()

        cursor.execute(
            """
            SELECT id
            FROM attendance
            WHERE member_id = ?
            AND attendance_date = ?
            """,
            (
                member_id,
                today_string
            )
        )

        existing_record = cursor.fetchone()

        if existing_record:

            connection.close()

            messagebox.showwarning(
                "Already Checked In",
                f"{name} has already checked in today."
            )

            return

        # -------------------------------------------------
        # INSERT ATTENDANCE
        # -------------------------------------------------

        current_time = datetime.now().strftime(
            "%H:%M:%S"
        )

        try:

            cursor.execute(
                """
                INSERT INTO attendance (
                    member_id,
                    attendance_date,
                    check_in,
                    status
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    member_id,
                    today_string,
                    current_time,
                    "Present"
                )
            )

            connection.commit()

            messagebox.showinfo(
                "Check-In Successful",
                f"{name} checked in successfully.\n"
                f"Time: {current_time}"
            )

            load_attendance()

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:

            connection.close()

    # =====================================================
    # CHECK OUT
    # =====================================================

    def check_out():

        member_id = member_id_entry.get().strip()

        if not member_id:

            messagebox.showwarning(
                "Validation",
                "Please enter Member ID."
            )

            return

        today_string = date.today().isoformat()

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT id, check_out
            FROM attendance
            WHERE member_id = ?
            AND attendance_date = ?
            """,
            (
                member_id,
                today_string
            )
        )

        record = cursor.fetchone()

        if record is None:

            connection.close()

            messagebox.showwarning(
                "No Check-In",
                "This member has not checked in today."
            )

            return

        record_id, existing_checkout = record

        if existing_checkout:

            connection.close()

            messagebox.showwarning(
                "Already Checked Out",
                "This member has already checked out today."
            )

            return

        current_time = datetime.now().strftime(
            "%H:%M:%S"
        )

        cursor.execute(
            """
            UPDATE attendance
            SET check_out = ?
            WHERE id = ?
            """,
            (
                current_time,
                record_id
            )
        )

        connection.commit()
        connection.close()

        messagebox.showinfo(
            "Check-Out Successful",
            f"Check-out recorded at {current_time}."
        )

        load_attendance()

    # =====================================================
    # LOAD ALL ATTENDANCE
    # =====================================================

    def load_attendance():

        connection = get_connection()
        cursor = connection.cursor()

        try:

            cursor.execute(
                """
                SELECT
                    a.member_id,
                    m.name,
                    a.attendance_date,
                    a.check_in,
                    a.check_out,
                    a.status
                FROM attendance a
                INNER JOIN members m
                    ON a.member_id = m.member_id
                ORDER BY a.id DESC
                """
            )

            records = cursor.fetchall()

            display_attendance(records)

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:

            connection.close()

    # =====================================================
    # SEARCH ATTENDANCE
    # =====================================================

    def search_attendance():

        member_id = member_id_entry.get().strip()

        if not member_id:

            load_attendance()

            return

        connection = get_connection()
        cursor = connection.cursor()

        try:

            cursor.execute(
                """
                SELECT
                    a.member_id,
                    m.name,
                    a.attendance_date,
                    a.check_in,
                    a.check_out,
                    a.status
                FROM attendance a
                INNER JOIN members m
                    ON a.member_id = m.member_id
                WHERE a.member_id = ?
                ORDER BY a.id DESC
                """,
                (member_id,)
            )

            records = cursor.fetchall()

            display_attendance(records)

        except Exception as error:

            messagebox.showerror(
                "Search Error",
                str(error)
            )

        finally:

            connection.close()

    # =====================================================
    # CLEAR SEARCH
    # =====================================================

    def clear_search():

        member_id_entry.delete(
            0,
            "end"
        )

        load_attendance()

    # =====================================================
    # BUTTON FRAME
    # =====================================================

    button_frame = ctk.CTkFrame(window)

    button_frame.pack(
        padx=30,
        pady=10,
        fill="x"
    )

    # CHECK IN

    ctk.CTkButton(
        button_frame,
        text="CHECK IN",
        width=150,
        height=40,
        command=check_in
    ).pack(
        side="left",
        padx=10,
        pady=15
    )

    # CHECK OUT

    ctk.CTkButton(
        button_frame,
        text="CHECK OUT",
        width=150,
        height=40,
        command=check_out
    ).pack(
        side="left",
        padx=10,
        pady=15
    )

    # SEARCH

    ctk.CTkButton(
        button_frame,
        text="SEARCH",
        width=150,
        height=40,
        command=search_attendance
    ).pack(
        side="left",
        padx=10,
        pady=15
    )

    # SHOW ALL

    ctk.CTkButton(
        button_frame,
        text="SHOW ALL",
        width=150,
        height=40,
        command=load_attendance
    ).pack(
        side="left",
        padx=10,
        pady=15
    )

    # CLEAR

    ctk.CTkButton(
        button_frame,
        text="CLEAR",
        width=150,
        height=40,
        command=clear_search
    ).pack(
        side="left",
        padx=10,
        pady=15
    )

    # =====================================================
    # ENTER KEY
    # =====================================================

    member_id_entry.bind(
        "<Return>",
        lambda event: search_attendance()
    )

    # =====================================================
    # INITIAL LOAD
    # =====================================================

    load_attendance()