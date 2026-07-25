import os
import sqlite3
import sys
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk

# --- HIGH DPI AWARENESS (Ekran Çözünürlüğü ve Ölçeklendirme Uyumlaştırması) ---
try:
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(2)  # Process Per Monitor DPI Aware
except Exception:
    try:
        import ctypes
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

# --- 1. DİNAMİK VERİ TABANI AYARLARI (.EXE UYUMLU) ---
if getattr(sys, 'frozen', False):
    uygulama_yolu = os.path.dirname(sys.executable)
else:
    uygulama_yolu = os.path.dirname(os.path.abspath(__file__))

db_yolu = os.path.join(uygulama_yolu, "subsplit.db")
baglanti = sqlite3.connect(db_yolu)
uygulama_verisi = baglanti.cursor()

uygulama_verisi.execute("""
    CREATE TABLE IF NOT EXISTS abonelikler (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        isim TEXT NOT NULL,
        fiyat REAL NOT NULL,
        kisi_sayisi INTEGER NOT NULL,
        fatura_gunu INTEGER NOT NULL,
        para_birimi TEXT DEFAULT 'TL'
    )
""")
baglanti.commit()

try:
    uygulama_verisi.execute("ALTER TABLE abonelikler ADD COLUMN para_birimi TEXT DEFAULT 'TL'")
    baglanti.commit()
except sqlite3.OperationalError:
    pass

secili_id = None
aktif_dil = "TR"
sutunlar = ("isim", "toplam_fiyat", "kisi", "kisi_basi", "gun")

# --- 2. DİL SÖZLÜĞÜ ---
DIL_PAKETI = {
    "TR": {
        "pencere_baslik": "SubSplit - Abonelik Takip Otomasyonu",
        "panel_baslik": "SubSplit Dashboard",
        "lbl_form_baslik": "Abonelik Ekle / Düzenle",
        "lbl_isim": "Abonelik Adı",
        "lbl_fiyat": "Aylık Toplam Fiyat",
        "lbl_kisi": "Ortak Kişi Sayısı",
        "lbl_gun": "Fatura Günü (1-31)",
        "lbl_doviz": "Para Birimi",
        "btn_kaydet": "➕ Yeni Kayıt Ekle",
        "btn_guncelle": "✏️ Değişiklikleri Güncelle",
        "btn_temizle": "🔄 Formu Temizle",
        "btn_sil": "🗑️ Seçili Aboneliği Sil",
        "lbl_liste": "Kayıtlı Abonelikleriniz",
        "lbl_arama_placeholder": "Abonelik adıyla ara...",
        "kpi_toplam_harcama": "Aylık Toplam Harcama",
        "kpi_kisi_basi": "Kişi Başı Ortalama",
        "kpi_toplam_abonelik": "Aktif Abonelik Sayısı",
        "tablo_isim": "Abonelik Adı",
        "tablo_fiyat": "Toplam Fiyat",
        "tablo_kisi": "Kişi Sayısı",
        "tablo_kisi_basi": "Kişi Başı",
        "tablo_gun": "Fatura Günü",
        "msg_eksik_baslik": "Eksik Bilgi",
        "msg_eksik_detay": "Lütfen tüm alanları doldurun!",
        "msg_harf_baslik": "Hatalı Giriş",
        "msg_harf_detay": "Abonelik adı geçerli metin içermelidir!",
        "msg_kayit_baslik": "Başarılı",
        "msg_kayit_detay": " başarıyla kaydedildi!",
        "msg_guncelle_detay": "Abonelik başarıyla güncellendi!",
        "msg_secim_baslik": "Seçim Yapılmadı",
        "msg_secim_detay_g": "Lütfen önce alttaki tablodan güncellenecek aboneliğe tıklayın!",
        "msg_secim_detay_s": "Lütfen silmek istediğiniz aboneliğe tablodan tıklayın!",
        "msg_sil_onay_baslik": "Silme Onayı",
        "msg_sil_onay_detay": " aboneliğini silmek istediğinize emin misiniz?",
        "msg_sil_basarili": " başarıyla silindi.",
        "msg_format_baslik": "Hatalı Format",
        "msg_format_detay": "Fiyat, Kişi Sayısı ve Fatura Günü alanlarına geçerli sayı yazmalısınız!"
    },
    "EN": {
        "pencere_baslik": "SubSplit - Subscription Manager",
        "panel_baslik": "SubSplit Dashboard",
        "lbl_form_baslik": "Add / Edit Subscription",
        "lbl_isim": "Subscription Name",
        "lbl_fiyat": "Monthly Total Price",
        "lbl_kisi": "Number of Shared People",
        "lbl_gun": "Billing Day (1-31)",
        "lbl_doviz": "Currency",
        "btn_kaydet": "➕ Add New Record",
        "btn_guncelle": "✏️ Update Changes",
        "btn_temizle": "🔄 Clear Form",
        "btn_sil": "🗑️ Delete Selected",
        "lbl_liste": "Registered Subscriptions",
        "lbl_arama_placeholder": "Search by name...",
        "kpi_toplam_harcama": "Total Monthly Spend",
        "kpi_kisi_basi": "Avg Per Person",
        "kpi_toplam_abonelik": "Active Subscriptions",
        "tablo_isim": "Subscription Name",
        "tablo_fiyat": "Total Price",
        "tablo_kisi": "People Count",
        "tablo_kisi_basi": "Per Person",
        "tablo_gun": "Billing Day",
        "msg_eksik_baslik": "Missing Info",
        "msg_eksik_detay": "Please fill in all fields!",
        "msg_harf_baslik": "Invalid Input",
        "msg_harf_detay": "Subscription name must contain valid text!",
        "msg_kayit_baslik": "Success",
        "msg_kayit_detay": " successfully saved!",
        "msg_guncelle_detay": "Subscription successfully updated!",
        "msg_secim_baslik": "No Selection",
        "msg_secim_detay_g": "Please select a subscription from the table to update!",
        "msg_secim_detay_s": "Please select a subscription from the table to delete!",
        "msg_sil_onay_baslik": "Delete Confirmation",
        "msg_sil_onay_detay": " Are you sure you want to delete this subscription?",
        "msg_sil_basarili": " successfully deleted.",
        "msg_format_baslik": "Invalid Format",
        "msg_format_detay": "You must enter numbers in Price, Shared People, and Billing Day fields!"
    }
}


