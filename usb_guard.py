import tkinter as tk
from tkinter import messagebox
from datetime import datetime
import psutil
import csv
import os

LOG_FILE = "usb_guard_log.csv"

class USBGuard:
    def __init__(self, root):
        self.root = root
        self.root.title("USB Guard - Security Monitor")
        self.root.geometry("800x500")
        self.root.configure(bg="#101820")

        self.known_devices = set()

        title = tk.Label(
            root,
            text="USB GUARD SECURITY MONITOR",
            font=("Arial", 20, "bold"),
            fg="#00ff99",
            bg="#101820"
        )
        title.pack(pady=15)

        self.status_label = tk.Label(
            root,
            text="Sistem izleniyor...",
            font=("Arial", 13),
            fg="white",
            bg="#101820"
        )
        self.status_label.pack()

        self.listbox = tk.Listbox(
            root,
            width=95,
            height=15,
            bg="#0b0f14",
            fg="#00ff99",
            font=("Consolas", 10)
        )
        self.listbox.pack(pady=20)

        btn_frame = tk.Frame(root, bg="#101820")
        btn_frame.pack()

        tk.Button(
            btn_frame,
            text="Manuel Tara",
            command=self.scan_usb,
            width=15
        ).grid(row=0, column=0, padx=10)

        tk.Button(
            btn_frame,
            text="Log Dosyasini Ac",
            command=self.open_log,
            width=15
        ).grid(row=0, column=1, padx=10)

        tk.Button(
            btn_frame,
            text="Cikis",
            command=root.quit,
            width=15
        ).grid(row=0, column=2, padx=10)

        self.create_log_file()
        self.known_devices = self.get_usb_devices()
        self.scan_usb()
        self.auto_check()

    def create_log_file(self):
        if not os.path.exists(LOG_FILE):
            with open(LOG_FILE, "w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow(["Tarih", "Islem", "Surucu", "Dosya Sistemi"])

    def get_usb_devices(self):
        devices = set()

        for partition in psutil.disk_partitions():
            drive = partition.device
            filesystem = partition.fstype

            if "removable" in partition.opts.lower() or drive:
                devices.add((drive, filesystem))

        return devices

    def scan_usb(self):
        self.listbox.delete(0, tk.END)

        devices = self.get_usb_devices()

        if not devices:
            self.listbox.insert(tk.END, "USB veya harici surucu bulunamadi.")
            return

        for drive, filesystem in devices:
            self.listbox.insert(
                tk.END,
                f"Surucu: {drive} | Dosya Sistemi: {filesystem}"
            )

    def auto_check(self):
        current_devices = self.get_usb_devices()

        added = current_devices - self.known_devices
        removed = self.known_devices - current_devices

        for drive, filesystem in added:
            self.log_event("USB TAKILDI", drive, filesystem)
            messagebox.showwarning(
                "USB Algilandi",
                f"Yeni USB/Surucu takildi!\n\nSurucu: {drive}"
            )

        for drive, filesystem in removed:
            self.log_event("USB CIKARILDI", drive, filesystem)

        if added or removed:
            self.scan_usb()

        self.known_devices = current_devices
        self.root.after(3000, self.auto_check)

    def log_event(self, action, drive, filesystem):
        now = datetime.now().strftime("%d.%m.%Y %H:%M:%S")

        with open(LOG_FILE, "a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow([now, action, drive, filesystem])

        self.listbox.insert(
            tk.END,
            f"[{now}] {action} -> {drive} | {filesystem}"
        )

    def open_log(self):
        if os.path.exists(LOG_FILE):
            os.startfile(LOG_FILE)
        else:
            messagebox.showinfo("Bilgi", "Log dosyasi bulunamadi.")

root = tk.Tk()
app = USBGuard(root)
root.mainloop()