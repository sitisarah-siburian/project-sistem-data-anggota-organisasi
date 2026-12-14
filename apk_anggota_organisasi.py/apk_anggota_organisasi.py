import sqlite3
import sys
import tkinter as tk
from tkinter import messagebox

def wajib_login_demo():
    conn = sqlite3.connect("data_organisasi.db")
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    cur.execute(
        "INSERT OR IGNORE INTO users (email, password) VALUES (?, ?)",
        ("admin@localhost.com", "@dmin#123")
    )
    conn.commit()
    conn.close()

    login_berhasil = False
    login_win = tk.Tk()
    login_win.title("Login - Sistem Data Anggota Organisasi")
    login_win.geometry("350x220")
    login_win.resizable(False, False)

    tk.Label(login_win, text="Login Aplikasi", font=("Segoe UI", 13, "bold")).pack(pady=(15, 10))

    tk.Label(login_win, text="User / Email:").pack(anchor="w", padx=30)
    entry_email = tk.Entry(login_win)
    entry_email.pack(fill="x", padx=30, pady=(0, 8))

    tk.Label(login_win, text="Password:").pack(anchor="w", padx=30)
    entry_pass = tk.Entry(login_win, show="*")
    entry_pass.pack(fill="x", padx=30, pady=(0, 12))

    def cek_login():
        nonlocal login_berhasil
        email = entry_email.get().strip()
        password = entry_pass.get().strip()

        conn = sqlite3.connect("data_organisasi.db")
        cur = conn.cursor()
        cur.execute("SELECT 1 FROM users WHERE email = ? AND password = ?", (email, password))
        cocok = cur.fetchone()
        conn.close()

        if cocok:
            login_berhasil = True
            login_win.destroy()
        else:
            messagebox.showerror("Gagal", "User atau password salah!")

    tk.Button(login_win, text="Login", bg="#1D4ED8", fg="white", command=cek_login).pack(fill="x", padx=30)
    login_win.mainloop()

    if not login_berhasil:
        sys.exit()  # Tutup program jika jendela login disilang (X)

wajib_login_demo()
# --- KODE APLIKASI UTAMA ANDA LANJUT DI BAWAH SINI ---
import csv
import sqlite3
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

DB_NAME = "data_organisasi.db"