# --- 3. FONKSİYONLAR ---
def para_sembolu_getir(birim):
    if birim == "USD":
        return "$"
    if birim == "EUR":
        return "€"
    return " TL"


def para_biçimlendir(tutar, birim):
    sembol = para_sembolu_getir(birim)
    if birim == "TL":
        return f"{tutar:.2f}{sembol}"
    return f"{sembol}{tutar:.2f}"


def dil_degistir(secilen_dil):
    global aktif_dil
    aktif_dil = secilen_dil

    pencere.title(DIL_PAKETI[aktif_dil]["pencere_baslik"])
    panel_baslik_etiketi.config(text=DIL_PAKETI[aktif_dil]["panel_baslik"])
    form_baslik_etiketi.config(text=DIL_PAKETI[aktif_dil]["lbl_form_baslik"])
    lbl_isim.config(text=DIL_PAKETI[aktif_dil]["lbl_isim"])
    lbl_fiyat.config(text=DIL_PAKETI[aktif_dil]["lbl_fiyat"])
    lbl_kisi.config(text=DIL_PAKETI[aktif_dil]["lbl_kisi"])
    lbl_gun.config(text=DIL_PAKETI[aktif_dil]["lbl_gun"])
    lbl_doviz.config(text=DIL_PAKETI[aktif_dil]["lbl_doviz"])
    
    kaydet_butonu.config(text=DIL_PAKETI[aktif_dil]["btn_kaydet"])
    guncelle_butonu.config(text=DIL_PAKETI[aktif_dil]["btn_guncelle"])
    temizle_butonu.config(text=DIL_PAKETI[aktif_dil]["btn_temizle"])
    sil_butonu.config(text=DIL_PAKETI[aktif_dil]["btn_sil"])
    
    lbl_liste_baslik.config(text=DIL_PAKETI[aktif_dil]["lbl_liste"])

    lbl_kpi1_title.config(text=DIL_PAKETI[aktif_dil]["kpi_toplam_harcama"])
    lbl_kpi2_title.config(text=DIL_PAKETI[aktif_dil]["kpi_kisi_basi"])
    lbl_kpi3_title.config(text=DIL_PAKETI[aktif_dil]["kpi_toplam_abonelik"])

    tablo.heading("isim", text=DIL_PAKETI[aktif_dil]["tablo_isim"])
    tablo.heading("toplam_fiyat", text=DIL_PAKETI[aktif_dil]["tablo_fiyat"])
    tablo.heading("kisi", text=DIL_PAKETI[aktif_dil]["tablo_kisi"])
    tablo.heading("kisi_basi", text=DIL_PAKETI[aktif_dil]["tablo_kisi_basi"])
    tablo.heading("gun", text=DIL_PAKETI[aktif_dil]["tablo_gun"])

    if aktif_dil == "TR":
        btn_tr.config(bg="#6366F1", fg="white")
        btn_en.config(bg="#334155", fg="#94A3B8")
    else:
        btn_tr.config(bg="#334155", fg="#94A3B8")
        btn_en.config(bg="#6366F1", fg="white")


