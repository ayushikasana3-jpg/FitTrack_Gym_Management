import customtkinter as ctk
from tkinter import messagebox
from datetime import date
import calendar

from database.database import get_connection


def add_months(source_date, months):
    """
    Add calendar months correctly.
    Example:
    Jan 31 + 1 month -> Feb 28/29
    """

    month = source_date.month - 1 + months
    year = source_date.year + month // 12
    month = month % 12 + 1

    day = min(
        source_date.day,
        calendar.monthrange(year, month)[1]
    )

    return date(year, month, day)


def open_members_window(parent):

    window = ctk.CTkToplevel(parent)

    window.title("FitTrack - Member Management")
    window.geometry("1200x800")

    window.grab_set()

    # ========================================================
    # TITLE
    # ========================================================

    title = ctk.CTkLabel(
        window,
        text="MEMBER MANAGEMENT",
        font=("Arial", 28, "bold")
    )

    title.pack(pady=20)

    # ========================================================
    # FORM
    # ========================================================

    form_frame = ctk.CTkFrame(window)

    form_frame.pack(
        padx=30,
        pady=10,
        fill="x"
    )

    # Member ID

    member_id_entry = ctk.CTkEntry(
        form_frame,
        width=220,
        height=40,
        placeholder_text="Member ID"
    )

    member_id_entry.grid(
        row=0,
        column=0,
        padx=10,
        pady=10
    )

    # Name

    name_entry = ctk.CTkEntry(
        form_frame,
        width=220,
        height=40,
        placeholder_text="Full Name"
    )

    name_entry.grid(
        row=0,
        column=1,
        padx=10,
        pady=10
    )

    # Phone

    phone_entry = ctk.CTkEntry(
        form_frame,
        width=220,
        height=40,
        placeholder_text="Phone Number"
    )

    phone_entry.grid(
        row=0,
        column=2,
        padx=10,
        pady=10
    )

    # Email

    email_entry = ctk.CTkEntry(
        form_frame,
        width=220,
        height=40,
        placeholder_text="Email"
    )

    email_entry.grid(
        row=1,
        column=0,
        padx=10,
        pady=10
    )

    # Gender

    gender_dropdown = ctk.CTkComboBox(
        form_frame,
        width=220,
        height=40,
        values=[
            "Male",
            "Female",
            "Other"
        ]
    )

    gender_dropdown.grid(
        row=1,
        column=1,
        padx=10,
        pady=10
    )

    gender_dropdown.set("Male")

    # ========================================================
    # CLEAR FORM
    # ========================================================

    def clear_form():

        member_id_entry.delete(0, "end")
        name_entry.delete(0, "end")
        phone_entry.delete(0, "end")
        email_entry.delete(0, "end")

        gender_dropdown.set("Male")

    # ========================================================
    # UPDATE EXPIRED MEMBERS
    # ========================================================

    def update_expired_members():

        today = date.today().isoformat()

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            UPDATE members
            SET status = 'expired'
            WHERE membership_end < ?
            AND status = 'active'
            """,
            (today,)
        )

        connection.commit()
        connection.close()

    # ========================================================
    # DISPLAY MEMBERS
    # ========================================================

    def display_members(members):

        members_textbox.delete(
            "1.0",
            "end"
        )

        if not members:

            members_textbox.insert(
                "end",
                "\nNo members found."
            )

            return

        for member in members:

            (
                member_id,
                name,
                phone,
                email,
                gender,
                membership_start,
                membership_end,
                status
            ) = member

            members_textbox.insert(
                "end",
                f"""
Member ID       : {member_id}
Name            : {name}
Phone           : {phone}
Email           : {email}
Gender          : {gender}
Membership      : {membership_start} → {membership_end}
Status          : {status}
------------------------------------------------------------

