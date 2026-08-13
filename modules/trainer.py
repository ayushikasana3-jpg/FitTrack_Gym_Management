import customtkinter as ctk
from tkinter import messagebox
from datetime import date

from database.database import get_connection


def open_trainer_window(parent):

    window = ctk.CTkToplevel(parent)
    window.title("FitTrack - Trainer Management")
    window.geometry("1050x650")
    window.grab_set()

    ctk.CTkLabel(
        window,
        text="TRAINER MANAGEMENT",
        font=("Arial", 28, "bold")
    ).pack(pady=20)

    form = ctk.CTkFrame(window)
    form.pack(fill="x", padx=30, pady=10)

    trainer_id = ctk.CTkEntry(
        form, width=210, placeholder_text="Trainer ID"
    )
    trainer_id.grid(row=0, column=0, padx=10, pady=10)

    name = ctk.CTkEntry(
        form, width=210, placeholder_text="Trainer Name"
    )
    name.grid(row=0, column=1, padx=10, pady=10)

    phone = ctk.CTkEntry(
        form, width=210, placeholder_text="Phone"
    )
    phone.grid(row=0, column=2, padx=10, pady=10)

    specialization = ctk.CTkEntry(
        form, width=210, placeholder_text="Specialization"
    )
    specialization.grid(row=1, column=0, padx=10, pady=10)

    experience = ctk.CTkEntry(
        form, width=210, placeholder_text="Experience (years)"
    )
    experience.grid(row=1, column=1, padx=10, pady=10)

    status = ctk.CTkComboBox(
        form,
        width=210,
        values=["active", "inactive"]
    )
    status.set("active")
    status.grid(row=1, column=2, padx=10, pady=10)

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

    def clear():

        trainer_id.delete(0, "end")
        name.delete(0, "end")
        phone.delete(0, "end")
        specialization.delete(0, "end")
        experience.delete(0, "end")
        status.set("active")

    def load():

        connection = get_connection()
        cursor = connection.cursor()

        try:

            cursor.execute("""
                SELECT
                    trainer_id,
                    name,
                    phone,
                    specialization,
                    experience,
                    join_date,
                    status
                FROM trainers
                ORDER BY id DESC
            """)

            records = cursor.fetchall()

            display.delete("1.0", "end")

            for row in records:

                display.insert(
                    "end",
                    f"""
Trainer ID    : {row[0]}
Name          : {row[1]}
Phone         : {row[2]}
Specialization: {row[3]}
Experience    : {row[4]} years
Join Date     : {row[5]}
Status        : {row[6]}
------------------------------------------------------------

"""
                )

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:
            connection.close()

    def add():

        tid = trainer_id.get().strip()
        trainer_name = name.get().strip()
        trainer_phone = phone.get().strip()
        spec = specialization.get().strip()
        exp = experience.get().strip() or "0"

        if not tid or not trainer_name or not trainer_phone or not spec:

            messagebox.showwarning(
                "Validation",
                "Trainer ID, name, phone and specialization are required."
            )
            return

        try:
            exp_value = int(exp)
        except ValueError:

            messagebox.showwarning(
                "Validation",
                "Experience must be a number."
            )
            return

        connection = get_connection()
        cursor = connection.cursor()

        try:

            cursor.execute("""
                INSERT INTO trainers
                (
                    trainer_id,
                    name,
                    phone,
                    specialization,
                    experience,
                    join_date,
                    status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                tid,
                trainer_name,
                trainer_phone,
                spec,
                exp_value,
                date.today().isoformat(),
                status.get()
            ))

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Trainer added successfully."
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

    def update():

        tid = trainer_id.get().strip()

        if not tid:
            messagebox.showwarning(
                "Validation",
                "Enter Trainer ID."
            )
            return

        try:
            exp_value = int(experience.get() or 0)
        except ValueError:

            messagebox.showwarning(
                "Validation",
                "Experience must be a number."
            )
            return

        connection = get_connection()
        cursor = connection.cursor()

        try:

            cursor.execute("""
                UPDATE trainers
                SET
                    name = ?,
                    phone = ?,
                    specialization = ?,
                    experience = ?,
                    status = ?
                WHERE trainer_id = ?
            """, (
                name.get().strip(),
                phone.get().strip(),
                specialization.get().strip(),
                exp_value,
                status.get(),
                tid
            ))

            connection.commit()

            if cursor.rowcount == 0:

                messagebox.showwarning(
                    "Not Found",
                    "Trainer ID does not exist."
                )

            else:

                messagebox.showinfo(
                    "Success",
                    "Trainer updated successfully."
                )

                load()

        finally:
            connection.close()

    def delete():

        tid = trainer_id.get().strip()

        if not tid:
            messagebox.showwarning(
                "Validation",
                "Enter Trainer ID."
            )
            return

        if not messagebox.askyesno(
            "Confirm Delete",
            f"Delete trainer {tid}?"
        ):
            return

        connection = get_connection()
        cursor = connection.cursor()

        try:

            cursor.execute("""
                DELETE FROM trainers
                WHERE trainer_id = ?
            """, (tid,))

            connection.commit()

            messagebox.showinfo(
                "Success",
                "Trainer deleted successfully."
            )

            clear()
            load()

        finally:
            connection.close()

    buttons = ctk.CTkFrame(window)
    buttons.pack(fill="x", padx=30, pady=10)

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