def abonelikleri_listele(arama_kriteri=""):
    for sira in tablo.get_children():
        tablo.delete(sira)

    if arama_kriteri.strip():
        uygulama_verisi.execute(
            "SELECT id, isim, fiyat, kisi_sayisi, fatura_gunu, para_birimi FROM abonelikler WHERE isim LIKE ? ORDER BY id DESC",
            (f"%{arama_kriteri.strip()}%",)
        )
    else:
        uygulama_verisi.execute(
            "SELECT id, isim, fiyat, kisi_sayisi, fatura_gunu, para_birimi FROM abonelikler ORDER BY id DESC"
        )
    
    veriler = uygulama_verisi.fetchall()

    toplam_tl = 0.0
    toplam_usd = 0.0
    toplam_eur = 0.0
    toplam_kisi_basi_tl = 0.0
    toplam_kisi_basi_usd = 0.0
    toplam_kisi_basi_eur = 0.0
    toplam_kayit = len(veriler)

    for count, veri in enumerate(veriler):
        id_no, isim, fiyat, kisi_sayisi, fatura_gunu, para_birimi = veri
        kisi_basi = fiyat / kisi_sayisi if kisi_sayisi > 0 else fiyat

        if para_birimi == "USD":
            toplam_usd += fiyat
            toplam_kisi_basi_usd += kisi_basi
        elif para_birimi == "EUR":
            toplam_eur += fiyat
            toplam_kisi_basi_eur += kisi_basi
        else:
            toplam_tl += fiyat
            toplam_kisi_basi_tl += kisi_basi

        fiyat_gosterim = para_biçimlendir(fiyat, para_birimi)
        kisi_basi_gosterim = para_biçimlendir(kisi_basi, para_birimi)

        etiket = "cift" if count % 2 == 0 else "tek"
        tablo.insert("", tk.END, iid=id_no, values=(isim, fiyat_gosterim, kisi_sayisi, kisi_basi_gosterim, fatura_gunu),
                     tags=(etiket,))

    # KPI Metriklerini Güncelle
    harcama_metinleri = []
    if toplam_tl > 0 or (toplam_usd == 0 and toplam_eur == 0):
        harcama_metinleri.append(f"{toplam_tl:.2f} TL")
    if toplam_usd > 0:
        harcama_metinleri.append(f"${toplam_usd:.2f}")
    if toplam_eur > 0:
        harcama_metinleri.append(f"€{toplam_eur:.2f}")
    lbl_kpi1_val.config(text=" | ".join(harcama_metinleri))

    kisi_basi_metinleri = []
    if toplam_kisi_basi_tl > 0 or (toplam_kisi_basi_usd == 0 and toplam_kisi_basi_eur == 0):
        kisi_basi_metinleri.append(f"{toplam_kisi_basi_tl:.2f} TL")
    if toplam_kisi_basi_usd > 0:
        kisi_basi_metinleri.append(f"${toplam_kisi_basi_usd:.2f}")
    if toplam_kisi_basi_eur > 0:
        kisi_basi_metinleri.append(f"€{toplam_kisi_basi_eur:.2f}")
    lbl_kpi2_val.config(text=" | ".join(kisi_basi_metinleri))

    lbl_kpi3_val.config(text=str(toplam_kayit))


