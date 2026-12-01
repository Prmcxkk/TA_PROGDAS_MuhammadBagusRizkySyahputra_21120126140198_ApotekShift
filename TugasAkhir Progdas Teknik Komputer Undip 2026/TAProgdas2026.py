import os
import tkinter as tk
from tkinter import ttk, messagebox
from abc import ABC, abstractmethod
from datetime import datetime


# MODUL 1 : VARIABEL, TIPE DATA, DAN ARRAY
# Konstanta konfigurasi (int, str) dan data awal obat (array/list)
NAMA_APLIKASI = "ApotekShift"
KAPASITAS_ANTREAN = 10                          # int  : jumlah maksimal resep dalam antrean
KAPASITAS_STACK = 50                            # int  : jumlah maksimal riwayat revisi
BATAS_STOK_MENIPIS = 10                         # int  : stok <= nilai ini dianggap menipis
BATAS_DISKON_1 = 100000                         # int  : total >= ini diskon tingkat 1
BATAS_DISKON_2 = 250000                         # int  : total >= ini diskon tingkat 2
PERSEN_DISKON_1 = 5                             # int  : persen diskon tingkat 1
PERSEN_DISKON_2 = 10                            # int  : persen diskon tingkat 2
BIAYA_JASA_OBAT_KERAS = 1000                    # int  : biaya jasa per baris obat keras
DAFTAR_SHIFT = ["Pagi", "Siang", "Malam"]       # array of string
DAFTAR_SATUAN = ["strip", "botol", "tube", "sachet", "kapsul", "tablet", "pcs"]
DAFTAR_KATEGORI = ["Bebas", "Keras"]

try:
    FOLDER_PROGRAM = os.path.dirname(os.path.abspath(__file__))
except NameError:               # jika dijalankan dari mode interaktif
    FOLDER_PROGRAM = os.getcwd()
FILE_RIWAYAT = os.path.join(FOLDER_PROGRAM, "riwayat_transaksi.txt")

# Array 2 dimensi: (kode, nama, kategori, harga, stok, satuan)
DATA_OBAT_AWAL = [
    ("OBT001", "Paracetamol 500 mg",   "Bebas", 5000,  50, "strip"),
    ("OBT002", "Amoxicillin 500 mg",   "Keras", 12000, 30, "strip"),
    ("OBT003", "Vitamin C 500 mg",     "Bebas", 8000,  40, "botol"),
    ("OBT004", "Antasida Doen",        "Bebas", 4000,   8, "strip"),
    ("OBT005", "Ciprofloxacin 500 mg", "Keras", 20000, 15, "strip"),
    ("OBT006", "Cetirizine 10 mg",     "Bebas", 6000,  25, "strip"),
    ("OBT007", "Omeprazole 20 mg",     "Keras", 15000, 12, "strip"),
    ("OBT008", "Sirup Batuk OBH",      "Bebas", 18000, 20, "botol"),
]


# MODUL 4 : FUNCTION
# Fungsi-fungsi pendukung yang berdiri sendiri (bukan method class)
def format_rupiah(angka):
    """Mengubah angka 12500 menjadi 'Rp 12.500'."""
    return "Rp " + f"{angka:,.0f}".replace(",", ".")


def hitung_total_kotor(daftar_item):
    """MODUL 3 (perulangan for): menjumlahkan subtotal semua item."""
    total = 0
    for item in daftar_item:
        total += item.hitung_subtotal()
    return total


def hitung_diskon(total_kotor):
    """MODUL 2 (percabangan if/elif/else): menentukan diskon bertingkat.
    Mengembalikan (persen, nominal_diskon)."""
    if total_kotor >= BATAS_DISKON_2:
        persen = PERSEN_DISKON_2
    elif total_kotor >= BATAS_DISKON_1:
        persen = PERSEN_DISKON_1
    else:
        persen = 0
    nominal = total_kotor * persen // 100
    return persen, nominal


def tentukan_shift_otomatis():
    """MODUL 2: shift default berdasarkan jam sekarang."""
    jam = datetime.now().hour
    if 7 <= jam < 14:
        return "Pagi"
    elif 14 <= jam < 21:
        return "Siang"
    else:
        return "Malam"


def gabung_item(daftar_item, obat, jumlah):
    """MODUL 3 (perulangan + percabangan): jika obat sudah ada di daftar,
    jumlahnya digabung; jika belum, ditambahkan sebagai baris baru."""
    for item in daftar_item:
        if item.obat.get_kode() == obat.get_kode():
            item.set_jumlah(item.get_jumlah() + jumlah)
            return
    daftar_item.append(ItemResep(obat, jumlah))


# MODUL 5 & 6 : OOP (class, constructor, encapsulation, abstraction,
#               inheritance, polymorphism, getter/setter)
class ApotekError(Exception):
    """Error khusus aplikasi; pesannya langsung ditampilkan ke pengguna."""
    pass


class Obat(ABC):
    """ABSTRACTION : kelas abstrak (blueprint) untuk semua jenis obat.
    ENCAPSULATION  : atribut bersifat private (diawali __), akses lewat
                     getter dan setter yang memvalidasi nilai."""

    def __init__(self, kode, nama, harga, stok, satuan):   # constructor
        self.__kode = kode
        self.__nama = nama
        self.__satuan = satuan
        self.__harga = 0
        self.__stok = 0
        self.set_harga(harga)
        self.set_stok(stok)

    # ---- getter ----
    def get_kode(self):
        return self.__kode

    def get_nama(self):
        return self.__nama

    def get_satuan(self):
        return self.__satuan

    def get_harga(self):
        return self.__harga

    def get_stok(self):
        return self.__stok

    # ---- setter (dengan validasi) ----
    def set_harga(self, harga):
        if harga <= 0:
            raise ApotekError("Harga obat harus lebih dari 0.")
        self.__harga = harga

    def set_stok(self, stok):
        if stok < 0:
            raise ApotekError("Stok tidak boleh negatif.")
        self.__stok = stok

    def kurangi_stok(self, jumlah):
        if jumlah > self.__stok:
            raise ApotekError(
                f"Stok {self.__nama} tidak cukup "
                f"(butuh {jumlah}, tersedia {self.__stok})."
            )
        self.__stok -= jumlah

    def tambah_stok(self, jumlah):
        self.__stok += jumlah

    def status_stok(self):
        """MODUL 2: peringatan stok menipis."""
        if self.__stok == 0:
            return "HABIS"
        elif self.__stok <= BATAS_STOK_MENIPIS:
            return "MENIPIS"
        else:
            return "AMAN"

    # ---- method abstrak: wajib di-override oleh subclass ----
    @abstractmethod
    def hitung_subtotal(self, jumlah):
        pass

    @abstractmethod
    def get_kategori(self):
        pass

    @abstractmethod
    def butuh_dokter(self):
        pass