"""
            )

    # ========================================================
    # LOAD MEMBERS
    # ========================================================

    def load_members():

        update_expired_members()

        connection = get_connection()
        cursor = connection.cursor()

        try:

            cursor.execute(
                """
                SELECT
                    member_id,
                    name,
                    phone,
                    email,
                    gender,
                    membership_start,
                    membership_end,
                    status
                FROM members
                ORDER BY id DESC
                """
            )

            members = cursor.fetchall()

            display_members(members)

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:

            connection.close()

    # ========================================================
    # ADD MEMBER
    # ========================================================

    def add_member():

        member_id = member_id_entry.get().strip()
        name = name_entry.get().strip()
        phone = phone_entry.get().strip()
        email = email_entry.get().strip()
        gender = gender_dropdown.get()

        if not member_id:

            messagebox.showwarning(
                "Validation",
                "Member ID is required."
            )

            return

        if not name:

            messagebox.showwarning(
                "Validation",
                "Member name is required."
            )

            return

        if not phone:

            messagebox.showwarning(
                "Validation",
                "Phone number is required."
            )

            return

        today = date.today()

        membership_end = add_months(
            today,
            1
        )

        connection = get_connection()
        cursor = connection.cursor()

        try:

            cursor.execute(
                """
                INSERT INTO members (
                    member_id,
                    name,
                    phone,
                    email,
                    gender,
                    date_joined,
                    membership_start,
                    membership_end,
                    status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    member_id,
                    name,
                    phone,
                    email,
                    gender,
                    today.isoformat(),
                    today.isoformat(),
                    membership_end.isoformat(),
                    "active"
                )
            )

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Member added successfully."
            )

            clear_form()

            load_members()

        except Exception as error:

            if "UNIQUE constraint failed" in str(error):

                messagebox.showwarning(
                    "Duplicate Member ID",
                    f"Member ID '{member_id}' already exists."
                )

            else:

                messagebox.showerror(
                    "Database Error",
                    str(error)
                )

        finally:

            connection.close()

    # ========================================================
    # SEARCH
    # ========================================================

    search_frame = ctk.CTkFrame(window)

    search_frame.pack(
        padx=30,
        pady=15,
        fill="x"
    )

    search_entry = ctk.CTkEntry(
        search_frame,
        width=400,
        height=40,
        placeholder_text="Search ID, Name or Phone"
    )

    search_entry.pack(
        side="left",
        padx=15,
        pady=15
    )

    def search_member():

        search_text = search_entry.get().strip()

        if not search_text:

            load_members()

            return

        update_expired_members()

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                member_id,
                name,
                phone,
                email,
                gender,
                membership_start,
                membership_end,
                status
            FROM members
            WHERE member_id LIKE ?
               OR name LIKE ?
               OR phone LIKE ?
            ORDER BY id DESC
            """,
            (
                f"%{search_text}%",
                f"%{search_text}%",
                f"%{search_text}%"
            )
        )

        members = cursor.fetchall()

        connection.close()

        display_members(members)

    # Search button

    ctk.CTkButton(
        search_frame,
        text="SEARCH",
        width=130,
        height=40,
        command=search_member
    ).pack(
        side="left",
        padx=10
    )

    # Show all

    ctk.CTkButton(
        search_frame,
        text="SHOW ALL",
        width=130,
        height=40,
        command=load_members
    ).pack(
        side="left",
        padx=10
    )

    # ========================================================
    # SELECT MEMBER
    # ========================================================

    select_frame = ctk.CTkFrame(window)

    select_frame.pack(
        padx=30,
        pady=5,
        fill="x"
    )

    select_entry = ctk.CTkEntry(
        select_frame,
        width=300,
        height=40,
        placeholder_text="Enter Member ID"
    )

    select_entry.pack(
        side="left",
        padx=15,
        pady=15
    )

    # ========================================================
    # LOAD SELECTED MEMBER
    # ========================================================

    def select_member():

        member_id = select_entry.get().strip()

        if not member_id:

            messagebox.showwarning(
                "Validation",
                "Enter a Member ID."
            )

            return

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                member_id,
                name,
                phone,
                email,
                gender
            FROM members
            WHERE member_id = ?
            """,
            (member_id,)
        )

        member = cursor.fetchone()

        connection.close()

        if member is None:

            messagebox.showwarning(
                "Not Found",
                "Member not found."
            )

            return

        member_id, name, phone, email, gender = member

        member_id_entry.delete(0, "end")
        member_id_entry.insert(0, member_id)

        name_entry.delete(0, "end")
        name_entry.insert(0, name)

        phone_entry.delete(0, "end")
        phone_entry.insert(0, phone)

        email_entry.delete(0, "end")
        email_entry.insert(0, email)

        gender_dropdown.set(gender)

    ctk.CTkButton(
        select_frame,
        text="SELECT",
        width=130,
        height=40,
        command=select_member
    ).pack(
        side="left",
        padx=10
    )

    # ========================================================
    # UPDATE MEMBER
    # ========================================================

    def update_member():

        member_id = member_id_entry.get().strip()
        name = name_entry.get().strip()
        phone = phone_entry.get().strip()
        email = email_entry.get().strip()
        gender = gender_dropdown.get()

        if not member_id or not name or not phone:

            messagebox.showwarning(
                "Validation",
                "Member ID, name and phone are required."
            )

            return

        connection = get_connection()
        cursor = connection.cursor()

        try:

            cursor.execute(
                """
                UPDATE members
                SET
                    name = ?,
                    phone = ?,
                    email = ?,
                    gender = ?
                WHERE member_id = ?
                """,
                (
                    name,
                    phone,
                    email,
                    gender,
                    member_id
                )
            )

            if cursor.rowcount == 0:

                messagebox.showwarning(
                    "Not Found",
                    "Member does not exist."
                )

                return

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Member updated successfully."
            )

            load_members()

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:

            connection.close()

    ctk.CTkButton(
        select_frame,
        text="UPDATE",
        width=130,
        height=40,
        command=update_member
    ).pack(
        side="left",
        padx=10
    )

    # ========================================================
    # DELETE MEMBER
    # ========================================================

    def delete_member():

        member_id = member_id_entry.get().strip()

        if not member_id:

            messagebox.showwarning(
                "Validation",
                "Select a member first."
            )

            return

        confirmation = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete '{member_id}'?"
        )

        if not confirmation:

            return

        connection = get_connection()
        cursor = connection.cursor()

        try:

            cursor.execute(
                """
                DELETE FROM members
                WHERE member_id = ?
                """,
                (member_id,)
            )

            if cursor.rowcount == 0:

                messagebox.showwarning(
                    "Not Found",
                    "Member not found."
                )

                return

            connection.commit()

            messagebox.showinfo(
                "Deleted",
                "Member deleted successfully."
            )

            clear_form()
            select_entry.delete(0, "end")

            load_members()

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:

            connection.close()

    ctk.CTkButton(
        select_frame,
        text="DELETE",
        width=130,
        height=40,
        command=delete_member
    ).pack(
        side="left",
        padx=10
    )

    # ========================================================
    # RENEW MEMBERSHIP
    # ========================================================

    def renew_membership():

        member_id = member_id_entry.get().strip()

        if not member_id:

            messagebox.showwarning(
                "Validation",
                "Select a member first."
            )

            return

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT membership_end
            FROM members
            WHERE member_id = ?
            """,
            (member_id,)
        )

        member = cursor.fetchone()

        if member is None:

            connection.close()

            messagebox.showwarning(
                "Not Found",
                "Member not found."
            )

            return

        old_end = date.fromisoformat(
            member[0]
        )

        today = date.today()

        # If membership is still active,
        # extend from current end date.
        if old_end >= today:

            new_end = add_months(
                old_end,
                1
            )

        else:

            # Expired membership starts again today.
            new_end = add_months(
                today,
                1
            )

        cursor.execute(
            """
            UPDATE members
            SET
                membership_start = ?,
                membership_end = ?,
                status = 'active'
            WHERE member_id = ?
            """,
            (
                today.isoformat(),
                new_end.isoformat(),
                member_id
            )
        )

        connection.commit()
        connection.close()

        messagebox.showinfo(
            "Membership Renewed",
            f"Membership renewed until {new_end}."
        )

        load_members()

    ctk.CTkButton(
        select_frame,
        text="RENEW",
        width=130,
        height=40,
        command=renew_membership
    ).pack(
        side="left",
        padx=10
    )

    # ========================================================
    # CLEAR BUTTON
    # ========================================================

    ctk.CTkButton(
        select_frame,
        text="CLEAR",
        width=130,
        height=40,
        command=clear_form
    ).pack(
        side="left",
        padx=10
    )

    # ========================================================
    # MEMBER LIST
    # ========================================================

    list_frame = ctk.CTkFrame(window)

    list_frame.pack(
        padx=30,
        pady=15,
        fill="both",
        expand=True
    )

    members_textbox = ctk.CTkTextbox(
        list_frame,
        font=("Consolas", 13)
    )

    members_textbox.pack(
        padx=20,
        pady=20,
        fill="both",
        expand=True
    )

    # ========================================================
    # KEYBOARD SEARCH
    # ========================================================

    search_entry.bind(
        "<Return>",
        lambda event: search_member()
    )

    # ========================================================
    # INITIAL LOAD
    # ========================================================

    load_members()