def abonelik_kaydet():
    isim = isim_giris.get().strip()
    fiyat_metin = fiyat_giris.get().strip()
    kisi_metin = kisi_giris.get().strip()
    gun_metin = gun_giris.get().strip()
    para_birimi = doviz_secim.get()

    if not lazy_control(isim, fiyat_metin, kisi_metin, gun_metin):
        return

    try:
        fiyat = float(fiyat_metin.replace(",", "."))
        kisi_sayisi = int(kisi_metin)
        fatura_gunu = int(gun_metin)

        if kisi_sayisi <= 0:
            messagebox.showwarning(DIL_PAKETI[aktif_dil]["msg_format_baslik"], "Kişi sayısı 1 veya daha büyük olmalıdır!")
            return
        if not (1 <= fatura_gunu <= 31):
            messagebox.showwarning(DIL_PAKETI[aktif_dil]["msg_format_baslik"], "Fatura günü 1 ile 31 arasında olmalıdır!")
            return

        uygulama_verisi.execute("""
            INSERT INTO abonelikler (isim, fiyat, kisi_sayisi, fatura_gunu, para_birimi)
            VALUES (?, ?, ?, ?, ?)
        """, (isim, fiyat, kisi_sayisi, fatura_gunu, para_birimi))
        baglanti.commit()

        messagebox.showinfo(DIL_PAKETI[aktif_dil]["msg_kayit_baslik"],
                            f"'{isim}'{DIL_PAKETI[aktif_dil]['msg_kayit_detay']}")
        kutulari_temizle()
        abonelikleri_listele(arama_giris.get())

    except ValueError:
        messagebox.showerror(DIL_PAKETI[aktif_dil]["msg_format_baslik"], DIL_PAKETI[aktif_dil]["msg_format_detay"])


def abonelik_sec(event):
    global secili_id
    secili_satir = tablo.focus()
    if not secili_satir:
        return

    secili_id = secili_satir
    veriler = tablo.item(secili_satir)["values"]

    uygulama_verisi.execute("SELECT para_birimi FROM abonelikler WHERE id = ?", (secili_id,))
    birim_sonuc = uygulama_verisi.fetchone()
    birim = birim_sonuc[0] if birim_sonuc else "TL"

    kutulari_temizle(reseti_id_tut=True)
    isim_giris.insert(0, veriler[0])

    ham_fiyat = str(veriler[1]).replace(" TL", "").replace("$", "").replace("€", "").strip()
    fiyat_giris.insert(0, ham_fiyat)

    kisi_giris.insert(0, veriler[2])
    gun_giris.insert(0, veriler[4])
    doviz_secim.set(birim)


def abonelik_guncelle():
    global secili_id
    if secili_id is None:
        messagebox.showwarning(DIL_PAKETI[aktif_dil]["msg_secim_baslik"], DIL_PAKETI[aktif_dil]["msg_secim_detay_g"])
        return

    isim = isim_giris.get().strip()
    fiyat_metin = fiyat_giris.get().strip()
    kisi_metin = kisi_giris.get().strip()
    gun_metin = gun_giris.get().strip()
    para_birimi = doviz_secim.get()

    if not lazy_control(isim, fiyat_metin, kisi_metin, gun_metin):
        return

    try:
        fiyat = float(fiyat_metin.replace(",", "."))
        kisi_sayisi = int(kisi_metin)
        fatura_gunu = int(gun_metin)

        if kisi_sayisi <= 0 or not (1 <= fatura_gunu <= 31):
            messagebox.showwarning(DIL_PAKETI[aktif_dil]["msg_format_baslik"], DIL_PAKETI[aktif_dil]["msg_format_detay"])
            return

        uygulama_verisi.execute("""
            UPDATE abonelikler
            SET isim        = ?,
                fiyat       = ?,
                kisi_sayisi = ?,
                fatura_gunu = ?,
                para_birimi = ?
            WHERE id = ?
        """, (isim, fiyat, kisi_sayisi, fatura_gunu, para_birimi, secili_id))
        baglanti.commit()

        messagebox.showinfo(DIL_PAKETI[aktif_dil]["msg_kayit_baslik"], DIL_PAKETI[aktif_dil]["msg_guncelle_detay"])
        kutulari_temizle()
        abonelikleri_listele(arama_giris.get())

    except ValueError:
        messagebox.showerror(DIL_PAKETI[aktif_dil]["msg_format_baslik"], DIL_PAKETI[aktif_dil]["msg_format_detay"])