class ObatBebas(Obat):
    """INHERITANCE : subclass dari Obat."""

    def hitung_subtotal(self, jumlah):      # POLYMORPHISM (override)
        return self.get_harga() * jumlah

    def get_kategori(self):
        return "Bebas"

    def butuh_dokter(self):
        return False


class ObatKeras(Obat):
    """INHERITANCE : subclass dari Obat. Perlu resep dokter + biaya jasa."""

    def hitung_subtotal(self, jumlah):      # POLYMORPHISM (override)
        return self.get_harga() * jumlah + BIAYA_JASA_OBAT_KERAS

    def get_kategori(self):
        return "Keras"

    def butuh_dokter(self):
        return True


def buat_obat(kode, nama, kategori, harga, stok, satuan):
    """MODUL 2 + 4: pabrik objek, memilih subclass sesuai kategori."""
    if kategori == "Keras":
        return ObatKeras(kode, nama, harga, stok, satuan)
    else:
        return ObatBebas(kode, nama, harga, stok, satuan)


class ItemResep:
    """Satu baris pada resep: obat + jumlah."""

    def __init__(self, obat, jumlah):
        self.obat = obat
        self.__jumlah = 0
        self.set_jumlah(jumlah)

    def get_jumlah(self):
        return self.__jumlah

    def set_jumlah(self, jumlah):
        if jumlah <= 0:
            raise ApotekError("Jumlah obat harus lebih dari 0.")
        self.__jumlah = jumlah

    def hitung_subtotal(self):
        # polymorphism: cara hitung ditentukan oleh jenis obatnya
        return self.obat.hitung_subtotal(self.__jumlah)


class Resep:
    """Satu resep pasien yang berisi banyak ItemResep (list/array)."""

    def __init__(self, nomor, pasien, dokter, shift):
        self.nomor = nomor
        self.pasien = pasien
        self.dokter = dokter
        self.shift = shift
        self.items = []                 # array of ItemResep
        self.waktu = datetime.now()

    def tambah_item(self, obat, jumlah):
        gabung_item(self.items, obat, jumlah)

    def jumlah_item(self):
        return len(self.items)

    def hitung_total_kotor(self):
        return hitung_total_kotor(self.items)

    def hitung_diskon(self):
        return hitung_diskon(self.hitung_total_kotor())

    def hitung_total_bayar(self):
        return self.hitung_total_kotor() - self.hitung_diskon()[1]

    def ringkasan(self):
        """Teks struk singkat (perulangan for + format string)."""
        persen, diskon = self.hitung_diskon()
        baris = [
            f"No. Resep : {self.nomor}",
            f"Pasien    : {self.pasien}",
            f"Dokter    : {self.dokter if self.dokter else '-'}",
            f"Shift     : {self.shift}",
            "-" * 46,
        ]
        for item in self.items:
            baris.append(
                f"{item.obat.get_nama()} x{item.get_jumlah()}  "
                f"= {format_rupiah(item.hitung_subtotal())}"
            )
        baris.append("-" * 46)
        baris.append(f"Subtotal    : {format_rupiah(self.hitung_total_kotor())}")
        baris.append(f"Diskon {persen}%  : {format_rupiah(diskon)}")
        baris.append(f"TOTAL BAYAR : {format_rupiah(self.hitung_total_bayar())}")
        return "\n".join(baris)


class AksiRevisi:
    """Satu catatan aksi yang disimpan di stack (bahan untuk undo)."""

    def __init__(self, jenis, resep):
        self.jenis = jenis              # "TAMBAH" atau "PROSES"
        self.resep = resep
        self.waktu = datetime.now()


# MODUL 7 : STRUKTUR DATA QUEUE DAN STACK (berbasis array)
class AntreanPeracikan:
    """QUEUE circular array, prinsip FIFO (First In First Out).
    Variabel penting sesuai modul: front, rear, count, capacity."""

    def __init__(self, kapasitas):
        self.__kapasitas = kapasitas
        self.__data = [None] * kapasitas        # array penyimpan resep
        self.__front = 0
        self.__rear = -1
        self.__count = 0

    def get_kapasitas(self):
        return self.__kapasitas

    def hitung(self):
        return self.__count

    def isEmpty(self):
        return self.__count == 0

    def isFull(self):
        return self.__count >= self.__kapasitas

    def enqueue(self, resep):
        if self.isFull():
            raise ApotekError("Antrean peracikan penuh!")
        self.__rear = (self.__rear + 1) % self.__kapasitas
        self.__data[self.__rear] = resep
        self.__count += 1

    def dequeue(self):
        if self.isEmpty():
            raise ApotekError("Antrean peracikan kosong!")
        resep = self.__data[self.__front]
        self.__data[self.__front] = None
        self.__front = (self.__front + 1) % self.__kapasitas
        self.__count -= 1
        return resep

    def peek(self):
        if self.isEmpty():
            return None
        return self.__data[self.__front]

    # --- dua operasi tambahan agar fitur UNDO bisa mengembalikan keadaan ---
    def sisipkan_depan(self, resep):
        """Mengembalikan resep yang sudah diracik ke posisi paling depan."""
        if self.isFull():
            raise ApotekError("Antrean penuh, tidak bisa membatalkan racikan.")
        self.__front = (self.__front - 1) % self.__kapasitas
        self.__data[self.__front] = resep
        self.__count += 1

    def hapus_belakang(self):
        """Menarik kembali resep yang paling akhir masuk antrean."""
        if self.isEmpty():
            raise ApotekError("Antrean kosong!")
        resep = self.__data[self.__rear]
        self.__data[self.__rear] = None
        self.__rear = (self.__rear - 1) % self.__kapasitas
        self.__count -= 1
        return resep

    def daftar(self):
        """Isi antrean dari depan ke belakang (perulangan for)."""
        hasil = []
        for i in range(self.__count):
            hasil.append(self.__data[(self.__front + i) % self.__kapasitas])
        return hasil


