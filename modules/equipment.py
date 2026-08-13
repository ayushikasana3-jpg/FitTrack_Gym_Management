import customtkinter as ctk
from tkinter import messagebox

from database.database import get_connection


def open_equipment_window(parent):

    window = ctk.CTkToplevel(parent)
    window.title("FitTrack - Equipment Management")
    window.geometry("1100x700")
    window.grab_set()

    # =====================================================
    # TITLE
    # =====================================================

    ctk.CTkLabel(
        window,
        text="EQUIPMENT MANAGEMENT",
        font=("Arial", 28, "bold")
    ).pack(pady=20)

    # =====================================================
    # FORM
    # =====================================================

    form = ctk.CTkFrame(window)
    form.pack(fill="x", padx=30, pady=10)

    equipment_id = ctk.CTkEntry(
        form,
        width=220,
        placeholder_text="Equipment ID"
    )
    equipment_id.grid(row=0, column=0, padx=10, pady=10)

    equipment_name = ctk.CTkEntry(
        form,
        width=220,
        placeholder_text="Equipment Name"
    )
    equipment_name.grid(row=0, column=1, padx=10, pady=10)

    category = ctk.CTkEntry(
        form,
        width=220,
        placeholder_text="Category"
    )
    category.grid(row=0, column=2, padx=10, pady=10)

    quantity = ctk.CTkEntry(
        form,
        width=220,
        placeholder_text="Quantity"
    )
    quantity.grid(row=1, column=0, padx=10, pady=10)

    condition = ctk.CTkComboBox(
        form,
        width=220,
        values=[
            "Good",
            "Needs Maintenance",
            "Damaged"
        ]
    )
    condition.set("Good")
    condition.grid(row=1, column=1, padx=10, pady=10)

    status = ctk.CTkComboBox(
        form,
        width=220,
        values=[
            "Available",
            "Maintenance",
            "Unavailable"
        ]
    )
    status.set("Available")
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

        equipment_id.delete(0, "end")
        equipment_name.delete(0, "end")
        category.delete(0, "end")
        quantity.delete(0, "end")

        condition.set("Good")
        status.set("Available")

    # =====================================================
    # DISPLAY RECORDS
    # =====================================================

    def display_records(records):

        display.delete(
            "1.0",
            "end"
        )

        if not records:

            display.insert(
                "end",
                "\nNo equipment records found."
            )

            return

        for row in records:

            display.insert(
                "end",
                f"""
Equipment ID : {row[0]}
Name         : {row[1]}
Category     : {row[2]}
Quantity     : {row[3]}
Condition    : {row[4]}
Status       : {row[5]}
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
                    equipment_id,
                    name,
                    category,
                    quantity,
                    condition,
                    status
                FROM equipment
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
    # ADD
    # =====================================================

    def add():

        eid = equipment_id.get().strip()
        name = equipment_name.get().strip()
        cat = category.get().strip()
        qty = quantity.get().strip()

        if not eid or not name or not cat or not qty:

            messagebox.showwarning(
                "Validation",
                "Equipment ID, name, category and quantity are required."
            )
            return

        try:

            qty_value = int(qty)

            if qty_value < 0:
                raise ValueError

        except ValueError:

            messagebox.showwarning(
                "Validation",
                "Quantity must be a non-negative number."
            )
            return

        connection = get_connection()
        cursor = connection.cursor()

        try:

            cursor.execute("""
                INSERT INTO equipment
                (
                    equipment_id,
                    name,
                    category,
                    quantity,
                    condition,
                    status
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                eid,
                name,
                cat,
                qty_value,
                condition.get(),
                status.get()
            ))

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Equipment added successfully."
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

        eid = equipment_id.get().strip()

        if not eid:

            messagebox.showwarning(
                "Validation",
                "Enter Equipment ID."
            )
            return

        try:

            qty_value = int(quantity.get() or 0)

        except ValueError:

            messagebox.showwarning(
                "Validation",
                "Quantity must be a number."
            )
            return

        connection = get_connection()
        cursor = connection.cursor()

        try:

            cursor.execute("""
                UPDATE equipment
                SET
                    name = ?,
                    category = ?,
                    quantity = ?,
                    condition = ?,
                    status = ?
                WHERE equipment_id = ?
            """, (
                equipment_name.get().strip(),
                category.get().strip(),
                qty_value,
                condition.get(),
                status.get(),
                eid
            ))

            if cursor.rowcount == 0:

                messagebox.showwarning(
                    "Not Found",
                    "Equipment ID does not exist."
                )

            else:

                connection.commit()

                messagebox.showinfo(
                    "Success",
                    "Equipment updated successfully."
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

        eid = equipment_id.get().strip()

        if not eid:

            messagebox.showwarning(
                "Validation",
                "Enter Equipment ID."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Delete equipment {eid}?"
        )

        if not confirm:
            return

        connection = get_connection()
        cursor = connection.cursor()

        try:

            cursor.execute("""
                DELETE FROM equipment
                WHERE equipment_id = ?
            """, (eid,))

            if cursor.rowcount == 0:

                messagebox.showwarning(
                    "Not Found",
                    "Equipment ID does not exist."
                )

            else:

                connection.commit()

                messagebox.showinfo(
                    "Success",
                    "Equipment deleted successfully."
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

        eid = equipment_id.get().strip()

        if not eid:

            load()
            return

        connection = get_connection()
        cursor = connection.cursor()

        try:

            cursor.execute("""
                SELECT
                    equipment_id,
                    name,
                    category,
                    quantity,
                    condition,
                    status
                FROM equipment
                WHERE equipment_id = ?
            """, (eid,))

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