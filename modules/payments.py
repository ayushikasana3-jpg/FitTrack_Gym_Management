import customtkinter as ctk
from tkinter import messagebox
from datetime import date

from database.database import get_connection


def open_payments_window(parent):

    window = ctk.CTkToplevel(parent)
    window.title("FitTrack - Payment Management")
    window.geometry("1100x700")
    window.grab_set()

    # =====================================================
    # TITLE
    # =====================================================

    ctk.CTkLabel(
        window,
        text="PAYMENT MANAGEMENT",
        font=("Arial", 28, "bold")
    ).pack(pady=20)

    # =====================================================
    # FORM
    # =====================================================

    form = ctk.CTkFrame(window)
    form.pack(fill="x", padx=30, pady=10)

    payment_id = ctk.CTkEntry(
        form,
        width=210,
        placeholder_text="Payment ID"
    )
    payment_id.grid(row=0, column=0, padx=10, pady=10)

    member_id = ctk.CTkEntry(
        form,
        width=210,
        placeholder_text="Member ID"
    )
    member_id.grid(row=0, column=1, padx=10, pady=10)

    amount = ctk.CTkEntry(
        form,
        width=210,
        placeholder_text="Amount"
    )
    amount.grid(row=0, column=2, padx=10, pady=10)

    payment_method = ctk.CTkComboBox(
        form,
        width=210,
        values=[
            "Cash",
            "UPI",
            "Card",
            "Bank Transfer"
        ]
    )
    payment_method.set("UPI")
    payment_method.grid(row=1, column=0, padx=10, pady=10)

    payment_type = ctk.CTkComboBox(
        form,
        width=210,
        values=[
            "Membership",
            "Renewal",
            "Other"
        ]
    )
    payment_type.set("Membership")
    payment_type.grid(row=1, column=1, padx=10, pady=10)

    status = ctk.CTkComboBox(
        form,
        width=210,
        values=[
            "Paid",
            "Pending",
            "Refunded"
        ]
    )
    status.set("Paid")
    status.grid(row=1, column=2, padx=10, pady=10)

    # =====================================================
    # DISPLAY
    # =====================================================

    display = ctk.CTkTextbox(
        window,
        font=("Consolas", 12)
    )

    display.pack(
        fill="both",
        expand=True,
        padx=30,
        pady=20
    )

    # =====================================================
    # CLEAR
    # =====================================================

    def clear():

        payment_id.delete(0, "end")
        member_id.delete(0, "end")
        amount.delete(0, "end")

        payment_method.set("UPI")
        payment_type.set("Membership")
        status.set("Paid")

    # =====================================================
    # DISPLAY RECORDS
    # =====================================================

    def display_records(records):

        display.delete("1.0", "end")

        if not records:

            display.insert(
                "end",
                "\nNo payment records found."
            )

            return

        for row in records:

            display.insert(
                "end",
                f"""
Payment ID   : {row[0]}
Member ID    : {row[1]}
Amount       : ₹{row[2]:.2f}
Method       : {row[3]}
Type         : {row[4]}
Payment Date : {row[5]}
Status       : {row[6]}
------------------------------------------------------------

"""
            )

    # =====================================================
    # LOAD
    # =====================================================

    def load():

        connection = get_connection()
        cursor = connection.cursor()

        try:

            cursor.execute("""
                SELECT
                    payment_id,
                    member_id,
                    amount,
                    payment_method,
                    payment_type,
                    payment_date,
                    status
                FROM payments
                ORDER BY id DESC
            """)

            records = cursor.fetchall()

            display_records(records)

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:

            connection.close()

    # =====================================================
    # ADD PAYMENT
    # =====================================================

    def add():

        pid = payment_id.get().strip()
        mid = member_id.get().strip()
        amt = amount.get().strip()

        if not pid or not mid or not amt:

            messagebox.showwarning(
                "Validation",
                "Payment ID, Member ID and Amount are required."
            )
            return

        try:

            amount_value = float(amt)

            if amount_value <= 0:
                raise ValueError

        except ValueError:

            messagebox.showwarning(
                "Validation",
                "Amount must be greater than 0."
            )
            return

        connection = get_connection()
        cursor = connection.cursor()

        try:

            # Check whether member exists
            cursor.execute("""
                SELECT member_id
                FROM members
                WHERE member_id = ?
            """, (mid,))

            if cursor.fetchone() is None:

                messagebox.showwarning(
                    "Invalid Member",
                    "This Member ID does not exist."
                )

                return

            cursor.execute("""
                INSERT INTO payments
                (
                    payment_id,
                    member_id,
                    amount,
                    payment_method,
                    payment_type,
                    payment_date,
                    status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                pid,
                mid,
                amount_value,
                payment_method.get(),
                payment_type.get(),
                date.today().isoformat(),
                status.get()
            ))

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Payment recorded successfully."
            )

            clear()
            load()

        except Exception as error:

            messagebox.showerror(
                "Error",
                str(error)
            )

        finally:

            connection.close()

    # =====================================================
    # UPDATE
    # =====================================================

    def update():

        pid = payment_id.get().strip()

        if not pid:

            messagebox.showwarning(
                "Validation",
                "Enter Payment ID."
            )
            return

        try:

            amount_value = float(amount.get())

        except ValueError:

            messagebox.showwarning(
                "Validation",
                "Amount must be a number."
            )
            return

        connection = get_connection()
        cursor = connection.cursor()

        try:

            cursor.execute("""
                UPDATE payments
                SET
                    member_id = ?,
                    amount = ?,
                    payment_method = ?,
                    payment_type = ?,
                    status = ?
                WHERE payment_id = ?
            """, (
                member_id.get().strip(),
                amount_value,
                payment_method.get(),
                payment_type.get(),
                status.get(),
                pid
            ))

            if cursor.rowcount == 0:

                messagebox.showwarning(
                    "Not Found",
                    "Payment ID does not exist."
                )

            else:

                connection.commit()

                messagebox.showinfo(
                    "Success",
                    "Payment updated successfully."
                )

                load()

        except Exception as error:

            messagebox.showerror(
                "Error",
                str(error)
            )

        finally:

            connection.close()

    # =====================================================
    # DELETE
    # =====================================================

    def delete():

        pid = payment_id.get().strip()

        if not pid:

            messagebox.showwarning(
                "Validation",
                "Enter Payment ID."
            )
            return

        if not messagebox.askyesno(
            "Confirm Delete",
            f"Delete payment {pid}?"
        ):
            return

        connection = get_connection()
        cursor = connection.cursor()

        try:

            cursor.execute("""
                DELETE FROM payments
                WHERE payment_id = ?
            """, (pid,))

            if cursor.rowcount == 0:

                messagebox.showwarning(
                    "Not Found",
                    "Payment ID does not exist."
                )

            else:

                connection.commit()

                messagebox.showinfo(
                    "Success",
                    "Payment deleted successfully."
                )

                clear()
                load()

        except Exception as error:

            messagebox.showerror(
                "Error",
                str(error)
            )

        finally:

            connection.close()

    # =====================================================
    # SEARCH
    # =====================================================

    def search():

        pid = payment_id.get().strip()

        if not pid:

            load()
            return

        connection = get_connection()
        cursor = connection.cursor()

        try:

            cursor.execute("""
                SELECT
                    payment_id,
                    member_id,
                    amount,
                    payment_method,
                    payment_type,
                    payment_date,
                    status
                FROM payments
                WHERE payment_id = ?
            """, (pid,))

            records = cursor.fetchall()

            display_records(records)

        except Exception as error:

            messagebox.showerror(
                "Search Error",
                str(error)
            )

        finally:

            connection.close()

    # =====================================================
    # BUTTONS
    # =====================================================

    buttons = ctk.CTkFrame(window)
    buttons.pack(
        fill="x",
        padx=30,
        pady=10
    )

    ctk.CTkButton(
        buttons,
        text="ADD",
        width=130,
        command=add
    ).pack(side="left", padx=8, pady=10)

    ctk.CTkButton(
        buttons,
        text="UPDATE",
        width=130,
        command=update
    ).pack(side="left", padx=8, pady=10)

    ctk.CTkButton(
        buttons,
        text="DELETE",
        width=130,
        command=delete
    ).pack(side="left", padx=8, pady=10)

    ctk.CTkButton(
        buttons,
        text="SEARCH",
        width=130,
        command=search
    ).pack(side="left", padx=8, pady=10)

    ctk.CTkButton(
        buttons,
        text="SHOW ALL",
        width=130,
        command=load
    ).pack(side="left", padx=8, pady=10)

    ctk.CTkButton(
        buttons,
        text="CLEAR",
        width=130,
        command=clear
    ).pack(side="left", padx=8, pady=10)

    load()