class StackRevisi:
    """STACK array, prinsip LIFO (Last In First Out).
    Menyimpan riwayat aksi supaya aksi paling baru dibatalkan lebih dulu."""

    def __init__(self, kapasitas):
        self.__kapasitas = kapasitas
        self.__data = [None] * kapasitas
        self.__top = -1

    def isEmpty(self):
        return self.__top == -1

    def isFull(self):
        return self.__top == self.__kapasitas - 1

    def hitung(self):
        return self.__top + 1

    def push(self, aksi):
        if self.isFull():
            raise ApotekError("Riwayat revisi penuh!")
        self.__top += 1
        self.__data[self.__top] = aksi

    def pop(self):
        if self.isEmpty():
            raise ApotekError("Tidak ada aksi yang bisa dibatalkan.")
        aksi = self.__data[self.__top]
        self.__data[self.__top] = None
        self.__top -= 1
        return aksi

    def peek(self):
        if self.isEmpty():
            return None
        return self.__data[self.__top]

    def daftar(self):
        """Isi stack dari TOP (terbaru) ke dasar (terlama)."""
        hasil = []
        i = self.__top
        while i >= 0:                   # perulangan while
            hasil.append(self.__data[i])
            i -= 1
        return hasil


# LOGIKA APLIKASI (tanpa GUI) : menghubungkan semua kelas di atas
class ApotekService:
    def __init__(self):
        self.daftar_obat = []                       # array of Obat
        for kode, nama, kategori, harga, stok, satuan in DATA_OBAT_AWAL:
            self.daftar_obat.append(buat_obat(kode, nama, kategori, harga, stok, satuan))
        self.antrean = AntreanPeracikan(KAPASITAS_ANTREAN)
        self.stack = StackRevisi(KAPASITAS_STACK)
        self.nomor_berikutnya = 1
        self.shift = tentukan_shift_otomatis()
        self._tulis_baris(f"=== SESI BARU | Shift {self.shift} ===")

    # ---------- util ----------
    def nomor_resep_berikutnya(self):
        return f"R{self.nomor_berikutnya:03d}"

    def cari_obat(self, kode):
        for obat in self.daftar_obat:
            if obat.get_kode() == kode:
                return obat
        return None

    def cari_obat_dari_teks(self, teks):
        """Mencocokkan teks yang diketik pengguna dengan obat yang sudah ada
        (berdasarkan kode, nama, atau teks lengkap di dropdown). None jika tidak ada."""
        t = teks.strip().lower()
        if t == "":
            return None
        for obat in self.daftar_obat:
            if t == obat.get_kode().lower() or t == obat.get_nama().lower():
                return obat
            if t.startswith(obat.get_kode().lower() + " - "):
                return obat
        return None

    def buat_kode_baru(self):
        """MODUL 3 (while): cari kode OBTxxx berikutnya yang belum dipakai."""
        nomor = len(self.daftar_obat) + 1
        while self.cari_obat(f"OBT{nomor:03d}") is not None:
            nomor += 1
        return f"OBT{nomor:03d}"

    def tambah_obat_baru(self, nama, kategori, harga, stok, satuan):
        """Menambah obat baru ke daftar obat (input manual dari pengguna)."""
        nama = nama.strip()
        if nama == "":
            raise ApotekError("Nama obat wajib diisi.")
        for obat in self.daftar_obat:
            if obat.get_nama().lower() == nama.lower():
                raise ApotekError(f"Obat '{nama}' sudah ada di daftar ({obat.get_kode()}).")
        if kategori not in DAFTAR_KATEGORI:
            raise ApotekError("Kategori harus Bebas atau Keras.")
        if satuan.strip() == "":
            raise ApotekError("Satuan wajib diisi.")
        kode = self.buat_kode_baru()
        obat = buat_obat(kode, nama, kategori, harga, stok, satuan.strip())  # setter memvalidasi harga/stok
        self.daftar_obat.append(obat)
        self._tulis_baris(
            f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | OBAT-BARU    | {kode} | {nama} | "
            f"{kategori} | {format_rupiah(harga)} | stok {stok} {satuan.strip()}")
        return obat

    def obat_stok_bermasalah(self):
        """Daftar obat yang stoknya menipis/habis (untuk peringatan)."""
        hasil = []
        for obat in self.daftar_obat:
            if obat.status_stok() != "AMAN":
                hasil.append(obat)
        return hasil

    # ---------- file riwayat ----------
    def _tulis_baris(self, teks):
        try:
            with open(FILE_RIWAYAT, "a", encoding="utf-8") as f:
                f.write(teks + "\n")
        except OSError as e:
            print("Peringatan: gagal menulis riwayat:", e)

    def _catat(self, jenis, resep, keterangan=""):
        waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._tulis_baris(
            f"{waktu} | {jenis:<11} | {resep.nomor} | {resep.pasien} | "
            f"Shift {self.shift} | {keterangan}"
        )

    def baca_riwayat(self):
        if not os.path.exists(FILE_RIWAYAT):
            return []
        try:
            with open(FILE_RIWAYAT, "r", encoding="utf-8") as f:
                return f.read().splitlines()
        except OSError:
            return []

    def catat_penutup(self):
        self._tulis_baris("=== SESI SELESAI ===")

    # ---------- fitur utama ----------
    def siapkan_item(self, keranjang, obat, jumlah):
        """Validasi lalu masukkan item ke keranjang resep sementara."""
        if jumlah <= 0:
            raise ApotekError("Jumlah harus lebih dari 0.")
        sudah_ada = 0
        for item in keranjang:
            if item.obat.get_kode() == obat.get_kode():
                sudah_ada = item.get_jumlah()
        if sudah_ada + jumlah > obat.get_stok():
            raise ApotekError(
                f"Stok {obat.get_nama()} hanya {obat.get_stok()} "
                f"(di resep sudah {sudah_ada})."
            )
        gabung_item(keranjang, obat, jumlah)

    def tambah_resep(self, pasien, dokter, keranjang):
        """ENQUEUE resep ke antrean + PUSH aksi ke stack."""
        if pasien == "":
            raise ApotekError("Nama pasien wajib diisi.")
        if len(keranjang) == 0:
            raise ApotekError("Resep belum berisi obat.")
        perlu_dokter = False
        for item in keranjang:
            if item.obat.butuh_dokter():
                perlu_dokter = True
        if perlu_dokter and dokter == "":
            raise ApotekError("Resep memuat obat keras, nama dokter wajib diisi.")
        if self.antrean.isFull():
            raise ApotekError("Antrean peracikan penuh, proses resep terdepan dulu.")
        if self.stack.isFull():
            raise ApotekError("Riwayat revisi penuh.")

        resep = Resep(self.nomor_resep_berikutnya(), pasien, dokter, self.shift)
        for item in keranjang:
            resep.tambah_item(item.obat, item.get_jumlah())
        self.antrean.enqueue(resep)
        self.stack.push(AksiRevisi("TAMBAH", resep))
        self.nomor_berikutnya += 1
        self._catat("TAMBAH", resep, f"{resep.jumlah_item()} item, {format_rupiah(resep.hitung_total_bayar())}")
        return resep

    def proses_resep(self):
        """DEQUEUE resep terdepan (FIFO), kurangi stok, PUSH aksi ke stack."""
        if self.antrean.isEmpty():
            raise ApotekError("Antrean peracikan kosong.")
        if self.stack.isFull():
            raise ApotekError("Riwayat revisi penuh.")
        resep = self.antrean.peek()

        kurang = []
        for item in resep.items:
            if item.obat.get_stok() < item.get_jumlah():
                kurang.append(
                    f"{item.obat.get_nama()} (butuh {item.get_jumlah()}, "
                    f"stok {item.obat.get_stok()})"
                )
        if len(kurang) > 0:
            raise ApotekError("Resep belum bisa diracik, stok tidak cukup:\n- " + "\n- ".join(kurang))

        self.antrean.dequeue()
        peringatan = []
        for item in resep.items:
            item.obat.kurangi_stok(item.get_jumlah())
            status = item.obat.status_stok()
            if status != "AMAN":
                peringatan.append(f"{item.obat.get_nama()} {status} (sisa {item.obat.get_stok()})")
        self.stack.push(AksiRevisi("PROSES", resep))
        self._catat("PROSES", resep, f"diracik, total {format_rupiah(resep.hitung_total_bayar())}")
        return resep, peringatan

    def aksi_terakhir(self):
        return self.stack.peek()

    def undo(self):
        """POP aksi terakhir dari stack lalu kembalikan keadaan sebelumnya."""
        aksi = self.stack.pop()
        resep = aksi.resep
        if aksi.jenis == "TAMBAH":
            self.antrean.hapus_belakang()
            self.nomor_berikutnya -= 1
            self._catat("UNDO-TAMBAH", resep, "resep ditarik dari antrean")
            return f"Resep {resep.nomor} atas nama {resep.pasien} dibatalkan dari antrean."
        else:
            for item in resep.items:
                item.obat.tambah_stok(item.get_jumlah())
            self.antrean.sisipkan_depan(resep)
            self._catat("UNDO-PROSES", resep, "stok dikembalikan, resep kembali ke depan antrean")
            return (f"Peracikan resep {resep.nomor} dibatalkan. Stok dikembalikan "
                    f"dan resep kembali ke posisi terdepan antrean.")


