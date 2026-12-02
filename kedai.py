import json, os, tkinter as tk
from tkinter import ttk, messagebox, font as tkfont
from datetime import datetime, timedelta


class AntreanQueue:
    def __init__(self): self._items = []
    def enqueue(self, o): self._items.append(o)
    def dequeue(self): return self._items.pop(0) if self._items else None
    def remove(self, o): self._items.remove(o) if o in self._items else None
    def is_empty(self): return len(self._items) == 0
    def __len__(self): return len(self._items)
    def semua(self): return list(self._items)


class RiwayatStack:
    def __init__(self, items=None): self._stack = list(items) if items else []
    def push(self, o): self._stack.append(o)
    def pop(self): return self._stack.pop() if self._stack else None
    def is_empty(self): return len(self._stack) == 0
    def __len__(self): return len(self._stack)
    def semua_urutan_stack(self): return list(self._stack)
    def urutan_terbaru(self): return list(reversed(self._stack))


class VelvetCremeApp:
    MASA_SIMPAN_HARI = 30

    def __init__(self, root):
        self.root = root
        self.root.title("🍓 Velvet Crème — Barista POS & Tracking ✨")
        self.root.geometry("1280x780")
        self.root.minsize(1080, 680)

        self.bg_cream, self.bg_blush, self.card_cream, self.card_tint = "#FFF7F2", "#FDECEF", "#FFFFFF", "#FFFDFB"
        self.pink_soft, self.pink_btn, self.pink_hover = "#FCE4EC", "#F8BBD0", "#F48FB1"
        self.pink_main, self.pink_deep, self.shadow_soft, self.border_soft = "#E91E63", "#C2185B", "#EAD5D0", "#F3C6D4"
        self.text_dark, self.text_muted = "#3E2322", "#8A6562"
        self.green_ok, self.red_err, self.amber_warn = "#1E7E34", "#C62828", "#B26A00"

        self.root.configure(bg=self.bg_cream)
        self.font_name = self.ambil_font_cafe()
        self.file_riwayat = self.ambil_path_riwayat()
        self.pins = {"Azura": "1122", "Rizki": "3344"}
        self.barista_aktif, self.pin_ketik = None, ""

        self.menu_list = [
            {"nama": "🍓☕ Strawberry Cloud Latte", "kategori": "Coffee", "harga": 26000},
            {"nama": "🍯☕ Honey Oat Latte", "kategori": "Coffee", "harga": 25000},
            {"nama": "🍮☕ Caramel Brulee Coffee", "kategori": "Coffee", "harga": 27000},
            {"nama": "🍫☕ Mocha Velvet", "kategori": "Coffee", "harga": 25000},
            {"nama": "☁️☕ Vanilla Cream Cold Brew", "kategori": "Coffee", "harga": 24000},
            {"nama": "🍵🌸 Sakura Matcha Latte", "kategori": "Non-Coffee", "harga": 26000},
            {"nama": "🍑✨ Peach Earl Grey Tea", "kategori": "Non-Coffee", "harga": 22000},
            {"nama": "🌼🍯 Chamomile Honey Tea", "kategori": "Non-Coffee", "harga": 21000},
            {"nama": "🍓🍧 Strawberry Frappe", "kategori": "Non-Coffee", "harga": 28000},
            {"nama": "🍪🍨 Cookies & Cream Frappe", "kategori": "Non-Coffee", "harga": 29000},
            {"nama": "🍓🥛 Berry Cream Milk", "kategori": "Non-Coffee", "harga": 24000},
            {"nama": "🍫🧸 Choco Marshmallow Milk", "kategori": "Non-Coffee", "harga": 25000},
            {"nama": "🍰🍓 Strawberry Shortcake Slice", "kategori": "Cake & Bakery", "harga": 29000},
            {"nama": "🧀🍰 Basque Cheesecake Slice", "kategori": "Cake & Bakery", "harga": 31000},
            {"nama": "🍒🍰 Red Velvet Cake Slice", "kategori": "Cake & Bakery", "harga": 28000},
            {"nama": "🥐🧈 Butter Salt Bread", "kategori": "Cake & Bakery", "harga": 18000},
            {"nama": "🧂🥐 Choco Sea Salt Bread", "kategori": "Cake & Bakery", "harga": 20000},
            {"nama": "🍪🍫 Soft Choco Chunk Cookies", "kategori": "Cake & Bakery", "harga": 17000},
            {"nama": "🍪🍵 Matcha White Choco Cookies", "kategori": "Cake & Bakery", "harga": 18000},
            {"nama": "🍳🍚 Nasi Goreng Kampung Gemes", "kategori": "Food", "harga": 28000},
            {"nama": "🍗🍚 Nasi Goreng Ayam Crispy", "kategori": "Food", "harga": 30000},
            {"nama": "🥩🍄 Sirloin Steak Mushroom Sauce", "kategori": "Food", "harga": 58000},
            {"nama": "🥩🍋 Chicken Steak Lemon Butter", "kategori": "Food", "harga": 42000},
            {"nama": "🍝🧀 Creamy Carbonara Pasta", "kategori": "Food", "harga": 34000},
            {"nama": "🍝🍅 Aglio E Olio Shrimp", "kategori": "Food", "harga": 35000},
            {"nama": "🍟🧀 Truffle Cheese Fries", "kategori": "Food", "harga": 22000},
        ]

        self.keranjang = []
        self.pesanan_aktif = AntreanQueue()
        self.riwayat_pesanan = RiwayatStack()
        self.muat_riwayat_tersimpan()
        self.no_urut = self.hitung_no_urut_awal()
        self.atur_style()
        self.halaman_login()

    def ambil_path_riwayat(self):
        folder = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
        return os.path.join(folder, "riwayat_velvet_creme.json")

    def ambil_waktu_order(self, order):
        raw_dt = order.get("waktu_selesai") or order.get("tanggal")
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
            try:
                dt = datetime.strptime(str(raw_dt), fmt)
                if fmt == "%Y-%m-%d" and order.get("jam"):
                    try:
                        j = datetime.strptime(str(order["jam"]), "%H:%M:%S")
                        return dt.replace(hour=j.hour, minute=j.minute, second=j.second)
                    except ValueError:
                        pass
                return dt
            except ValueError:
                pass
        return datetime.now()

    def saring_riwayat_sebulan(self, daftar_order):
        batas = datetime.now() - timedelta(days=self.MASA_SIMPAN_HARI)
        return [o for o in daftar_order if isinstance(o, dict) and self.ambil_waktu_order(o) >= batas]

    def simpan_riwayat_tersimpan(self):
        tersaring = self.saring_riwayat_sebulan(self.riwayat_pesanan.semua_urutan_stack())
        self.riwayat_pesanan = RiwayatStack(tersaring)
        try:
            with open(self.file_riwayat, "w", encoding="utf-8") as f:
                json.dump(tersaring, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def muat_riwayat_tersimpan(self):
        if not os.path.isfile(self.file_riwayat):
            return
        try:
            with open(self.file_riwayat, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                tersaring = self.saring_riwayat_sebulan(data)
                self.riwayat_pesanan = RiwayatStack(tersaring)
                if len(tersaring) != len(data):
                    self.simpan_riwayat_tersimpan()
        except Exception:
            self.riwayat_pesanan = RiwayatStack()

    def hitung_no_urut_awal(self):
        maks = 0
        for o in list(self.pesanan_aktif.semua()) + list(self.riwayat_pesanan.semua_urutan_stack()):
            oid = str(o.get("id", ""))
            if oid.startswith("ORD-") and oid.split("-", 1)[1].isdigit():
                maks = max(maks, int(oid.split("-", 1)[1]))
        return maks

    def ambil_font_cafe(self):
        tersedia = set(tkfont.families())
        return next((n for n in ["Poppins", "Quicksand", "Nunito", "Fredoka", "Lora", "Segoe UI", "Arial"] if n in tersedia), "Arial")

    def f(self, ukuran, bold=True):
        return (self.font_name, ukuran, "bold") if bold else (self.font_name, ukuran)

    def pasang_hover(self, w, normal_bg, hover_bg):
        w.bind("<Enter>", lambda e: w.config(bg=hover_bg), add="+")
        w.bind("<Leave>", lambda e: w.config(bg=normal_bg), add="+")

    def buat_kartu(self, parent, bg=None, padx=16, pady=14, shadow=True):
        outer = tk.Frame(parent, bg=self.shadow_soft if shadow else self.border_soft)
        inner = tk.Frame(outer, bg=bg or self.card_cream, highlightbackground=self.border_soft, highlightthickness=1, padx=padx, pady=pady)
        inner.pack(fill="both", expand=True, padx=(0, 3 if shadow else 1), pady=(0, 3 if shadow else 1))
        return outer, inner

    def atur_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background=self.card_cream, foreground=self.text_dark, fieldbackground=self.card_cream, borderwidth=0, font=self.f(9, False), rowheight=32)
        style.configure("Treeview.Heading", background=self.pink_soft, foreground=self.text_dark, relief="flat", font=self.f(9, True))
        style.map("Treeview", background=[("selected", self.pink_btn)], foreground=[("selected", self.text_dark)])
        style.configure("TCombobox", fieldbackground=self.card_tint, background=self.pink_soft, foreground=self.text_dark, arrowcolor=self.pink_main, padding=4)

    def rp(self, nominal): return f"Rp {int(nominal):,}".replace(",", ".")
    def bersihkan(self): [w.destroy() for w in self.root.winfo_children()]

    def ringkasan_hari_ini(self):
        self.muat_riwayat_tersimpan()
        hari = datetime.now().strftime("%Y-%m-%d")
        list_hari = [o for o in self.riwayat_pesanan.urutan_terbaru() if o.get("tanggal") == hari]
        return sum(o["total"] for o in list_hari), sum(o["qty_total"] for o in list_hari)

    def ringkasan_sebulan(self):
        self.muat_riwayat_tersimpan()
        semua = self.riwayat_pesanan.urutan_terbaru()
        return sum(o["total"] for o in semua), sum(o["qty_total"] for o in semua)

    def emoji_otomatis(self, nama, kat):
        if any(e in nama for e in ["☕", "🍵", "🍧", "🍨", "🥛", "🍰", "🥐", "🍪", "🍚", "🥩", "🍝", "🍟", "🍓", "🍯", "🍮", "🍫", "🍑", "🌼", "🧀", "🍒", "🧂", "🍳", "🍗", "🍄", "🍋", "🍅", "🧸", "☁️", "🌸", "✨"]):
            return nama
        low = nama.lower()
        mapping = [("nasi goreng", "🍳🍚"), ("rice", "🍳🍚"), ("steak", "🥩✨"), ("pasta", "🍝✨"), ("fries", "🍟🧀"), ("matcha", "🍵🌸"), ("tea", "🍵🌸"), ("frappe", "🍧✨"), ("cookie", "🍪✨"), ("bread", "🥐🧈"), ("cake", "🍰🍓")]
        for k, em in mapping:
            if k in low:
                return f"{em} {nama}"
        return f"{ {'Coffee': '☕✨', 'Non-Coffee': '🍓🥛', 'Food': '🍽️✨'}.get(kat, '🍰🍓') } {nama}"

    def konfigurasi_opsi_menu(self, item):
        low, kat = item["nama"].lower(), item["kategori"]
        if kat in ["Coffee", "Non-Coffee"]:
            return {"j1": "🧊 Ice:", "o1": ["Normal Ice", "Less Ice", "No Ice"], "d1": "Less Ice", "j2": "🍬 Sugar:", "o2": ["Normal Sugar", "Less Sugar", "No Sugar"], "d2": "Less Sugar", "addons": [{"nama": "☕✨ Extra Shot", "harga": 5000}, {"nama": "🌾🥛 Oat Milk", "harga": 6000}, {"nama": "🍦☁️ Whipped Cream", "harga": 4000}]}
        if "steak" in low:
            return {"j1": "🥩 Kematangan:", "o1": ["Medium", "Medium Well", "Well Done"], "d1": "Medium Well", "j2": "🫙 Saus:", "o2": ["Mushroom Sauce", "Blackpepper", "Lemon Butter"], "d2": "Mushroom Sauce", "addons": [{"nama": "🍳✨ Telur Ceplok", "harga": 5000}, {"nama": "🍟🧀 Extra Fries", "harga": 9000}]}
        if kat == "Food":
            return {"j1": "🌶️ Pedas:", "o1": ["Tidak Pedas", "Pedas Sedang", "Pedas Level 1"], "d1": "Pedas Sedang", "j2": "🍽️ Porsi:", "o2": ["Porsi Normal", "Extra Porsi (+Rp 7.000)"], "d2": "Porsi Normal", "addons": [{"nama": "🍳✨ Telur Ceplok", "harga": 5000}, {"nama": "🧀✨ Keju Parut", "harga": 6000}]}
        return {"j1": "🌡️ Penyajian:", "o1": ["Suhu Ruang", "Hangat", "Dingin"], "d1": "Suhu Ruang", "j2": "🎀 Gaya:", "o2": ["Original", "Extra Manis", "Less Sweet"], "d2": "Original", "addons": [{"nama": "🍦☁️ Whipped Cream", "harga": 4000}, {"nama": "🍓✨ Fresh Strawberry", "harga": 6000}]}

    def halaman_login(self):
        self.bersihkan()
        self.pin_ketik = ""
        self.barista_pilihan = tk.StringVar(value="Azura")
        tk.Frame(self.root, bg=self.bg_blush, height=250).place(relx=0, rely=0, relwidth=1)

        kartu_luar, kartu = self.buat_kartu(self.root, bg=self.card_cream, padx=0, pady=0, shadow=True)
        kartu_luar.place(relx=0.5, rely=0.5, anchor="center", width=780, height=470)

        kiri = tk.Frame(kartu, bg=self.pink_main, width=300, padx=26, pady=28)
        kiri.pack(side="left", fill="y"); kiri.pack_propagate(False)
        tk.Label(kiri, text="✦ BARISTA POS SYSTEM", font=self.f(8, True), bg=self.pink_deep, fg="#FFE4EC", padx=10, pady=4).pack(anchor="w")
        tk.Label(kiri, text="🍓 Velvet\nCrème", font=self.f(24, True), bg=self.pink_main, fg="white", justify="left").pack(anchor="w", pady=(16, 8))
        tk.Label(kiri, text="Latte, matcha, slice cake, salt bread & comfort food dalam satu kasir hangat.", font=self.f(9, False), bg=self.pink_main, fg="#FCE4EC", wraplength=245, justify="left").pack(anchor="w")

        info = tk.Frame(kiri, bg=self.pink_deep, padx=12, pady=10); info.pack(side="bottom", fill="x")
        tk.Label(info, text="💵 Metode Bayar: Cash & QRIS", font=self.f(9, True), bg=self.pink_deep, fg="white").pack(anchor="w")
        tk.Label(info, text="⏱️ Live Queue & Riwayat 30 Hari", font=self.f(8, False), bg=self.pink_deep, fg="#FCE4EC").pack(anchor="w")

        kanan = tk.Frame(kartu, bg=self.card_cream, padx=30, pady=24); kanan.pack(side="right", fill="both", expand=True)
        tk.Label(kanan, text="Masuk Shift Barista", font=self.f(15, True), bg=self.card_cream, fg=self.text_dark).pack(anchor="w")
        tk.Label(kanan, text="Pilih nama barista lalu masukkan 4 digit PIN.", font=self.f(9, False), bg=self.card_cream, fg=self.text_muted).pack(anchor="w", pady=(2, 12))

        row_b = tk.Frame(kanan, bg=self.card_cream); row_b.pack(fill="x", pady=(0, 12))
        self.btn_azura = tk.Button(row_b, text="🌸 Azura", font=self.f(10, True), relief="flat", bd=0, pady=8, cursor="hand2", command=lambda: self.pilih_b("Azura"))
        self.btn_azura.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.btn_rizki = tk.Button(row_b, text="🧸 Rizki", font=self.f(10, True), relief="flat", bd=0, pady=8, cursor="hand2", command=lambda: self.pilih_b("Rizki"))
        self.btn_rizki.pack(side="left", fill="x", expand=True, padx=(6, 0))

        pin_wrap = tk.Frame(kanan, bg=self.pink_soft, highlightbackground=self.border_soft, highlightthickness=1, pady=8); pin_wrap.pack(fill="x")
        self.lbl_pin = tk.Label(pin_wrap, text="♡   ♡   ♡   ♡", font=self.f(15, True), bg=self.pink_soft, fg=self.pink_main); self.lbl_pin.pack()
        self.lbl_err = tk.Label(kanan, text="", font=self.f(9, True), bg=self.card_cream, fg=self.red_err, height=1); self.lbl_err.pack(pady=4)

        pad = tk.Frame(kanan, bg=self.card_cream); pad.pack()
        for teks, r, c in [("1", 0, 0), ("2", 0, 1), ("3", 0, 2), ("4", 1, 0), ("5", 1, 1), ("6", 1, 2), ("7", 2, 0), ("8", 2, 1), ("9", 2, 2), ("Hapus", 3, 0), ("0", 3, 1), ("Masuk", 3, 2)]:
            cmd = self.cek_pin if teks == "Masuk" else (self.hapus_pin if teks == "Hapus" else lambda a=teks: self.ketik_pin(a))
            bg_c, hov_c, fg_c = ((self.pink_main, self.pink_deep, "white") if teks == "Masuk" else ((self.pink_soft, self.pink_btn, self.text_dark) if teks == "Hapus" else (self.card_tint, self.pink_soft, self.text_dark)))
            btn = tk.Button(pad, text=teks, font=self.f(10, True), width=9, height=2, bg=bg_c, fg=fg_c, activebackground=hov_c, activeforeground=fg_c, relief="flat", highlightbackground=self.border_soft, highlightthickness=1, cursor="hand2", command=cmd)
            btn.grid(row=r, column=c, padx=5, pady=4); self.pasang_hover(btn, bg_c, hov_c)
        self.pilih_b("Azura")

    def pilih_b(self, nama):
        self.barista_pilihan.set(nama); self.lbl_err.config(text="")
        for btn, n in [(self.btn_azura, "Azura"), (self.btn_rizki, "Rizki")]:
            btn.config(bg=self.pink_main if nama == n else self.pink_soft, fg="white" if nama == n else self.text_dark)

    def tampil_pin(self): self.lbl_pin.config(text="   ".join("♥" if i < len(self.pin_ketik) else "♡" for i in range(4)))
    def ketik_pin(self, a):
        if len(self.pin_ketik) < 4:
            self.pin_ketik += a; self.lbl_err.config(text=""); self.tampil_pin()
            if len(self.pin_ketik) == 4: self.cek_pin()
    def hapus_pin(self): self.pin_ketik = self.pin_ketik[:-1]; self.lbl_err.config(text=""); self.tampil_pin()
    def cek_pin(self):
        nama = self.barista_pilihan.get()
        if self.pin_ketik == self.pins[nama]:
            self.barista_aktif = nama; self.halaman_utama()
        else:
            self.pin_ketik = ""; self.tampil_pin(); self.lbl_err.config(text="PIN salah!")

    def halaman_utama(self):
        self.bersihkan()
        top = tk.Frame(self.root, bg=self.pink_main, padx=20, pady=12); top.pack(fill="x")
        left = tk.Frame(top, bg=self.pink_main); left.pack(side="left")
        tk.Label(left, text="🍓 Velvet Crème", font=self.f(14, True), bg=self.pink_main, fg="white").pack(side="left")
        tk.Label(left, text=f"  •  Barista: {self.barista_aktif}  •  Cash & QRIS 💵📱", font=self.f(9, False), bg=self.pink_main, fg="#FCE4EC").pack(side="left", padx=(6, 0))

        btn_out = tk.Button(top, text="Logout 🌸", font=self.f(9, True), bg=self.card_cream, fg=self.pink_deep, activebackground=self.pink_soft, relief="flat", padx=12, pady=4, cursor="hand2", command=self.halaman_login)
        btn_out.pack(side="right"); self.pasang_hover(btn_out, self.card_cream, self.pink_soft)

        nav = tk.Frame(self.root, bg=self.bg_blush, highlightbackground=self.border_soft, highlightthickness=1, padx=20, pady=8); nav.pack(fill="x")
        self.tab_btns = {}
        for key, label in [("kasir", "🍰 Kasir & Input Menu"), ("tracking", "⏱️ Tracking Pesanan"), ("riwayat", "💌 Riwayat Pesanan")]:
            b = tk.Button(nav, text=label, font=self.f(9, True), relief="flat", padx=14, pady=6, cursor="hand2", command=lambda k=key: self.buka_tab(k))
            b.pack(side="left", padx=(0, 8)); self.tab_btns[key] = b

        omzet, laku = self.ringkasan_hari_ini()
        pill = tk.Frame(nav, bg=self.card_cream, highlightbackground=self.border_soft, highlightthickness=1, padx=12, pady=4); pill.pack(side="right")
        self.lbl_omzet_nav = tk.Label(pill, text=f"✨ Omzet Hari Ini: {self.rp(omzet)}   |   🍓 Laku Hari Ini: {laku} item", font=self.f(9, True), bg=self.card_cream, fg=self.text_dark); self.lbl_omzet_nav.pack()

        self.konten = tk.Frame(self.root, bg=self.bg_cream, padx=18, pady=14); self.konten.pack(fill="both", expand=True)
        self.buka_tab("kasir")

    def update_omzet_nav(self):
        if hasattr(self, "lbl_omzet_nav") and self.lbl_omzet_nav.winfo_exists():
            omzet, laku = self.ringkasan_hari_ini()
            self.lbl_omzet_nav.config(text=f"✨ Omzet Hari Ini: {self.rp(omzet)}   |   🍓 Laku Hari Ini: {laku} item")

    def buka_tab(self, key):
        self.update_omzet_nav()
        for k, btn in self.tab_btns.items():
            aktif = k == key
            bg_use, fg_use, hov_use = (self.pink_main, "white", self.pink_deep) if aktif else (self.card_cream, self.text_dark, self.pink_soft)
            btn.config(bg=bg_use, fg=fg_use); btn.unbind("<Enter>"); btn.unbind("<Leave>"); self.pasang_hover(btn, bg_use, hov_use)
        [w.destroy() for w in self.konten.winfo_children()]
        {"kasir": self.tab_kasir, "tracking": self.tab_tracking}.get(key, self.tab_riwayat)()

    def tab_kasir(self):
        kiri = tk.Frame(self.konten, bg=self.bg_cream); kiri.pack(side="left", fill="both", expand=True, padx=(0, 12))
        kanan_luar, kanan = self.buat_kartu(self.konten, bg=self.card_cream, padx=16, pady=14, shadow=True)
        kanan_luar.pack(side="right", fill="y"); kanan_luar.config(width=420); kanan_luar.pack_propagate(False)

        form_luar, form = self.buat_kartu(kiri, bg=self.card_cream, padx=14, pady=12, shadow=True); form_luar.pack(fill="x", pady=(0, 12))
        tk.Label(form, text="✨ Input Menu Baru", font=self.f(10, True), bg=self.card_cream, fg=self.pink_main).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 8))
        self.in_nama = tk.Entry(form, width=20, font=self.f(9, False), bg=self.card_tint, fg=self.text_dark, relief="solid", bd=1); self.in_nama.grid(row=1, column=0, padx=(0, 8), ipady=4)
        self.in_kat = ttk.Combobox(form, values=["Coffee", "Non-Coffee", "Cake & Bakery", "Food"], state="readonly", width=14, font=self.f(9, False)); self.in_kat.set("Food"); self.in_kat.grid(row=1, column=1, padx=(0, 8))
        self.in_harga = tk.Entry(form, width=13, font=self.f(9, False), bg=self.card_tint, fg=self.text_dark, relief="solid", bd=1); self.in_harga.grid(row=1, column=2, padx=(0, 8), ipady=4)
        btn_add = tk.Button(form, text="🍓 Tambah", font=self.f(9, True), bg=self.pink_main, fg="white", activebackground=self.pink_deep, relief="flat", padx=12, pady=5, cursor="hand2", command=self.simpan_menu)
        btn_add.grid(row=1, column=3); self.pasang_hover(btn_add, self.pink_main, self.pink_deep)

        box_luar, box_menu = self.buat_kartu(kiri, bg=self.card_cream, padx=14, pady=12, shadow=True); box_luar.pack(fill="both", expand=True)
        tk.Label(box_menu, text="🎀 Daftar Menu (Klik untuk atur opsi)", font=self.f(10, True), bg=self.card_cream, fg=self.text_dark).pack(anchor="w", pady=(0, 8))

        canvas_wrap = tk.Frame(box_menu, bg=self.card_cream); canvas_wrap.pack(fill="both", expand=True)
        canvas = tk.Canvas(canvas_wrap, bg=self.card_cream, highlightthickness=0)
        sb = ttk.Scrollbar(canvas_wrap, orient="vertical", command=canvas.yview)
        self.grid_menu = tk.Frame(canvas, bg=self.card_cream)
        self.grid_menu.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        win_id = canvas.create_window((0, 0), window=self.grid_menu, anchor="nw")
        canvas.configure(yscrollcommand=sb.set); canvas.bind("<Configure>", lambda e: canvas.itemconfig(win_id, width=e.width))
        canvas.pack(side="left", fill="both", expand=True); sb.pack(side="right", fill="y")
        self.muat_menu()

        tk.Label(kanan, text="🧁 Pesanan Aktif", font=self.f(11, True), bg=self.card_cream, fg=self.pink_main).pack(anchor="w")
        tk.Label(kanan, text="Nama Pelanggan:", bg=self.card_cream, fg=self.text_dark, font=self.f(9, True)).pack(anchor="w", pady=(8, 2))
        self.in_pelanggan = tk.Entry(kanan, font=self.f(9, False), bg=self.card_tint, fg=self.text_dark, relief="solid", bd=1); self.in_pelanggan.pack(fill="x", pady=(0, 8), ipady=4)

        self.tv_cart = ttk.Treeview(kanan, columns=("menu", "qty", "sub"), show="headings", height=7)
        for col, txt, w, anc in [("menu", "Menu & Opsi", 210, "w"), ("qty", "Qty", 38, "center"), ("sub", "Subtotal", 110, "e")]:
            self.tv_cart.heading(col, text=txt); self.tv_cart.column(col, width=w, anchor=anc)
        self.tv_cart.pack(fill="both", expand=True)

        btn_kosong = tk.Button(kanan, text="🧹 Kosongkan Keranjang", font=self.f(8, True), bg=self.pink_soft, fg=self.text_dark, activebackground=self.pink_btn, relief="flat", padx=8, pady=4, cursor="hand2", command=self.kosongkan_cart)
        btn_kosong.pack(anchor="e", pady=(6, 8)); self.pasang_hover(btn_kosong, self.pink_soft, self.pink_btn)

        bayar = tk.Frame(kanan, bg=self.pink_soft, highlightbackground=self.border_soft, highlightthickness=1, padx=12, pady=10); bayar.pack(fill="x")
        self.lbl_total = tk.Label(bayar, text="Total: Rp 0", font=self.f(11, True), bg=self.pink_soft, fg=self.text_dark); self.lbl_total.pack(anchor="w")
        tk.Label(bayar, text="Metode Pembayaran:", font=self.f(9, True), bg=self.pink_soft, fg=self.text_dark).pack(anchor="w", pady=(6, 2))

        self.metode_bayar = tk.StringVar(value="Cash")
        row_m = tk.Frame(bayar, bg=self.pink_soft); row_m.pack(fill="x", pady=(0, 6))
        self.btn_pay_cash = tk.Button(row_m, text="💵 Cash", font=self.f(9, True), relief="flat", pady=5, cursor="hand2", command=lambda: self.pilih_metode_bayar("Cash"))
        self.btn_pay_cash.pack(side="left", fill="x", expand=True, padx=(0, 4))
        self.btn_pay_qris = tk.Button(row_m, text="📱 QRIS", font=self.f(9, True), relief="flat", pady=5, cursor="hand2", command=lambda: self.pilih_metode_bayar("QRIS"))
        self.btn_pay_qris.pack(side="left", fill="x", expand=True, padx=(4, 0))

        self.panel_cash = tk.Frame(bayar, bg=self.pink_soft); self.panel_cash.pack(fill="x")
        tk.Label(self.panel_cash, text="Uang Cash:", font=self.f(9, True), bg=self.pink_soft, fg=self.text_dark).pack(anchor="w", pady=(2, 2))
        self.var_cash = tk.StringVar()
        self.var_cash.trace_add("write", lambda *args: self.hitung_kembali())
        tk.Entry(self.panel_cash, textvariable=self.var_cash, font=self.f(10, True), bg=self.card_cream, fg=self.text_dark, relief="solid", bd=1).pack(fill="x", pady=(0, 6), ipady=4)
        self.lbl_kembali = tk.Label(self.panel_cash, text="Kembalian: Rp 0", font=self.f(10, True), bg=self.pink_soft, fg=self.green_ok); self.lbl_kembali.pack(anchor="w", pady=(0, 6))

        self.panel_qris = tk.Frame(bayar, bg=self.card_tint, highlightbackground=self.border_soft, highlightthickness=1, padx=8, pady=6)
        self.lbl_qris_nominal = tk.Label(self.panel_qris, text="Total Tagihan QRIS: Rp 0", font=self.f(9, True), bg=self.card_tint, fg=self.pink_deep); self.lbl_qris_nominal.pack(anchor="w")
        tk.Label(self.panel_qris, text="Mohon pastikan pembayaran QRIS telah diterima sebelum pesanan diproses.", font=self.f(8, False), bg=self.card_tint, fg=self.text_muted, wraplength=340, justify="left").pack(anchor="w", pady=(2, 0))

        self.btn_proses_bayar = tk.Button(bayar, text="💖 Bayar Cash & Masuk Tracking", font=self.f(10, True), bg=self.pink_main, fg="white", activebackground=self.pink_deep, relief="flat", pady=8, cursor="hand2", command=self.proses_pembayaran)
        self.btn_proses_bayar.pack(fill="x", pady=(6, 0)); self.pasang_hover(self.btn_proses_bayar, self.pink_main, self.pink_deep)
        self.pilih_metode_bayar("Cash"); self.update_cart()

    def pilih_metode_bayar(self, metode):
        self.metode_bayar.set(metode)
        if metode == "Cash":
            self.btn_pay_cash.config(bg=self.pink_main, fg="white"); self.btn_pay_qris.config(bg=self.card_cream, fg=self.text_dark)
            self.panel_qris.pack_forget(); self.panel_cash.pack(fill="x"); self.btn_proses_bayar.config(text="💖 Bayar Cash & Masuk Tracking")
        else:
            self.btn_pay_qris.config(bg=self.pink_main, fg="white"); self.btn_pay_cash.config(bg=self.card_cream, fg=self.text_dark)
            self.panel_cash.pack_forget(); self.panel_qris.pack(fill="x", pady=(2, 4)); self.btn_proses_bayar.config(text="📱 Proses Pembayaran QRIS")
        self.update_qris_nominal_label()

    def update_qris_nominal_label(self):
        if hasattr(self, "lbl_qris_nominal") and self.lbl_qris_nominal.winfo_exists():
            self.lbl_qris_nominal.config(text=f"Total Tagihan QRIS: {self.rp(self.total_cart())}")

    def simpan_menu(self):
        nama, kat, harga = self.in_nama.get().strip(), self.in_kat.get(), self.in_harga.get().strip().replace(".", "")
        if not nama or not harga.isdigit() or int(harga) <= 0:
            return messagebox.showwarning("Peringatan", "Isi nama menu dan harga angka yang valid.")
        self.menu_list.append({"nama": self.emoji_otomatis(nama, kat), "kategori": kat, "harga": int(harga)})
        self.in_nama.delete(0, tk.END); self.in_harga.delete(0, tk.END); self.muat_menu()

    def muat_menu(self):
        [w.destroy() for w in self.grid_menu.winfo_children()]
        for idx, m in enumerate(self.menu_list):
            r, c = divmod(idx, 3); self.grid_menu.grid_columnconfigure(c, weight=1)
            btn = tk.Button(self.grid_menu, text=f"{m['nama']}\n🌸 {m['kategori']} 🌸\n{self.rp(m['harga'])}", font=self.f(9, True), bg=self.card_tint, fg=self.text_dark, activebackground=self.pink_soft, relief="flat", highlightbackground=self.border_soft, highlightthickness=1, height=3, wraplength=210, cursor="hand2", command=lambda item=m: self.buka_opsi(item))
            btn.grid(row=r, column=c, padx=5, pady=5, sticky="nsew"); self.pasang_hover(btn, self.card_tint, self.pink_soft)

    def buka_opsi(self, item):
        cfg = self.konfigurasi_opsi_menu(item)
        win = tk.Toplevel(self.root)
        win.title(f"✨ Opsi - {item['nama']}")
        win.geometry("420x460")
        win.configure(bg=self.bg_cream)
        win.transient(self.root)
        win.grab_set()

        outer, card = self.buat_kartu(win, bg=self.card_cream, padx=18, pady=16, shadow=True)
        outer.pack(fill="both", expand=True, padx=14, pady=14)

        tk.Label(card, text=item["nama"], font=self.f(12, True), bg=self.card_cream, fg=self.pink_main).pack(anchor="w")

        tk.Label(card, text=cfg["j1"], font=self.f(9, True), bg=self.card_cream, fg=self.text_dark).pack(anchor="w", pady=(8, 0))
        v1 = tk.StringVar(value=cfg["d1"])
        f1 = tk.Frame(card, bg=self.card_cream)
        f1.pack(fill="x", pady=(2, 8))
        for o in cfg["o1"]:
            tk.Radiobutton(f1, text=o, variable=v1, value=o, font=self.f(9, False), bg=self.card_cream, fg=self.text_dark, selectcolor=self.pink_soft).pack(side="left", padx=(0, 8))

        tk.Label(card, text=cfg["j2"], font=self.f(9, True), bg=self.card_cream, fg=self.text_dark).pack(anchor="w")
        v2 = tk.StringVar(value=cfg["d2"])
        f2 = tk.Frame(card, bg=self.card_cream)
        f2.pack(fill="x", pady=(2, 8))
        for o in cfg["o2"]:
            tk.Radiobutton(f2, text=o, variable=v2, value=o, font=self.f(9, False), bg=self.card_cream, fg=self.text_dark, selectcolor=self.pink_soft).pack(side="left", padx=(0, 8))

        checks = [(ad, tk.BooleanVar(value=False)) for ad in cfg["addons"]]
        f_add = tk.Frame(card, bg=self.bg_cream, highlightbackground=self.border_soft, highlightthickness=1, padx=10, pady=8)
        f_add.pack(fill="x", pady=(2, 10))
        for ad, var in checks:
            tk.Checkbutton(f_add, text=f"{ad['nama']} (+{self.rp(ad['harga'])})", variable=var, font=self.f(9, False), bg=self.bg_cream, fg=self.text_dark, selectcolor=self.pink_soft).pack(anchor="w")

        def tambah_item():
            pilih_add = [ad for ad, var in checks if var.get()]
            extra = sum(a["harga"] for a in pilih_add) + (7000 if "+Rp 7.000" in v2.get() else 0)
            opsi = f"{v1.get()}, {v2.get()}" + (" + " + ", ".join(a["nama"] for a in pilih_add) if pilih_add else "")
            label, satuan = f"{item['nama']} ({opsi})", item["harga"] + extra
            for k in self.keranjang:
                if k["label"] == label:
                    k["qty"] += 1
                    win.destroy()
                    self.update_cart()
                    return
            self.keranjang.append({"label": label, "harga": satuan, "qty": 1})
            win.destroy()
            self.update_cart()

        btn_ok = tk.Button(card, text="🍓 Tambah ke Pesanan", font=self.f(10, True), bg=self.pink_main, fg="white", activebackground=self.pink_deep, relief="flat", pady=7, cursor="hand2", command=tambah_item)
        btn_ok.pack(fill="x")
        self.pasang_hover(btn_ok, self.pink_main, self.pink_deep)

    def kosongkan_cart(self): self.keranjang = []; self.update_cart()
    def total_cart(self): return sum(k["harga"] * k["qty"] for k in self.keranjang)

    def update_cart(self):
        [self.tv_cart.delete(r) for r in self.tv_cart.get_children()]
        for k in self.keranjang: self.tv_cart.insert("", "end", values=(k["label"], k["qty"], self.rp(k["harga"] * k["qty"])))
        self.lbl_total.config(text=f"Total: {self.rp(self.total_cart())}"); self.update_qris_nominal_label(); self.hitung_kembali()

    def hitung_kembali(self):
        if not hasattr(self, "lbl_kembali") or not self.lbl_kembali.winfo_exists(): return
        raw = self.var_cash.get().strip().replace(".", "")
        if not raw.isdigit():
            self.lbl_kembali.config(text="Kembalian: Rp 0", fg=self.text_muted); return
        kembali = int(raw) - self.total_cart()
        self.lbl_kembali.config(text=f"Kembalian: {self.rp(kembali)}" if kembali >= 0 else f"Kurang: {self.rp(abs(kembali))}", fg=self.green_ok if kembali >= 0 else self.red_err)

    def proses_pembayaran(self):
        if not self.keranjang: return messagebox.showwarning("Kosong", "Pilih menu dulu.")
        self.buka_popup_qris() if self.metode_bayar.get() == "QRIS" else self.bayar_cash()

    def buka_popup_qris(self):
        tot, plg = self.total_cart(), self.in_pelanggan.get().strip() or "Pelanggan"
        win = tk.Toplevel(self.root); win.title(f"📱 Pembayaran QRIS — {self.rp(tot)}"); win.geometry("430x390"); win.configure(bg=self.bg_cream); win.transient(self.root); win.grab_set()
        outer, card = self.buat_kartu(win, bg=self.card_cream, padx=18, pady=16, shadow=True); outer.pack(fill="both", expand=True, padx=14, pady=14)
        tk.Label(card, text="📱 Instruksi Pembayaran QRIS", font=self.f(12, True), bg=self.card_cream, fg=self.pink_main).pack(anchor="w")

        box = tk.Frame(card, bg=self.pink_soft, highlightbackground=self.border_soft, highlightthickness=1, padx=12, pady=10); box.pack(fill="x", pady=10)
        tk.Label(box, text=f"Total Pembayaran: {self.rp(tot)}", font=self.f(11, True), bg=self.pink_soft, fg=self.pink_deep).pack(anchor="w")
        tk.Label(box, text=f"Silakan arahkan pelanggan untuk memindai kode QRIS di kasir sebesar {self.rp(tot)}.", font=self.f(9, False), bg=self.pink_soft, fg=self.text_dark, wraplength=350, justify="left").pack(anchor="w", pady=(4, 0))

        verif = {"ok": False}
        lbl_st = tk.Label(card, text="⏳ Status: Menunggu verifikasi penerimaan dana.", font=self.f(9, True), bg=self.card_cream, fg=self.amber_warn, wraplength=360, justify="left"); lbl_st.pack(anchor="w", pady=(0, 8))

        def cek_saldo():
            if messagebox.askyesno("Verifikasi QRIS", f"Apakah pembayaran {self.rp(tot)} atas nama {plg} sudah diterima?"):
                verif["ok"] = True; lbl_st.config(text=f"✅ Pembayaran {self.rp(tot)} telah terverifikasi.", fg=self.green_ok)
            else:
                verif["ok"] = False; lbl_st.config(text="❌ Pembayaran belum diterima.", fg=self.red_err)

        def lanjut():
            if not verif["ok"]: return messagebox.showwarning("Verifikasi Diperlukan", "Verifikasi penerimaan pembayaran QRIS terlebih dahulu.")
            self.selesaikan_pesanan("QRIS", tot, tot, 0, "Pembayaran Terverifikasi"); win.destroy()

        tk.Button(card, text="🔍 Verifikasi Penerimaan Saldo", font=self.f(9, True), bg=self.pink_soft, fg=self.text_dark, relief="flat", pady=6, cursor="hand2", command=cek_saldo).pack(fill="x", pady=(0, 6))
        btn_ok = tk.Button(card, text="💖 Konfirmasi & Lanjutkan ke Tracking", font=self.f(10, True), bg=self.pink_main, fg="white", relief="flat", pady=7, cursor="hand2", command=lanjut)
        btn_ok.pack(fill="x"); self.pasang_hover(btn_ok, self.pink_main, self.pink_deep)

    def bayar_cash(self):
        tot, raw = self.total_cart(), self.var_cash.get().strip().replace(".", "")
        if not raw.isdigit() or int(raw) < tot: return messagebox.showwarning("Cash Kurang", "Uang cash belum cukup.")
        self.selesaikan_pesanan("Cash", tot, int(raw), int(raw) - tot, "-")

    def selesaikan_pesanan(self, metode, total, bayar_nominal, kembali, status_qris):
        self.no_urut += 1; now = datetime.now()
        items = [f"{k['label']} x{k['qty']}" for k in self.keranjang]
        order = {"id": f"ORD-{self.no_urut:03d}", "pelanggan": self.in_pelanggan.get().strip() or "Pelanggan", "barista": self.barista_aktif, "metode": metode, "status_qris": status_qris, "items": items, "detail": "\n".join(items), "qty_total": sum(k["qty"] for k in self.keranjang), "total": total, "bayar": bayar_nominal, "kembali": kembali, "status": "Antrean", "tanggal": now.strftime("%Y-%m-%d"), "jam": now.strftime("%H:%M:%S"), "waktu_selesai": now.strftime("%Y-%m-%d %H:%M:%S")}
        self.pesanan_aktif.enqueue(order); self.keranjang = []; self.in_pelanggan.delete(0, tk.END); self.var_cash.set(""); self.update_cart()
        messagebox.showinfo("Berhasil", f"Pesanan {order['id']} ({metode}) masuk antrean!\nTotal: {self.rp(total)} | Kembalian: {self.rp(kembali)}")
        self.buka_tab("tracking")

    def tab_tracking(self):
        tk.Label(self.konten, text=f"⏱️ Tracking Pesanan Aktif — Queue ({len(self.pesanan_aktif)})", font=self.f(12, True), bg=self.bg_cream, fg=self.text_dark).pack(anchor="w", pady=(0, 10))
        if self.pesanan_aktif.is_empty():
            e_out, ein = self.buat_kartu(self.konten, bg=self.card_cream, padx=24, pady=60, shadow=True); e_out.pack(fill="both", expand=True)
            tk.Label(ein, text="🌸 Belum ada pesanan aktif. 🌸", font=self.f(11, True), bg=self.card_cream, fg=self.text_muted).pack(expand=True); return

        board = tk.Frame(self.konten, bg=self.bg_cream); board.pack(fill="both", expand=True)
        semua = self.pesanan_aktif.semua()
        for idx, (st, lbl_btn, next_st) in enumerate([("Antrean", "Racik ->", "Diramu"), ("Diramu", "Siap ->", "Siap"), ("Siap", "Selesai ✔", "Selesai")]):
            c_out, col = self.buat_kartu(board, bg=self.card_cream, padx=12, pady=12, shadow=True)
            c_out.grid(row=0, column=idx, sticky="nsew", padx=6); board.grid_columnconfigure(idx, weight=1); board.grid_rowconfigure(0, weight=1)
            items = [o for o in semua if o["status"] == st]
            tk.Label(col, text=f"🍓 {st} ({len(items)})", font=self.f(10, True), bg=self.pink_soft, fg=self.text_dark, pady=6).pack(fill="x", pady=(0, 10))
            for o in items:
                k = tk.Frame(col, bg=self.card_tint, highlightbackground=self.border_soft, highlightthickness=1, padx=10, pady=8); k.pack(fill="x", pady=(0, 8))
                tk.Label(k, text=f"🎀 {o['id']} - {o['pelanggan']} [{o['metode']}]", font=self.f(9, True), bg=self.card_tint, fg=self.pink_main).pack(anchor="w")
                tk.Label(k, text=o["detail"], font=self.f(8, False), bg=self.card_tint, fg=self.text_dark, wraplength=260, justify="left").pack(anchor="w", pady=4)
                tk.Button(k, text=lbl_btn, font=self.f(9, True), bg=self.pink_main, fg="white", relief="flat", pady=5, cursor="hand2", command=lambda ord_i=o, ns=next_st: self.geser(ord_i, ns)).pack(fill="x")

    def geser(self, order, next_st):
        if next_st == "Selesai":
            now = datetime.now(); order["status"] = "Selesai"; order["waktu_selesai"] = now.strftime("%Y-%m-%d %H:%M:%S")
            self.pesanan_aktif.remove(order); self.riwayat_pesanan.push(order); self.simpan_riwayat_tersimpan(); self.update_omzet_nav()
        else:
            order["status"] = next_st
        self.buka_tab("tracking")

    def tab_riwayat(self):
        omzet, laku = self.ringkasan_hari_ini()
        omzet_bulan, laku_bulan = self.ringkasan_sebulan()
        h_out, head = self.buat_kartu(self.konten, bg=self.card_cream, padx=16, pady=12, shadow=True); h_out.pack(fill="x", pady=(0, 12))
        tk.Label(head, text=f"✨ Omzet Hari Ini: {self.rp(omzet)} ({laku} item)", font=self.f(10, True), bg=self.card_cream, fg=self.pink_main).pack(side="left")
        tk.Label(head, text=f"🗓️ Omzet 30 Hari: {self.rp(omzet_bulan)} ({laku_bulan} item)", font=self.f(10, True), bg=self.card_cream, fg=self.pink_deep).pack(side="left", padx=(16, 0))
        tk.Label(head, text=f"🍓 Tersimpan {self.MASA_SIMPAN_HARI} Hari", font=self.f(10, True), bg=self.card_cream, fg=self.text_dark).pack(side="right")

        if self.riwayat_pesanan.is_empty():
            e_out, ein = self.buat_kartu(self.konten, bg=self.card_cream, padx=24, pady=60, shadow=True); e_out.pack(fill="both", expand=True)
            tk.Label(ein, text="🍓 Riwayat pesanan masih kosong. 🍓", font=self.f(11, True), bg=self.card_cream, fg=self.text_muted).pack(expand=True); return

        cols = ("id", "tanggal", "jam", "barista", "pelanggan", "metode", "detail", "total", "bayar", "kembali")
        t_out, wrap = self.buat_kartu(self.konten, bg=self.card_cream, padx=4, pady=4, shadow=True); t_out.pack(fill="both", expand=True)
        tv = ttk.Treeview(wrap, columns=cols, show="headings")
        for c in cols: tv.heading(c, text=c.upper()); tv.column(c, width=110 if c != "detail" else 340)
        for o in self.riwayat_pesanan.urutan_terbaru():
            tv.insert("", "end", values=(o["id"], o.get("tanggal", "-"), o.get("jam", "-"), o.get("barista", "-"), o.get("pelanggan", "-"), o.get("metode", "Cash"), " | ".join(o.get("items") or []), self.rp(o["total"]), self.rp(o.get("bayar", o["total"])), self.rp(o.get("kembali", 0))))
        tv.pack(fill="both", expand=True)


if __name__ == "__main__":
    root = tk.Tk()
    VelvetCremeApp(root)
    root.mainloop()