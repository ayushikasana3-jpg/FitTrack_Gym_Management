import customtkinter as ctk
from tkinter import messagebox
import cv2
from datetime import datetime, date

from database.database import get_connection


def open_qr_attendance_window(parent):

    window = ctk.CTkToplevel(parent)
    window.title("FitTrack - QR Attendance")
    window.geometry("600x450")
    window.grab_set()

    title = ctk.CTkLabel(
        window,
        text="QR ATTENDANCE",
        font=("Arial", 28, "bold")
    )
    title.pack(pady=30)

    info = ctk.CTkLabel(
        window,
        text="Scan the member QR code",
        font=("Arial", 16)
    )
    info.pack(pady=10)

    status = ctk.CTkLabel(
        window,
        text="Scanner not started",
        font=("Arial", 16)
    )
    status.pack(pady=20)

    # -----------------------------------------------------
    # Process scanned Member ID
    # -----------------------------------------------------

    def process_member(member_id):

        member_id = member_id.strip()

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT member_id, name, membership_end, status
            FROM members
            WHERE member_id = ?
        """, (member_id,))

        member = cursor.fetchone()

        if not member:
            connection.close()

            messagebox.showerror(
                "Invalid QR",
                "Member ID was not found."
            )
            return

        member_id, name, membership_end, member_status = member

        today = date.today()

        # -------------------------------------------------
        # Membership expiry
        # -------------------------------------------------

        try:
            expiry_date = date.fromisoformat(membership_end)
        except ValueError:
            connection.close()

            messagebox.showerror(
                "Date Error",
                "Invalid membership end date."
            )
            return

        if expiry_date < today:

            cursor.execute("""
                UPDATE members
                SET status = 'expired'
                WHERE member_id = ?
            """, (member_id,))

            connection.commit()
            connection.close()

            messagebox.showwarning(
                "Membership Expired",
                f"{name}'s membership has expired."
            )
            return

        # -------------------------------------------------
        # Member status
        # -------------------------------------------------

        if member_status.lower() != "active":

            connection.close()

            messagebox.showwarning(
                "Attendance Denied",
                f"{name}'s status is {member_status}."
            )
            return

        # -------------------------------------------------
        # Duplicate attendance
        # -------------------------------------------------

        today_string = today.isoformat()

        cursor.execute("""
            SELECT id
            FROM attendance
            WHERE member_id = ?
            AND attendance_date = ?
        """, (member_id, today_string))

        existing = cursor.fetchone()

        if existing:

            connection.close()

            messagebox.showwarning(
                "Already Checked In",
                f"{name} has already checked in today."
            )
            return

        # -------------------------------------------------
        # Record attendance
        # -------------------------------------------------

        current_time = datetime.now().strftime("%H:%M:%S")

        cursor.execute("""
            INSERT INTO attendance
            (
                member_id,
                attendance_date,
                check_in,
                status
            )
            VALUES (?, ?, ?, ?)
        """, (
            member_id,
            today_string,
            current_time,
            "Present"
        ))

        connection.commit()
        connection.close()

        status.configure(
            text=f"✓ {name} checked in at {current_time}"
        )

        messagebox.showinfo(
            "Success",
            f"Attendance recorded!\n\n"
            f"Member: {name}\n"
            f"ID: {member_id}\n"
            f"Time: {current_time}"
        )

    # -----------------------------------------------------
    # Start Camera
    # -----------------------------------------------------

    def start_scanner():

        status.configure(
            text="Camera running... Press Q to close"
        )

        camera = cv2.VideoCapture(0)
        detector = cv2.QRCodeDetector()

        while True:

            success, frame = camera.read()

            if not success:
                break

            data, points, _ = detector.detectAndDecode(frame)

            if data:

                process_member(data)
                break

            cv2.imshow(
                "FitTrack QR Scanner - Press Q to close",
                frame
            )

            key = cv2.waitKey(1) & 0xFF

            if key == ord("q"):
                break

        camera.release()
        cv2.destroyAllWindows()

        status.configure(
            text="Scanner stopped"
        )

    # -----------------------------------------------------
    # Start Button
    # -----------------------------------------------------

    ctk.CTkButton(
        window,
        text="START SCANNER",
        width=220,
        height=50,
        font=("Arial", 16, "bold"),
        command=start_scanner
    ).pack(pady=20)

    # -----------------------------------------------------
    # Close Button
    # -----------------------------------------------------

    ctk.CTkButton(
        window,
        text="CLOSE",
        width=150,
        height=40,
        command=window.destroy
    ).pack(pady=10)