# MODUL 8 : GUI (tkinter)
class ApotekShiftApp:
    def __init__(self, root, service):
        self.root = root
        self.service = service
        self.keranjang = []             # array ItemResep untuk resep yang sedang diinput

        root.title("ApotekShift - Manajemen Resep & Antrean Peracikan")
        root.geometry("1120x740")
        root.minsize(1000, 680)
        root.protocol("WM_DELETE_WINDOW", self.tutup_aplikasi)

        style = ttk.Style()
        if "clam" in style.theme_names():
            style.theme_use("clam")

        self.buat_header()
        self.buat_body()
        self.refresh_semua()

    # ---------------- pembangunan tampilan ----------------
    def buat_tree(self, parent, kolom, lebar, tinggi):
        """Membuat Treeview + scrollbar. kolom: list (id, judul)."""
        frame = ttk.Frame(parent)
        ids = []
        for kid, _ in kolom:
            ids.append(kid)
        tree = ttk.Treeview(frame, columns=ids, show="headings", height=tinggi)
        for i in range(len(kolom)):
            tree.heading(kolom[i][0], text=kolom[i][1])
            tree.column(kolom[i][0], width=lebar[i], anchor="w")
        sb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        return frame, tree

    def buat_header(self):
        header = tk.Frame(self.root, bg="#33b333")
        header.pack(fill="x")
        tk.Label(header, text="ApotekShift", bg="#33b333", fg="white",
                 font=("Segoe UI", 16, "bold")).pack(side="left", padx=12, pady=8)
        tk.Label(header, text="Manajemen Resep Obat, Antrean Peracikan & Log Revisi",
                 bg="#33b333", fg="#dbeafe", font=("Segoe UI", 10)).pack(side="left")

        self.var_shift = tk.StringVar(value=self.service.shift)
        combo_shift = ttk.Combobox(header, textvariable=self.var_shift,
                                   values=DAFTAR_SHIFT, state="readonly", width=8)
        combo_shift.pack(side="right", padx=12)
        combo_shift.bind("<<ComboboxSelected>>", self.ganti_shift)
        tk.Label(header, text="Shift apoteker:", bg="#33b333", fg="white").pack(side="right")

        self.lbl_peringatan = tk.Label(self.root, text="", anchor="w", justify="left",
                                       font=("Segoe UI", 9, "bold"), wraplength=1080)
        self.lbl_peringatan.pack(fill="x", padx=10, pady=(6, 0))

    def buat_body(self):
        body = ttk.Frame(self.root)
        body.pack(fill="both", expand=True, padx=10, pady=6)
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(1, weight=1)

        self.buat_form_resep(body)
        self.buat_panel_antrean(body)
        self.buat_notebook(body)

    def buat_form_resep(self, parent):
        f = ttk.LabelFrame(parent, text=" 1. Input Resep Baru ")
        f.grid(row=0, column=0, sticky="nsew", padx=(0, 5), pady=(0, 5))

        self.var_nomor = tk.StringVar()
        self.var_pasien = tk.StringVar()
        self.var_dokter = tk.StringVar()
        self.var_jumlah = tk.StringVar(value="1")

        ttk.Label(f, text="No. Resep").grid(row=0, column=0, sticky="w", padx=6, pady=2)
        ttk.Label(f, textvariable=self.var_nomor, font=("Segoe UI", 10, "bold")).grid(
            row=0, column=1, sticky="w", padx=6)
        ttk.Label(f, text="Nama Pasien").grid(row=1, column=0, sticky="w", padx=6, pady=2)
        ttk.Entry(f, textvariable=self.var_pasien, width=34).grid(row=1, column=1, sticky="we", padx=6)
        ttk.Label(f, text="Dokter").grid(row=2, column=0, sticky="w", padx=6, pady=2)
        ttk.Entry(f, textvariable=self.var_dokter, width=34).grid(row=2, column=1, sticky="we", padx=6)
        ttk.Label(f, text="Obat").grid(row=3, column=0, sticky="w", padx=6, pady=2)
        # state normal = boleh DIKETIK bebas; daftar tetap muncul sebagai saran
        self.combo_obat = ttk.Combobox(f, width=44)
        self.combo_obat.grid(row=3, column=1, sticky="we", padx=6)
        self.combo_obat.bind("<KeyRelease>", self.filter_obat)

        baris_jumlah = ttk.Frame(f)
        baris_jumlah.grid(row=4, column=0, columnspan=2, sticky="w", padx=6, pady=2)
        ttk.Label(baris_jumlah, text="Jumlah").pack(side="left")
        tk.Spinbox(baris_jumlah, from_=1, to=999, width=6,
                   textvariable=self.var_jumlah).pack(side="left", padx=6)
        ttk.Button(baris_jumlah, text="Tambah Item", command=self.klik_tambah_item).pack(side="left", padx=4)
        ttk.Button(baris_jumlah, text="Hapus Item Terpilih", command=self.klik_hapus_item).pack(side="left", padx=4)
        ttk.Button(baris_jumlah, text="Kosongkan", command=self.klik_kosongkan).pack(side="left", padx=4)

        frame_tree, self.tree_keranjang = self.buat_tree(
            f,
            [("kode", "Kode"), ("nama", "Nama Obat"), ("jumlah", "Jumlah"), ("sub", "Subtotal")],
            [70, 220, 40, 110], 5)
        frame_tree.grid(row=5, column=0, columnspan=2, sticky="nsew", padx=6, pady=4)

        ringkas = ttk.Frame(f)
        ringkas.grid(row=6, column=0, columnspan=2, sticky="we", padx=6)
        self.var_subtotal = tk.StringVar(value="Subtotal : Rp 0")
        self.var_diskon = tk.StringVar(value="Diskon : Rp 0")
        self.var_total = tk.StringVar(value="TOTAL BAYAR : Rp 0")
        ttk.Label(ringkas, textvariable=self.var_subtotal).pack(side="left", padx=(0, 14))
        ttk.Label(ringkas, textvariable=self.var_diskon).pack(side="left", padx=(0, 14))
        ttk.Label(ringkas, textvariable=self.var_total, font=("Segoe UI", 10, "bold")).pack(side="left")

        ttk.Button(f, text="Masukkan ke Antrean (Enqueue)",
                   command=self.klik_enqueue).grid(row=7, column=0, columnspan=2, pady=8)
        f.columnconfigure(1, weight=1)

    def buat_panel_antrean(self, parent):
        f = ttk.LabelFrame(parent, text=" 2. Antrean Peracikan (Queue - FIFO) ")
        f.grid(row=0, column=1, sticky="nsew", padx=(5, 0), pady=(0, 5))

        self.var_info_antrean = tk.StringVar()
        ttk.Label(f, textvariable=self.var_info_antrean, font=("Segoe UI", 9, "bold")).pack(
            anchor="w", padx=6, pady=4)

        frame_tree, self.tree_antrean = self.buat_tree(
            f,
            [("urut", "No"), ("nomor", "Resep"), ("pasien", "Pasien"),
             ("dokter", "Dokter"), ("item", "Item"), ("total", "Total Bayar")],
            [35, 60, 130, 120, 45, 100], 11)
        frame_tree.pack(fill="both", expand=True, padx=6)
        self.tree_antrean.tag_configure("depan", background="#dbeafe")

        tombol = ttk.Frame(f)
        tombol.pack(pady=8)
        ttk.Button(tombol, text="Racik Resep Terdepan (Dequeue)",
                   command=self.klik_racik).pack(side="left", padx=5)
        ttk.Button(tombol, text="Undo Aksi Terakhir (Pop Stack)",
                   command=self.klik_undo).pack(side="left", padx=5)

    def buat_notebook(self, parent):
        nb = ttk.Notebook(parent)
        nb.grid(row=1, column=0, columnspan=2, sticky="nsew")

        tab_stok = ttk.Frame(nb)
        nb.add(tab_stok, text="Stok Obat")
        frame_tree, self.tree_stok = self.buat_tree(
            tab_stok,
            [("kode", "Kode"), ("nama", "Nama Obat"), ("kat", "Kategori"),
             ("harga", "Harga"), ("stok", "Stok"), ("status", "Status")],
            [80, 240, 80, 100, 80, 100], 6)
        frame_tree.pack(fill="both", expand=True, padx=6, pady=6)
        self.tree_stok.tag_configure("menipis", background="#fff3cd")
        self.tree_stok.tag_configure("habis", background="#f8d7da")

        tab_baru = ttk.Frame(nb)
        nb.add(tab_baru, text="Tambah Obat Baru")
        self.buat_form_obat_baru(tab_baru)

        tab_stack = ttk.Frame(nb)
        nb.add(tab_stack, text="Log Revisi (Stack - LIFO)")
        ttk.Label(tab_stack, text="Baris paling atas (TOP) adalah aksi yang akan dibatalkan lebih dulu oleh tombol Undo.").pack(
            anchor="w", padx=6, pady=(6, 0))
        frame_tree, self.tree_stack = self.buat_tree(
            tab_stack,
            [("pos", "Posisi"), ("aksi", "Aksi"), ("resep", "Resep"),
             ("pasien", "Pasien"), ("waktu", "Waktu")],
            [70, 90, 80, 200, 160], 5)
        frame_tree.pack(fill="both", expand=True, padx=6, pady=6)

        tab_log = ttk.Frame(nb)
        nb.add(tab_log, text="Riwayat Transaksi (File)")
        ttk.Label(tab_log, text="File: " + FILE_RIWAYAT).pack(anchor="w", padx=6, pady=(6, 0))
        isi = ttk.Frame(tab_log)
        isi.pack(fill="both", expand=True, padx=6, pady=6)
        self.teks_riwayat = tk.Text(isi, height=6, state="disabled", wrap="none", font=("Consolas", 9))
        sb = ttk.Scrollbar(isi, orient="vertical", command=self.teks_riwayat.yview)
        self.teks_riwayat.configure(yscrollcommand=sb.set)
        self.teks_riwayat.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.var_cari = tk.StringVar(); self.var_cari.trace_add("write", lambda *a: (nb.select(0), self.refresh_stok())); ttk.Entry(nb, textvariable=self.var_cari, width=26).place(relx=1.0, x=-16, y=1, anchor="ne")

    def buat_form_obat_baru(self, parent):
        self.var_nama_baru = tk.StringVar()
        self.var_kategori_baru = tk.StringVar(value="Bebas")
        self.var_harga_baru = tk.StringVar()
        self.var_stok_baru = tk.StringVar()
        self.var_satuan_baru = tk.StringVar(value="strip")

        ttk.Label(parent, text="Isi data obat yang belum ada di daftar, lalu klik Simpan. "
                               "Kode obat dibuat otomatis.").grid(
            row=0, column=0, columnspan=4, sticky="w", padx=8, pady=(8, 4))
        ttk.Label(parent, text="Nama Obat").grid(row=1, column=0, sticky="w", padx=8, pady=3)
        ttk.Entry(parent, textvariable=self.var_nama_baru, width=30).grid(row=1, column=1, sticky="w")
        ttk.Label(parent, text="Kategori").grid(row=1, column=2, sticky="w", padx=8)
        ttk.Combobox(parent, textvariable=self.var_kategori_baru, values=DAFTAR_KATEGORI,
                     state="readonly", width=10).grid(row=1, column=3, sticky="w")
        ttk.Label(parent, text="Harga (Rp)").grid(row=2, column=0, sticky="w", padx=8, pady=3)
        ttk.Entry(parent, textvariable=self.var_harga_baru, width=14).grid(row=2, column=1, sticky="w")
        ttk.Label(parent, text="Stok Awal").grid(row=2, column=2, sticky="w", padx=8)
        ttk.Entry(parent, textvariable=self.var_stok_baru, width=10).grid(row=2, column=3, sticky="w")
        ttk.Label(parent, text="Satuan").grid(row=3, column=0, sticky="w", padx=8, pady=3)
        ttk.Combobox(parent, textvariable=self.var_satuan_baru, values=DAFTAR_SATUAN,
                     width=12).grid(row=3, column=1, sticky="w")
        ttk.Button(parent, text="Simpan Obat Baru", command=self.klik_simpan_obat).grid(
            row=3, column=2, columnspan=2, sticky="w", padx=8)

    # ---------------- refresh tampilan ----------------
    def refresh_semua(self):
        self.refresh_combo()
        self.refresh_keranjang()
        self.refresh_antrean()
        self.refresh_stok()
        self.refresh_stack()
        self.refresh_riwayat()
        self.refresh_peringatan()
        self.var_nomor.set(self.service.nomor_resep_berikutnya())

    def refresh_combo(self):
        self.combo_obat["values"] = self.teks_semua_obat()

    def teks_semua_obat(self, filter_teks=""):
        nilai = []
        for obat in self.service.daftar_obat:
            teks = f"{obat.get_kode()} - {obat.get_nama()} [{obat.get_kategori()}] stok {obat.get_stok()}"
            if filter_teks == "" or filter_teks.lower() in teks.lower():
                nilai.append(teks)
        return nilai

    def filter_obat(self, event=None):
        """Saat mengetik, daftar saran dipersempit sesuai huruf yang diketik."""
        if event is not None and event.keysym in ("Up", "Down", "Return", "Tab", "Escape"):
            return
        self.combo_obat["values"] = self.teks_semua_obat(self.combo_obat.get().strip())

    def dialog_obat_baru(self, nama_awal):
        """Jendela kecil (Toplevel) untuk melengkapi data obat yang belum ada.
        Mengembalikan objek Obat baru, atau None jika dibatalkan."""
        hasil = {"obat": None}
        win = tk.Toplevel(self.root)
        win.title("Obat Baru")
        win.transient(self.root)
        win.resizable(False, False)

        v_nama = tk.StringVar(value=nama_awal)
        v_kat = tk.StringVar(value="Bebas")
        v_harga = tk.StringVar()
        v_stok = tk.StringVar(value="10")
        v_satuan = tk.StringVar(value="strip")

        ttk.Label(win, text="Obat belum ada di daftar. Lengkapi datanya:",
                  font=("Segoe UI", 9, "bold")).grid(row=0, column=0, columnspan=2, padx=10, pady=(10, 4), sticky="w")
        ttk.Label(win, text="Nama Obat").grid(row=1, column=0, sticky="w", padx=10, pady=3)
        e_nama = ttk.Entry(win, textvariable=v_nama, width=30)
        e_nama.grid(row=1, column=1, padx=10)
        ttk.Label(win, text="Kategori").grid(row=2, column=0, sticky="w", padx=10, pady=3)
        ttk.Combobox(win, textvariable=v_kat, values=DAFTAR_KATEGORI, state="readonly",
                     width=12).grid(row=2, column=1, sticky="w", padx=10)
        ttk.Label(win, text="Harga (Rp)").grid(row=3, column=0, sticky="w", padx=10, pady=3)
        e_harga = ttk.Entry(win, textvariable=v_harga, width=16)
        e_harga.grid(row=3, column=1, sticky="w", padx=10)
        ttk.Label(win, text="Stok Awal").grid(row=4, column=0, sticky="w", padx=10, pady=3)
        ttk.Entry(win, textvariable=v_stok, width=10).grid(row=4, column=1, sticky="w", padx=10)
        ttk.Label(win, text="Satuan").grid(row=5, column=0, sticky="w", padx=10, pady=3)
        ttk.Combobox(win, textvariable=v_satuan, values=DAFTAR_SATUAN,
                     width=12).grid(row=5, column=1, sticky="w", padx=10)

        def simpan():
            try:
                harga = int(v_harga.get().strip().replace(".", ""))
                stok = int(v_stok.get().strip())
            except ValueError:
                messagebox.showerror("Input salah", "Harga dan stok harus berupa angka bulat.", parent=win)
                return
            try:
                hasil["obat"] = self.service.tambah_obat_baru(
                    v_nama.get(), v_kat.get(), harga, stok, v_satuan.get())
            except ApotekError as e:
                messagebox.showerror("Gagal menyimpan obat", str(e), parent=win)
                return
            win.destroy()

        baris_tombol = ttk.Frame(win)
        baris_tombol.grid(row=6, column=0, columnspan=2, pady=10)
        ttk.Button(baris_tombol, text="Simpan & Pakai", command=simpan).pack(side="left", padx=5)
        ttk.Button(baris_tombol, text="Batal", command=win.destroy).pack(side="left", padx=5)

        win.grab_set()              # jendela modal: form utama terkunci dulu
        e_harga.focus_set()
        self.root.wait_window(win)  # tunggu sampai dialog ditutup
        return hasil["obat"]

    def refresh_keranjang(self):
        for baris in self.tree_keranjang.get_children():
            self.tree_keranjang.delete(baris)
        for item in self.keranjang:
            self.tree_keranjang.insert("", "end", values=(
                item.obat.get_kode(), item.obat.get_nama(), item.get_jumlah(),
                format_rupiah(item.hitung_subtotal())))
        kotor = hitung_total_kotor(self.keranjang)
        persen, diskon = hitung_diskon(kotor)
        self.var_subtotal.set("Subtotal : " + format_rupiah(kotor))
        self.var_diskon.set(f"Diskon {persen}% : " + format_rupiah(diskon))
        self.var_total.set("TOTAL BAYAR : " + format_rupiah(kotor - diskon))

    def refresh_antrean(self):
        for baris in self.tree_antrean.get_children():
            self.tree_antrean.delete(baris)
        urutan = 1
        for resep in self.service.antrean.daftar():
            tag = ("depan",) if urutan == 1 else ()
            self.tree_antrean.insert("", "end", tags=tag, values=(
                urutan, resep.nomor, resep.pasien, resep.dokter if resep.dokter else "-",
                resep.jumlah_item(), format_rupiah(resep.hitung_total_bayar())))
            urutan += 1
        depan = self.service.antrean.peek()
        info = f"Antrean: {self.service.antrean.hitung()}/{self.service.antrean.get_kapasitas()}"
        if depan is not None:
            info += f"   |   Dilayani berikutnya: {depan.nomor} - {depan.pasien}"
        else:
            info += "   |   Tidak ada antrean"
        self.var_info_antrean.set(info)

    def refresh_stok(self):
        for baris in self.tree_stok.get_children():
            self.tree_stok.delete(baris)
        for obat in [o for o in self.service.daftar_obat if self.var_cari.get().strip().lower() in (o.get_kode() + o.get_nama()).lower()]:
            status = obat.status_stok()
            if status == "HABIS":
                tag = ("habis",)
            elif status == "MENIPIS":
                tag = ("menipis",)
            else:
                tag = ()
            self.tree_stok.insert("", "end", tags=tag, values=(
                obat.get_kode(), obat.get_nama(), obat.get_kategori(),
                format_rupiah(obat.get_harga()),
                f"{obat.get_stok()} {obat.get_satuan()}", status))

    def refresh_stack(self):
        for baris in self.tree_stack.get_children():
            self.tree_stack.delete(baris)
        nomor = 0
        for aksi in self.service.stack.daftar():
            posisi = "TOP" if nomor == 0 else str(nomor)
            self.tree_stack.insert("", "end", values=(
                posisi, aksi.jenis, aksi.resep.nomor, aksi.resep.pasien,
                aksi.waktu.strftime("%H:%M:%S")))
            nomor += 1

    def refresh_riwayat(self):
        baris = self.service.baca_riwayat()
        baris = baris[-300:]
        self.teks_riwayat.config(state="normal")
        self.teks_riwayat.delete("1.0", "end")
        self.teks_riwayat.insert("end", "\n".join(baris))
        self.teks_riwayat.see("end")
        self.teks_riwayat.config(state="disabled")

    def refresh_peringatan(self):
        bermasalah = self.service.obat_stok_bermasalah()
        if len(bermasalah) == 0:
            self.lbl_peringatan.config(text="Stok semua obat aman.", fg="#15803d")
        else:
            bagian = []
            for obat in bermasalah:
                bagian.append(f"{obat.get_nama()} ({obat.status_stok()}, sisa {obat.get_stok()})")
            self.lbl_peringatan.config(text="PERINGATAN STOK: " + "; ".join(bagian), fg="#b91c1c")

    # ---------------- event handler (tombol) ----------------
    def ganti_shift(self, event=None):
        self.service.shift = self.var_shift.get()

    def klik_simpan_obat(self):
        try:
            harga = int(self.var_harga_baru.get().strip().replace(".", ""))
            stok = int(self.var_stok_baru.get().strip())
        except ValueError:
            messagebox.showerror("Input salah", "Harga dan stok harus berupa angka bulat.")
            return
        try:
            obat = self.service.tambah_obat_baru(
                self.var_nama_baru.get(), self.var_kategori_baru.get(),
                harga, stok, self.var_satuan_baru.get())
        except ApotekError as e:
            messagebox.showerror("Gagal menyimpan obat", str(e))
            return
        self.var_nama_baru.set("")
        self.var_harga_baru.set("")
        self.var_stok_baru.set("")
        self.refresh_semua()
        messagebox.showinfo("Berhasil", f"Obat baru tersimpan: {obat.get_kode()} - {obat.get_nama()}.\n"
                                        "Sekarang obat ini muncul di pilihan 'Obat' pada form resep.")

    def klik_tambah_item(self):
        teks = self.combo_obat.get().strip()
        if teks == "":
            messagebox.showwarning("Belum diisi", "Ketik nama obat atau pilih dari daftar.")
            return
        try:
            jumlah = int(self.var_jumlah.get().strip())
        except ValueError:
            messagebox.showerror("Input salah", "Jumlah harus berupa angka bulat.")
            return

        obat = self.service.cari_obat_dari_teks(teks)
        if obat is None:
            # obat yang diketik belum ada -> minta data lengkapnya lewat dialog
            obat = self.dialog_obat_baru(teks)
            if obat is None:
                return
            self.refresh_semua()
        try:
            self.service.siapkan_item(self.keranjang, obat, jumlah)
        except ApotekError as e:
            messagebox.showerror("Tidak bisa menambah item", str(e))
            return
        self.var_jumlah.set("1")
        self.combo_obat.set("")
        self.refresh_combo()
        self.refresh_keranjang()

    def klik_hapus_item(self):
        terpilih = self.tree_keranjang.selection()
        if len(terpilih) == 0:
            messagebox.showwarning("Belum memilih", "Pilih baris item yang ingin dihapus.")
            return
        indeks = self.tree_keranjang.index(terpilih[0])
        self.keranjang.pop(indeks)
        self.refresh_keranjang()

    def klik_kosongkan(self):
        self.keranjang = []
        self.refresh_keranjang()

    def klik_enqueue(self):
        try:
            resep = self.service.tambah_resep(
                self.var_pasien.get().strip(), self.var_dokter.get().strip(), self.keranjang)
        except ApotekError as e:
            messagebox.showerror("Resep ditolak", str(e))
            return
        posisi = self.service.antrean.hitung()
        self.keranjang = []
        self.var_pasien.set("")
        self.var_dokter.set("")
        self.refresh_semua()
        messagebox.showinfo(
            "Resep masuk antrean",
            f"Resep {resep.nomor} atas nama {resep.pasien} masuk antrean urutan ke-{posisi}.\n"
            f"Total bayar: {format_rupiah(resep.hitung_total_bayar())}")

    def klik_racik(self):
        try:
            resep, peringatan = self.service.proses_resep()
        except ApotekError as e:
            messagebox.showerror("Gagal meracik", str(e))
            return
        self.refresh_semua()
        pesan = "Resep selesai diracik:\n\n" + resep.ringkasan()
        if len(peringatan) > 0:
            pesan += "\n\nPERINGATAN STOK MENIPIS:\n- " + "\n- ".join(peringatan)
        messagebox.showinfo("Peracikan selesai", pesan)

    def klik_undo(self):
        aksi = self.service.aksi_terakhir()
        if aksi is None:
            messagebox.showinfo("Undo", "Belum ada aksi yang bisa dibatalkan.")
            return
        if aksi.jenis == "TAMBAH":
            deskripsi = "memasukkan resep ke antrean"
        else:
            deskripsi = "meracik resep (stok akan dikembalikan)"
        yakin = messagebox.askyesno(
            "Konfirmasi Undo",
            f"Aksi terakhir: {deskripsi}\nResep {aksi.resep.nomor} - {aksi.resep.pasien}\n\nBatalkan aksi ini?")
        if not yakin:
            return
        try:
            pesan = self.service.undo()
        except ApotekError as e:
            messagebox.showerror("Undo gagal", str(e))
            return
        self.refresh_semua()
        messagebox.showinfo("Undo berhasil", pesan)

    def tutup_aplikasi(self):
        self.service.catat_penutup()
        self.root.destroy()

# PROGRAM UTAMA
def main():
    service = ApotekService()
    root = tk.Tk()
    ApotekShiftApp(root, service)
    root.mainloop()


if __name__ == "__main__":
    main()