def abonelik_sil():
    global secili_id
    try:
        secili_satir = tablo.focus()
        if not secili_satir:
            messagebox.showwarning(DIL_PAKETI[aktif_dil]["msg_secim_baslik"],
                                   DIL_PAKETI[aktif_dil]["msg_secim_detay_s"])
            return

        abonelik_adi = tablo.item(secili_satir)["values"][0]
        onay = messagebox.askyesno(DIL_PAKETI[aktif_dil]["msg_sil_onay_baslik"],
                                   f"'{abonelik_adi}'{DIL_PAKETI[aktif_dil]['msg_sil_onay_detay']}")

        if onay:
            uygulama_verisi.execute("DELETE FROM abonelikler WHERE id = ?", (secili_satir,))
            baglanti.commit()
            messagebox.showinfo(DIL_PAKETI[aktif_dil]["msg_kayit_baslik"],
                                f"'{abonelik_adi}'{DIL_PAKETI[aktif_dil]['msg_sil_basarili']}")
            kutulari_temizle()
            abonelikleri_listele(arama_giris.get())

    except Exception as hata:
        messagebox.showerror("Hata / Error", f"{hata}")


def lazy_control(isim, f, k, g):
    if not (isim and f and k and g):
        messagebox.showwarning(DIL_PAKETI[aktif_dil]["msg_eksik_baslik"], DIL_PAKETI[aktif_dil]["msg_eksik_detay"])
        return False
    return True


def kutulari_temizle(reseti_id_tut=False):
    global secili_id
    if not reseti_id_tut:
        secili_id = None
    isim_giris.delete(0, tk.END)
    fiyat_giris.delete(0, tk.END)
    kisi_giris.delete(0, tk.END)
    gun_giris.delete(0, tk.END)
    doviz_secim.set("TL")


def canlı_arama(event=None):
    abonelikleri_listele(arama_giris.get())


# --- 4. GÖRSEL ARAYÜZ (MODERN SLATE DARK THEME & DYNAMIC RESPONSIVE LAYOUT) ---
pencere = tk.Tk()
pencere.title(DIL_PAKETI[aktif_dil]["pencere_baslik"])

# Çözünürlük ayarları: Başlangıçta 1180x740, minsize 960x640 ve tam ekran (zoomed)
pencere.geometry("1180x740")
pencere.minsize(960, 640)
try:
    pencere.state('zoomed')
except Exception:
    pass

pencere.configure(bg="#0F172A")  # Modern Dark Slate 900 Background

# TTK Stil Ayarları
stil = ttk.Style()
stil.theme_use("clam")

stil.configure("Treeview",
               background="#1E293B",
               foreground="#F8FAFC",
               fieldbackground="#1E293B",
               rowheight=38,
               borderwidth=0,
               font=("Segoe UI", 10))

stil.configure("Treeview.Heading",
               background="#334155",
               foreground="#F8FAFC",
               font=("Segoe UI", 10, "bold"),
               borderwidth=0,
               relief="flat")

stil.map("Treeview.Heading",
         background=[('active', '#475569'), ('pressed', '#64748B')])

stil.map("Treeview",
         background=[("selected", "#6366F1")],
         foreground=[("selected", "#FFFFFF")])

# Modern Scrollbar Stili
stil.configure("Vertical.TScrollbar",
               background="#334155",
               troughcolor="#1E293B",
               bordercolor="#1E293B",
               arrowcolor="#94A3B8",
               relief="flat")

# --- KÖK DÜZENİ (Grid Weight Tanımları - Responsive Esneklik) ---
pencere.columnconfigure(0, weight=1)
pencere.rowconfigure(0, weight=0)  # Top Bar
pencere.rowconfigure(1, weight=1)  # Ana İçerik Alanı

# 1. TOP HEADER (ÜST BAŞLIK VE DİL SEÇİMİ)
top_bar = tk.Frame(pencere, bg="#0F172A", height=60)
top_bar.grid(row=0, column=0, sticky="ew", padx=25, pady=(15, 10))
top_bar.columnconfigure(0, weight=1)

header_title_frame = tk.Frame(top_bar, bg="#0F172A")
header_title_frame.grid(row=0, column=0, sticky="w")

logo_label = tk.Label(header_title_frame, text="⚡", font=("Segoe UI", 22), bg="#0F172A", fg="#6366F1")
logo_label.pack(side="left", padx=(0, 8))

panel_baslik_etiketi = tk.Label(header_title_frame, text=DIL_PAKETI[aktif_dil]["panel_baslik"],
                                font=("Segoe UI", 18, "bold"), bg="#0F172A", fg="#F8FAFC")
panel_baslik_etiketi.pack(side="left")

