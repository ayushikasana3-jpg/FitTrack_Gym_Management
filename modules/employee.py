import customtkinter as ctk
from tkinter import messagebox
from datetime import date

from database.database import get_connection


def open_employee_window(parent):

    window = ctk.CTkToplevel(parent)
    window.title("FitTrack - Employee Management")
    window.geometry("1100x700")
    window.grab_set()

    # =====================================================
    # TITLE
    # =====================================================

    title = ctk.CTkLabel(
        window,
        text="EMPLOYEE MANAGEMENT",
        font=("Arial", 28, "bold")
    )
    title.pack(pady=20)

    # =====================================================
    # FORM FRAME
    # =====================================================

    form_frame = ctk.CTkFrame(window)
    form_frame.pack(
        padx=30,
        pady=10,
        fill="x"
    )

    employee_id_entry = ctk.CTkEntry(
        form_frame,
        width=220,
        placeholder_text="Employee ID"
    )
    employee_id_entry.grid(
        row=0,
        column=0,
        padx=10,
        pady=10
    )

    name_entry = ctk.CTkEntry(
        form_frame,
        width=220,
        placeholder_text="Employee Name"
    )
    name_entry.grid(
        row=0,
        column=1,
        padx=10,
        pady=10
    )

    phone_entry = ctk.CTkEntry(
        form_frame,
        width=220,
        placeholder_text="Phone"
    )
    phone_entry.grid(
        row=0,
        column=2,
        padx=10,
        pady=10
    )

    position_entry = ctk.CTkEntry(
        form_frame,
        width=220,
        placeholder_text="Position"
    )
    position_entry.grid(
        row=1,
        column=0,
        padx=10,
        pady=10
    )

    salary_entry = ctk.CTkEntry(
        form_frame,
        width=220,
        placeholder_text="Salary"
    )
    salary_entry.grid(
        row=1,
        column=1,
        padx=10,
        pady=10
    )

    status_combo = ctk.CTkComboBox(
        form_frame,
        width=220,
        values=["active", "inactive"]
    )
    status_combo.set("active")
    status_combo.grid(
        row=1,
        column=2,
        padx=10,
        pady=10
    )

    # =====================================================
    # DISPLAY
    # =====================================================

    employee_textbox = ctk.CTkTextbox(
        window,
        font=("Consolas", 12)
    )
    employee_textbox.pack(
        padx=30,
        pady=20,
        fill="both",
        expand=True
    )

    # =====================================================
    # CLEAR FORM
    # =====================================================

    def clear_form():

        employee_id_entry.delete(0, "end")
        name_entry.delete(0, "end")
        phone_entry.delete(0, "end")
        position_entry.delete(0, "end")
        salary_entry.delete(0, "end")
        status_combo.set("active")

    # =====================================================
    # DISPLAY EMPLOYEES
    # =====================================================

    def display_employees(records):

        employee_textbox.delete(
            "1.0",
            "end"
        )

        if not records:

            employee_textbox.insert(
                "end",
                "\nNo employee records found."
            )

            return

        for employee in records:

            (
                employee_id,
                name,
                phone,
                position,
                salary,
                join_date,
                status
            ) = employee

            employee_textbox.insert(
                "end",
                f"""
Employee ID : {employee_id}
Name        : {name}
Phone       : {phone}
Position    : {position}
Salary      : {salary}
Join Date   : {join_date}
Status      : {status}
------------------------------------------------------------

"""
            )

    # =====================================================
    # LOAD EMPLOYEES
    # =====================================================

    def load_employees():

        connection = get_connection()
        cursor = connection.cursor()

        try:

            cursor.execute("""
                SELECT
                    employee_id,
                    name,
                    phone,
                    position,
                    salary,
                    join_date,
                    status
                FROM employees
                ORDER BY id DESC
            """)

            records = cursor.fetchall()

            display_employees(records)

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:

            connection.close()

    # =====================================================
    # ADD EMPLOYEE
    # =====================================================

    def add_employee():

        employee_id = employee_id_entry.get().strip()
        name = name_entry.get().strip()
        phone = phone_entry.get().strip()
        position = position_entry.get().strip()
        salary = salary_entry.get().strip()
        status = status_combo.get()

        if not employee_id or not name or not phone or not position:

            messagebox.showwarning(
                "Validation",
                "Employee ID, name, phone and position are required."
            )
            return

        if not salary:

            salary = "0"

        try:
            salary_value = float(salary)
        except ValueError:

            messagebox.showwarning(
                "Validation",
                "Salary must be a number."
            )
            return

        connection = get_connection()
        cursor = connection.cursor()

        try:

            cursor.execute("""
                INSERT INTO employees
                (
                    employee_id,
                    name,
                    phone,
                    position,
                    salary,
                    join_date,
                    status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                employee_id,
                name,
                phone,
                position,
                salary_value,
                date.today().isoformat(),
                status
            ))

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Employee added successfully."
            )

            clear_form()
            load_employees()

        except Exception as error:

            messagebox.showerror(
                "Error",
                str(error)
            )

        finally:

            connection.close()

    # =====================================================
    # UPDATE EMPLOYEE
    # =====================================================

    def update_employee():

        employee_id = employee_id_entry.get().strip()

        if not employee_id:

            messagebox.showwarning(
                "Validation",
                "Enter Employee ID."
            )
            return

        connection = get_connection()
        cursor = connection.cursor()

        try:

            cursor.execute("""
                UPDATE employees
                SET
                    name = ?,
                    phone = ?,
                    position = ?,
                    salary = ?,
                    status = ?
                WHERE employee_id = ?
            """, (
                name_entry.get().strip(),
                phone_entry.get().strip(),
                position_entry.get().strip(),
                float(salary_entry.get() or 0),
                status_combo.get(),
                employee_id
            ))

            if cursor.rowcount == 0:

                messagebox.showwarning(
                    "Not Found",
                    "Employee ID does not exist."
                )

            else:

                connection.commit()

                messagebox.showinfo(
                    "Success",
                    "Employee updated successfully."
                )

                load_employees()

        except ValueError:

            messagebox.showwarning(
                "Validation",
                "Salary must be a number."
            )

        except Exception as error:

            messagebox.showerror(
                "Error",
                str(error)
            )

        finally:

            connection.close()

    # =====================================================
    # DELETE EMPLOYEE
    # =====================================================

    def delete_employee():

        employee_id = employee_id_entry.get().strip()

        if not employee_id:

            messagebox.showwarning(
                "Validation",
                "Enter Employee ID."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Delete employee {employee_id}?"
        )

        if not confirm:
            return

        connection = get_connection()
        cursor = connection.cursor()

        try:

            cursor.execute("""
                DELETE FROM employees
                WHERE employee_id = ?
            """, (employee_id,))

            if cursor.rowcount == 0:

                messagebox.showwarning(
                    "Not Found",
                    "Employee ID does not exist."
                )

            else:

                connection.commit()

                messagebox.showinfo(
                    "Success",
                    "Employee deleted successfully."
                )

                clear_form()
                load_employees()

        except Exception as error:

            messagebox.showerror(
                "Error",
                str(error)
            )

        finally:

            connection.close()

    # =====================================================
    # SEARCH EMPLOYEE
    # =====================================================

    def search_employee():

        employee_id = employee_id_entry.get().strip()

        if not employee_id:

            load_employees()
            return

        connection = get_connection()
        cursor = connection.cursor()

        try:

            cursor.execute("""
                SELECT
                    employee_id,
                    name,
                    phone,
                    position,
                    salary,
                    join_date,
                    status
                FROM employees
                WHERE employee_id = ?
            """, (employee_id,))

            records = cursor.fetchall()

            display_employees(records)

        except Exception as error:

            messagebox.showerror(
                "Search Error",
                str(error)
            )

        finally:

            connection.close()

    # =====================================================
    # BUTTON FRAME
    # =====================================================

    button_frame = ctk.CTkFrame(window)
    button_frame.pack(
        padx=30,
        pady=10,
        fill="x"
    )

    ctk.CTkButton(
        button_frame,
        text="ADD",
        width=130,
        command=add_employee
    ).pack(side="left", padx=8, pady=12)

    ctk.CTkButton(
        button_frame,
        text="UPDATE",
        width=130,
        command=update_employee
    ).pack(side="left", padx=8, pady=12)

    ctk.CTkButton(
        button_frame,
        text="DELETE",
        width=130,
        command=delete_employee
    ).pack(side="left", padx=8, pady=12)

    ctk.CTkButton(
        button_frame,
        text="SEARCH",
        width=130,
        command=search_employee
    ).pack(side="left", padx=8, pady=12)

    ctk.CTkButton(
        button_frame,
        text="SHOW ALL",
        width=130,
        command=load_employees
    ).pack(side="left", padx=8, pady=12)

    ctk.CTkButton(
        button_frame,
        text="CLEAR",
        width=130,
        command=clear_form
    ).pack(side="left", padx=8, pady=12)

    load_employees()