class ApkDataAnggotaOrganisasi:
    def __init__(self, root):
        self.root = root
        self.root.title("Aplikasi Data Anggota Organisasi (SQLite)")
        self.root.geometry("1040x600")
        self.root.configure(bg="#f1f5f9")

        self.selected_id = None
        self.init_db()
        self.isi_data_awal()
        self.atur_style()
        self.buat_tampilan()
        self.muat_data()

    def koneksi(self):
        return sqlite3.connect(DB_NAME)

    def init_db(self):
        with self.koneksi() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS anggota (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    kode_anggota TEXT NOT NULL UNIQUE,
                    nama TEXT NOT NULL,
                    divisi TEXT NOT NULL,
                    jabatan TEXT NOT NULL,
                    no_hp TEXT,
                    angkatan TEXT,
                    status TEXT NOT NULL
                )
            """)
            conn.commit()

    def isi_data_awal(self):
        with self.koneksi() as conn:
            jumlah = conn.execute("SELECT COUNT(*) FROM anggota").fetchone()[0]
            if jumlah == 0:
                contoh = [
                    ("ORG-001", "Siti Sarah Siburian", "Humas & Publikasi", "Koordinator", "081234567801", "2025", "Aktif"),
                    ("ORG-002", "Rahel", "Acara & Kegiatan", "Sekretaris", "081234567802", "2025", "Aktif"),
                    ("ORG-003", "Rachel", "Bendahara & Dana", "Bendahara", "081234567803", "2025", "Aktif"),
                    ("ORG-004", "Krisanti", "Kominfo & Media", "Anggota", "081234567804", "2025", "Aktif"),
                ]
                conn.executemany("""
                    INSERT INTO anggota (kode_anggota, nama, divisi, jabatan, no_hp, angkatan, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, contoh)
                conn.commit()

    def atur_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Org.Treeview",
            background="#ffffff",
            foreground="#0f172a",
            rowheight=26,
            fieldbackground="#ffffff",
            font=("Segoe UI", 9)
        )
        style.configure(
            "Org.Treeview.Heading",
            background="#e2e8f0",
            foreground="#0f172a",
            font=("Segoe UI", 9, "bold"),
            relief="flat"
        )
        style.map(
            "Org.Treeview",
            background=[("selected", "#bfdbfe")],
            foreground=[("selected", "#1e3a8a")]
        )

    def buat_tampilan(self):
        header = tk.Frame(self.root, bg="#0f172a", pady=12)
        header.pack(fill="x")

        tk.Label(
            header,
            text="SISTEM DATA ANGGOTA ORGANISASI",
            font=("Segoe UI", 15, "bold"),
            bg="#0f172a",
            fg="white"
        ).pack()

        tk.Label(
            header,
            text="Database Lokal SQLite (data_organisasi.db)",
            font=("Segoe UI", 9),
            bg="#0f172a",
            fg="#94a3b8"
        ).pack()

        container = tk.Frame(self.root, bg="#f1f5f9", padx=14, pady=12)
        container.pack(fill="both", expand=True)

        # Panel Form Input (Kiri)
        form_card = tk.LabelFrame(
            container,
            text=" Form Data Anggota ",
            font=("Segoe UI", 10, "bold"),
            bg="white",
            fg="#1e293b",
            padx=14,
            pady=12
        )
        form_card.pack(side="left", fill="y", padx=(0, 12))

        self.entry_kode = self._buat_input(form_card, "ID / NIM Anggota *")
        self.entry_nama = self._buat_input(form_card, "Nama Lengkap *")

        tk.Label(form_card, text="Divisi / Bidang *", bg="white", fg="#334155", anchor="w").pack(fill="x")
        self.combo_divisi = ttk.Combobox(
            form_card,
            values=[
                "Inti / BPH",
                "Humas & Publikasi",
                "Acara & Kegiatan",
                "Kominfo & Media",
                "Bendahara & Dana",
                "Kaderisasi & SDM",
                "Perlengkapan"
            ],
            width=27
        )
        self.combo_divisi.set("Humas & Publikasi")
        self.combo_divisi.pack(fill="x", pady=(2, 8))

        tk.Label(form_card, text="Jabatan *", bg="white", fg="#334155", anchor="w").pack(fill="x")
        self.combo_jabatan = ttk.Combobox(
            form_card,
            values=["Ketua", "Wakil Ketua", "Sekretaris", "Bendahara", "Koordinator", "Anggota"],
            width=27
        )
        self.combo_jabatan.set("Anggota")
        self.combo_jabatan.pack(fill="x", pady=(2, 8))

        self.entry_hp = self._buat_input(form_card, "No. HP / WhatsApp")
        self.entry_angkatan = self._buat_input(form_card, "Angkatan / Periode", default="2025/2026")

        tk.Label(form_card, text="Status Keanggotaan", bg="white", fg="#334155", anchor="w").pack(fill="x")
        self.combo_status = ttk.Combobox(
            form_card,
            values=["Aktif", "Nonaktif", "Alumni"],
            state="readonly",
            width=27
        )
        self.combo_status.set("Aktif")
        self.combo_status.pack(fill="x", pady=(2, 14))

        btn_grid = tk.Frame(form_card, bg="white")
        btn_grid.pack(fill="x")

        tk.Button(
            btn_grid, text="Simpan Baru", bg="#16a34a", fg="white",
            font=("Segoe UI", 9, "bold"), relief="flat", pady=5,
            command=self.tambah_data
        ).grid(row=0, column=0, padx=3, pady=3, sticky="ew")

        tk.Button(
            btn_grid, text="Update Data", bg="#2563eb", fg="white",
            font=("Segoe UI", 9, "bold"), relief="flat", pady=5,
            command=self.update_data
        ).grid(row=0, column=1, padx=3, pady=3, sticky="ew")

        tk.Button(
            btn_grid, text="Hapus Data", bg="#dc2626", fg="white",
            font=("Segoe UI", 9, "bold"), relief="flat", pady=5,
            command=self.hapus_data
        ).grid(row=1, column=0, padx=3, pady=3, sticky="ew")

        tk.Button(
            btn_grid, text="Reset Form", bg="#64748b", fg="white",
            font=("Segoe UI", 9, "bold"), relief="flat", pady=5,
            command=self.bersihkan_form
        ).grid(row=1, column=1, padx=3, pady=3, sticky="ew")

        btn_grid.columnconfigure(0, weight=1)
        btn_grid.columnconfigure(1, weight=1)

        # Panel Kanan (Filter, Tabel, Ekspor)
        right_panel = tk.Frame(container, bg="#f1f5f9")
        right_panel.pack(side="right", fill="both", expand=True)

        top_bar = tk.Frame(right_panel, bg="white", padx=10, pady=8)
        top_bar.pack(fill="x", pady=(0, 8))

        tk.Label(top_bar, text="Cari:", bg="white", font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 6))
        self.entry_cari = tk.Entry(top_bar, width=26)
        self.entry_cari.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.entry_cari.bind("<KeyRelease>", lambda e: self.muat_data())

        tk.Label(top_bar, text="Status:", bg="white", font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 6))
        self.filter_status = ttk.Combobox(
            top_bar,
            values=["Semua", "Aktif", "Nonaktif", "Alumni"],
            state="readonly",
            width=11
        )
        self.filter_status.set("Semua")
        self.filter_status.pack(side="left", padx=(0, 8))
        self.filter_status.bind("<<ComboboxSelected>>", lambda e: self.muat_data())

        tk.Button(
            top_bar, text="Ekspor CSV", bg="#0f766e", fg="white",
            font=("Segoe UI", 9, "bold"), relief="flat", padx=10, pady=2,
            command=self.ekspor_csv
        ).pack(side="right")

        table_frame = tk.Frame(right_panel, bg="white")
        table_frame.pack(fill="both", expand=True)

        kolom = ("id", "kode", "nama", "divisi", "jabatan", "hp", "angkatan", "status")
        self.tabel = ttk.Treeview(table_frame, columns=kolom, show="headings", style="Org.Treeview")

        konfig_kolom = {
            "id": ("No", 42, "center"),
            "kode": ("ID/NIM", 85, "center"),
            "nama": ("Nama Lengkap", 165, "w"),
            "divisi": ("Divisi", 135, "w"),
            "jabatan": ("Jabatan", 105, "w"),
            "hp": ("No. HP", 110, "w"),
            "angkatan": ("Angkatan", 85, "center"),
            "status": ("Status", 75, "center"),
        }

        for col, (judul, lebar, rata) in konfig_kolom.items():
            self.tabel.heading(col, text=judul)
            self.tabel.column(col, width=lebar, anchor=rata)

        scroll_y = ttk.Scrollbar(table_frame, orient="vertical", command=self.tabel.yview)
        scroll_x = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tabel.xview)
        self.tabel.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

        scroll_y.pack(side="right", fill="y")
        scroll_x.pack(side="bottom", fill="x")
        self.tabel.pack(fill="both", expand=True)
        self.tabel.bind("<<TreeviewSelect>>", self.pilih_baris)

        self.label_total = tk.Label(
            right_panel,
            text="Total Anggota: 0",
            bg="#f1f5f9",
            fg="#334155",
            font=("Segoe UI", 9, "bold"),
            anchor="w"
        )
        self.label_total.pack(fill="x", pady=(6, 0))

    def _buat_input(self, parent, label_teks, default=""):
        tk.Label(parent, text=label_teks, bg="white", fg="#334155", anchor="w").pack(fill="x")
        entry = tk.Entry(parent, width=30)
        if default:
            entry.insert(0, default)
        entry.pack(fill="x", pady=(2, 8))
        return entry

    def muat_data(self):
        keyword = self.entry_cari.get().strip()
        status_pilih = self.filter_status.get()

        for item in self.tabel.get_children():
            self.tabel.delete(item)

        query = """
            SELECT id, kode_anggota, nama, divisi, jabatan, no_hp, angkatan, status
            FROM anggota
            WHERE 1=1
        """
        params = []

        if keyword:
            pola = f"%{keyword}%"
            query += " AND (kode_anggota LIKE ? OR nama LIKE ? OR divisi LIKE ? OR jabatan LIKE ?)"
            params.extend([pola, pola, pola, pola])

        if status_pilih != "Semua":
            query += " AND status = ?"
            params.append(status_pilih)

        query += " ORDER BY id ASC"

        with self.koneksi() as conn:
            rows = conn.execute(query, params).fetchall()

        for r in rows:
            self.tabel.insert("", "end", values=r)

        self.label_total.config(text=f"Total Data Ditampilkan: {len(rows)} anggota")

    def tambah_data(self):
        kode = self.entry_kode.get().strip()
        nama = self.entry_nama.get().strip()
        divisi = self.combo_divisi.get().strip()
        jabatan = self.combo_jabatan.get().strip()
        hp = self.entry_hp.get().strip()
        angkatan = self.entry_angkatan.get().strip()
        status = self.combo_status.get().strip()

        if not kode or not nama or not divisi or not jabatan:
            messagebox.showwarning("Data Belum Lengkap", "ID/NIM, Nama Lengkap, Divisi, dan Jabatan wajib diisi.")
            return

        try:
            with self.koneksi() as conn:
                conn.execute("""
                    INSERT INTO anggota (kode_anggota, nama, divisi, jabatan, no_hp, angkatan, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (kode, nama, divisi, jabatan, hp, angkatan, status))
                conn.commit()
            messagebox.showinfo("Berhasil", f"Data '{nama}' berhasil ditambahkan.")
            self.bersihkan_form()
            self.muat_data()
        except sqlite3.IntegrityError:
            messagebox.showerror("Duplikat ID", f"ID/NIM '{kode}' sudah terdaftar di database.")

    def pilih_baris(self, event):
        terpilih = self.tabel.selection()
        if not terpilih:
            return
        data = self.tabel.item(terpilih[0], "values")
        self.selected_id = data[0]

        self.entry_kode.delete(0, tk.END)
        self.entry_kode.insert(0, data[1])

        self.entry_nama.delete(0, tk.END)
        self.entry_nama.insert(0, data[2])

        self.combo_divisi.set(data[3])
        self.combo_jabatan.set(data[4])

        self.entry_hp.delete(0, tk.END)
        self.entry_hp.insert(0, data[5])

        self.entry_angkatan.delete(0, tk.END)
        self.entry_angkatan.insert(0, data[6])

        self.combo_status.set(data[7])

    def update_data(self):
        if not self.selected_id:
            messagebox.showwarning("Pilih Data", "Klik salah satu baris pada tabel terlebih dahulu.")
            return

        kode = self.entry_kode.get().strip()
        nama = self.entry_nama.get().strip()
        divisi = self.combo_divisi.get().strip()
        jabatan = self.combo_jabatan.get().strip()
        hp = self.entry_hp.get().strip()
        angkatan = self.entry_angkatan.get().strip()
        status = self.combo_status.get().strip()

        if not kode or not nama or not divisi or not jabatan:
            messagebox.showwarning("Data Belum Lengkap", "ID/NIM, Nama Lengkap, Divisi, dan Jabatan wajib diisi.")
            return

        try:
            with self.koneksi() as conn:
                conn.execute("""
                    UPDATE anggota
                    SET kode_anggota = ?, nama = ?, divisi = ?, jabatan = ?, no_hp = ?, angkatan = ?, status = ?
                    WHERE id = ?
                """, (kode, nama, divisi, jabatan, hp, angkatan, status, self.selected_id))
                conn.commit()
            messagebox.showinfo("Berhasil", "Data anggota berhasil diperbarui.")
            self.bersihkan_form()
            self.muat_data()
        except sqlite3.IntegrityError:
            messagebox.showerror("Duplikat ID", f"ID/NIM '{kode}' sudah dipakai anggota lain.")

    def hapus_data(self):
        if not self.selected_id:
            messagebox.showwarning("Pilih Data", "Klik salah satu baris pada tabel yang ingin dihapus.")
            return

        if messagebox.askyesno("Konfirmasi Hapus", "Yakin ingin menghapus data anggota ini?"):
            with self.koneksi() as conn:
                conn.execute("DELETE FROM anggota WHERE id = ?", (self.selected_id,))
                conn.commit()
            messagebox.showinfo("Terhapus", "Data anggota berhasil dihapus.")
            self.bersihkan_form()
            self.muat_data()

    def bersihkan_form(self):
        self.selected_id = None
        self.entry_kode.delete(0, tk.END)
        self.entry_nama.delete(0, tk.END)
        self.combo_divisi.set("Humas & Publikasi")
        self.combo_jabatan.set("Anggota")
        self.entry_hp.delete(0, tk.END)
        self.entry_angkatan.delete(0, tk.END)
        self.entry_angkatan.insert(0, "2025/2026")
        self.combo_status.set("Aktif")
        self.tabel.selection_remove(self.tabel.selection())

    def ekspor_csv(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV File", "*.csv")],
            initialfile="laporan_anggota_organisasi.csv"
        )
        if not file_path:
            return

        with self.koneksi() as conn:
            rows = conn.execute("""
                SELECT id, kode_anggota, nama, divisi, jabatan, no_hp, angkatan, status
                FROM anggota
                ORDER BY id ASC
            """).fetchall()

        with open(file_path, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["No", "ID/NIM", "Nama Lengkap", "Divisi", "Jabatan", "No. HP", "Angkatan", "Status"])
            writer.writerows(rows)

        messagebox.showinfo("Ekspor Selesai", f"Data berhasil diekspor ke:\n{file_path}")


if __name__ == "__main__":
    root = tk.Tk()
    app = ApkDataAnggotaOrganisasi(root)
    root.mainloop()