# Dil Butonları Paneli
dil_cercevesi = tk.Frame(top_bar, bg="#0F172A")
dil_cercevesi.grid(row=0, column=1, sticky="e")

btn_tr = tk.Button(dil_cercevesi, text="TR", command=lambda: dil_degistir("TR"),
                   font=("Segoe UI", 9, "bold"), relief="flat", bd=0, width=5, height=1,
                   cursor="hand2", bg="#6366F1", fg="white", activebackground="#4F46E5", activeforeground="white")
btn_tr.pack(side="left", padx=3)

btn_en = tk.Button(dil_cercevesi, text="EN", command=lambda: dil_degistir("EN"),
                   font=("Segoe UI", 9, "bold"), relief="flat", bd=0, width=5, height=1,
                   cursor="hand2", bg="#334155", fg="#94A3B8", activebackground="#475569", activeforeground="white")
btn_en.pack(side="left", padx=3)

# 2. MAIN CONTAINER (SOL: FORM PANELİ, SAĞ: TABLO VE DASHBOARD)
main_container = tk.Frame(pencere, bg="#0F172A")
main_container.grid(row=1, column=0, sticky="nsew", padx=25, pady=(0, 20))
main_container.columnconfigure(0, weight=0, minsize=340)  # Sol Form Paneli Sabit/Orantılı
main_container.columnconfigure(1, weight=1)              # Sağ Tablo Paneli Esnek Büyür
main_container.rowconfigure(0, weight=1)

# --- SOL KISIM: KART GÖRÜNÜMLÜ FORM PANELİ ---
form_card = tk.Frame(main_container, bg="#1E293B", highlightbackground="#334155", highlightthickness=1)
form_card.grid(row=0, column=0, sticky="nsew", padx=(0, 15))

form_baslik_etiketi = tk.Label(form_card, text=DIL_PAKETI[aktif_dil]["lbl_form_baslik"],
                               font=("Segoe UI", 13, "bold"), bg="#1E293B", fg="#F8FAFC")
form_baslik_etiketi.pack(anchor="w", padx=20, pady=(20, 15))


def modern_input_olustur(parent, metin_anahtari):
    lbl = tk.Label(parent, text=DIL_PAKETI[aktif_dil][metin_anahtari], font=("Segoe UI", 9, "bold"),
                   bg="#1E293B", fg="#94A3B8")
    lbl.pack(anchor="w", padx=20, pady=(6, 2))

    kutu_cerceve = tk.Frame(parent, bg="#0F172A", bd=0, highlightbackground="#334155", highlightthickness=1)
    kutu_cerceve.pack(fill="x", padx=20, pady=(0, 8))

    entry = tk.Entry(kutu_cerceve, font=("Segoe UI", 11), bg="#0F172A", fg="#F8FAFC",
                     insertbackground="#F8FAFC", relief="flat", bd=6)
    entry.pack(fill="x")
    return lbl, entry


lbl_isim, isim_giris = modern_input_olustur(form_card, "lbl_isim")
lbl_fiyat, fiyat_giris = modern_input_olustur(form_card, "lbl_fiyat")

# Para Birimi Seçimi (Segmented Radio)
lbl_doviz = tk.Label(form_card, text=DIL_PAKETI[aktif_dil]["lbl_doviz"], font=("Segoe UI", 9, "bold"),
                     bg="#1E293B", fg="#94A3B8")
lbl_doviz.pack(anchor="w", padx=20, pady=(6, 2))

doviz_secim = tk.StringVar(value="TL")
doviz_cerceve = tk.Frame(form_card, bg="#0F172A", highlightbackground="#334155", highlightthickness=1)
doviz_cerceve.pack(anchor="w", padx=20, pady=(0, 8), fill="x")

for birim in ["TL", "USD", "EUR"]:
    rb = tk.Radiobutton(doviz_cerceve, text=birim, variable=doviz_secim, value=birim,
                        bg="#0F172A", fg="#F8FAFC", selectcolor="#1E293B",
                        activebackground="#0F172A", activeforeground="#F8FAFC",
                        font=("Segoe UI", 9, "bold"), bd=0, highlightthickness=0,
                        padx=15, pady=4, cursor="hand2")
    rb.pack(side="left", expand=True)

lbl_kisi, kisi_giris = modern_input_olustur(form_card, "lbl_kisi")
lbl_gun, gun_giris = modern_input_olustur(form_card, "lbl_gun")

# Form Butonları
form_btn_container = tk.Frame(form_card, bg="#1E293B")
form_btn_container.pack(fill="x", padx=20, pady=(15, 20))

kaydet_butonu = tk.Button(form_btn_container, text=DIL_PAKETI[aktif_dil]["btn_kaydet"], command=abonelik_kaydet,
                          bg="#6366F1", fg="white", font=("Segoe UI", 10, "bold"), relief="flat", bd=0,
                          height=2, cursor="hand2", activebackground="#4F46E5", activeforeground="white")
kaydet_butonu.pack(fill="x", pady=(0, 8))

guncelle_butonu = tk.Button(form_btn_container, text=DIL_PAKETI[aktif_dil]["btn_guncelle"], command=abonelik_guncelle,
                            bg="#F59E0B", fg="#0F172A", font=("Segoe UI", 10, "bold"), relief="flat", bd=0,
                            height=2, cursor="hand2", activebackground="#D97706", activeforeground="#0F172A")
guncelle_butonu.pack(fill="x", pady=(0, 8))

temizle_butonu = tk.Button(form_btn_container, text=DIL_PAKETI[aktif_dil]["btn_temizle"],
                           command=lambda: kutulari_temizle(),
                           bg="#334155", fg="#F8FAFC", font=("Segoe UI", 9, "bold"), relief="flat", bd=0,
                           height=1, cursor="hand2", activebackground="#475569", activeforeground="#F8FAFC")
temizle_butonu.pack(fill="x")


# --- SAĞ KISIM: DASHBOARD & İSTATİSTİK KARTLARI + TABLO ---
right_panel = tk.Frame(main_container, bg="#0F172A")
right_panel.grid(row=0, column=1, sticky="nsew")
right_panel.columnconfigure(0, weight=1)
right_panel.rowconfigure(0, weight=0)  # İstatistik Kartları
right_panel.rowconfigure(1, weight=0)  # Arama ve Başlık Barı
right_panel.rowconfigure(2, weight=1)  # Tablo
right_panel.rowconfigure(3, weight=0)  # Sil Butonu

# ÖZET İSTATİSTİK KARTLARI (KPI)
kpi_container = tk.Frame(right_panel, bg="#0F172A")
kpi_container.grid(row=0, column=0, sticky="ew", pady=(0, 15))
kpi_container.columnconfigure(0, weight=1)
kpi_container.columnconfigure(1, weight=1)
kpi_container.columnconfigure(2, weight=1)


def kpi_kart_olustur(parent, col, icon, initial_title, accent_color):
    card = tk.Frame(parent, bg="#1E293B", highlightbackground="#334155", highlightthickness=1)
    card.grid(row=0, column=col, sticky="ew", padx=(0 if col == 0 else 8, 0 if col == 2 else 8))

    top_f = tk.Frame(card, bg="#1E293B")
    top_f.pack(fill="x", padx=15, pady=(12, 4))

    icon_lbl = tk.Label(top_f, text=icon, font=("Segoe UI", 14), bg="#1E293B", fg=accent_color)
    icon_lbl.pack(side="left")

    title_lbl = tk.Label(top_f, text=initial_title, font=("Segoe UI", 9, "bold"), bg="#1E293B", fg="#94A3B8")
    title_lbl.pack(side="left", padx=6)

    val_lbl = tk.Label(card, text="0.00 TL", font=("Segoe UI", 13, "bold"), bg="#1E293B", fg="#F8FAFC")
    val_lbl.pack(anchor="w", padx=15, pady=(0, 12))

    return title_lbl, val_lbl


lbl_kpi1_title, lbl_kpi1_val = kpi_kart_olustur(kpi_container, 0, "💳", DIL_PAKETI[aktif_dil]["kpi_toplam_harcama"], "#6366F1")
lbl_kpi2_title, lbl_kpi2_val = kpi_kart_olustur(kpi_container, 1, "👥", DIL_PAKETI[aktif_dil]["kpi_kisi_basi"], "#10B981")
lbl_kpi3_title, lbl_kpi3_val = kpi_kart_olustur(kpi_container, 2, "📌", DIL_PAKETI[aktif_dil]["kpi_toplam_abonelik"], "#F59E0B")

# ARAMA & TABLO BAŞLIĞI BARI
action_bar = tk.Frame(right_panel, bg="#0F172A")
action_bar.grid(row=1, column=0, sticky="ew", pady=(0, 10))
action_bar.columnconfigure(0, weight=1)

lbl_liste_baslik = tk.Label(action_bar, text=DIL_PAKETI[aktif_dil]["lbl_liste"],
                            font=("Segoe UI", 13, "bold"), bg="#0F172A", fg="#F8FAFC")
lbl_liste_baslik.grid(row=0, column=0, sticky="w")

search_box_frame = tk.Frame(action_bar, bg="#1E293B", highlightbackground="#334155", highlightthickness=1)
search_box_frame.grid(row=0, column=1, sticky="e")

search_icon = tk.Label(search_box_frame, text="🔍", font=("Segoe UI", 9), bg="#1E293B", fg="#94A3B8")
search_icon.pack(side="left", padx=(8, 2))

arama_giris = tk.Entry(search_box_frame, font=("Segoe UI", 9), bg="#1E293B", fg="#F8FAFC",
                       insertbackground="#F8FAFC", relief="flat", width=22, bd=4)
arama_giris.pack(side="left")
arama_giris.bind("<KeyRelease>", canlı_arama)

# TABLO ALANI (TREEVIEW + SCROLLBAR)
table_card = tk.Frame(right_panel, bg="#1E293B", highlightbackground="#334155", highlightthickness=1)
table_card.grid(row=2, column=0, sticky="nsew")
table_card.columnconfigure(0, weight=1)
table_card.rowconfigure(0, weight=1)

tablo = ttk.Treeview(table_card, columns=sutunlar, show="headings", style="Treeview")

scrollbar = ttk.Scrollbar(table_card, orient="vertical", command=tablo.yview, style="Vertical.TScrollbar")
tablo.configure(yscrollcommand=scrollbar.set)

tablo.grid(row=0, column=0, sticky="nsew")
scrollbar.grid(row=0, column=1, sticky="ns")

tablo.heading("isim", text=DIL_PAKETI[aktif_dil]["tablo_isim"])
tablo.heading("toplam_fiyat", text=DIL_PAKETI[aktif_dil]["tablo_fiyat"])
tablo.heading("kisi", text=DIL_PAKETI[aktif_dil]["tablo_kisi"])
tablo.heading("kisi_basi", text=DIL_PAKETI[aktif_dil]["tablo_kisi_basi"])
tablo.heading("gun", text=DIL_PAKETI[aktif_dil]["tablo_gun"])

tablo.tag_configure("cift", background="#1E293B", foreground="#F8FAFC")
tablo.tag_configure("tek", background="#17202E", foreground="#F8FAFC")

tablo.bind("<<TreeviewSelect>>", abonelik_sec)


# TABLO SÜTUN GENİŞLİKLERİNİ DİNAMİK ORANTILAMA (Responsive Table Columns)
def tablo_sutunlarini_orantila(event=None):
    toplam_genislik = tablo.winfo_width()
    if toplam_genislik > 100:
        tablo.column("isim", width=int(toplam_genislik * 0.32), anchor="w")
        tablo.column("toplam_fiyat", width=int(toplam_genislik * 0.20), anchor="center")
        tablo.column("kisi", width=int(toplam_genislik * 0.14), anchor="center")
        tablo.column("kisi_basi", width=int(toplam_genislik * 0.20), anchor="center")
        tablo.column("gun", width=int(toplam_genislik * 0.14), anchor="center")


tablo.bind("<Configure>", tablo_sutunlarini_orantila)

# ALT AKSİYON BARI (SİLME BUTONU)
bottom_bar = tk.Frame(right_panel, bg="#0F172A")
bottom_bar.grid(row=3, column=0, sticky="ew", pady=(12, 0))

sil_butonu = tk.Button(bottom_bar, text=DIL_PAKETI[aktif_dil]["btn_sil"], command=abonelik_sil,
                       bg="#EF4444", fg="white", font=("Segoe UI", 10, "bold"), relief="flat", bd=0,
                       height=1, cursor="hand2", activebackground="#DC2626", activeforeground="white",
                       padx=20, pady=6)
sil_butonu.pack(side="right")

# Pencere ikonu
try:
    pencere.iconbitmap(os.path.join(uygulama_yolu, "logo.ico"))
except Exception:
    pass

dil_degistir("TR")
abonelikleri_listele()

pencere.mainloop()
baglanti.close()