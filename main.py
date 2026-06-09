import os
import sqlite3
import sys
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk

# --- 1. DİNAMİK VERİ TABANI AYARLARI (.EXE UYUMLU) ---
# Uygulamanın çalıştığı klasörün yolunu bulur (.exe olsa bile yanını hedefler)
if getattr(sys, 'frozen', False):
    uygulama_yolu = os.path.dirname(sys.executable)
else:
    uygulama_yolu = os.path.dirname(os.path.abspath(__file__))

# Veritabanını her zaman uygulamanın tam yanındaki klasörde oluşturur
db_yolu = os.path.join(uygulama_yolu, "subsplit.db")
baglanti = sqlite3.connect(db_yolu)
uygulama_verisi = baglanti.cursor()

uygulama_verisi.execute("""
                        CREATE TABLE IF NOT EXISTS abonelikler
                        (
                            id
                            INTEGER
                            PRIMARY
                            KEY
                            AUTOINCREMENT,
                            isim
                            TEXT
                            NOT
                            NULL,
                            fiyat
                            REAL
                            NOT
                            NULL,
                            kisi_sayisi
                            INTEGER
                            NOT
                            NULL,
                            fatura_gunu
                            INTEGER
                            NOT
                            NULL,
                            para_birimi
                            TEXT
                            DEFAULT
                            'TL'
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
        "panel_baslik": "Abonelik Yönetim Paneli",
        "lbl_isim": "Abonelik Adı",
        "lbl_fiyat": "Aylık Toplam Fiyat",
        "lbl_kisi": "Ortak Kişi Sayısı",
        "lbl_gun": "Fatura Günü (1-31)",
        "lbl_doviz": "Para Birimi",
        "btn_kaydet": "Yeni Kayıt Ekle",
        "btn_guncelle": "Değişiklikleri Güncelle",
        "btn_sil": "Seçili Aboneliği Sil",
        "lbl_liste": "Kayıtlı Abonelikleriniz",
        "tablo_isim": "Abonelik Adı",
        "tablo_fiyat": "Toplam Fiyat",
        "tablo_kisi": "Kişi Sayısı",
        "tablo_kisi_basi": "Kişi Başı",
        "tablo_gun": "Fatura Günü",
        "msg_eksik_baslik": "Eksik Bilgi",
        "msg_eksik_detay": "Lütfen tüm alanları doldurun!",
        "msg_harf_baslik": "Hatalı Giriş",
        "msg_harf_detay": "Abonelik adı sadece harflerden oluşmalıdır!",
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
        "msg_format_detay": "Fiyat, Kişi Sayısı ve Fatura Günü alanlarına sadece sayı yazmalısınız!"
    },
    "EN": {
        "pencere_baslik": "SubSplit - Subscription Tracking Automation",
        "panel_baslik": "Subscription Management Panel",
        "lbl_isim": "Subscription Name",
        "lbl_fiyat": "Monthly Total Price",
        "lbl_kisi": "Number of Shared People",
        "lbl_gun": "Billing Day (1-31)",
        "lbl_doviz": "Currency",
        "btn_kaydet": "Add New Record",
        "btn_guncelle": "Update Changes",
        "btn_sil": "Delete Selected Subscription",
        "lbl_liste": "Your Registered Subscriptions",
        "tablo_isim": "Subscription Name",
        "tablo_fiyat": "Total Price",
        "tablo_kisi": "People Count",
        "tablo_kisi_basi": "Per Person",
        "tablo_gun": "Billing Day",
        "msg_eksik_baslik": "Missing Info",
        "msg_eksik_detay": "Please fill in all fields!",
        "msg_harf_baslik": "Invalid Input",
        "msg_harf_detay": "Subscription name must consist of letters only!",
        "msg_kayit_baslik": "Success",
        "msg_kayit_detay": " successfully saved!",
        "msg_guncelle_detay": "Subscription successfully updated!",
        "msg_secim_baslik": "No Selection",
        "msg_secim_detay_g": "Please click on the subscription to be updated from the table below first!",
        "msg_secim_detay_s": "Please click on the subscription you want to delete from the table!",
        "msg_sil_onay_baslik": "Delete Confirmation",
        "msg_sil_onay_detay": " Are you sure you want to delete the subscription?",
        "msg_sil_basarili": " successfully deleted.",
        "msg_format_baslik": "Invalid Format",
        "msg_format_detay": "You must write only numbers in Price, Shared People, and Billing Day fields!"
    }
}


# --- 3. FONKSİYONLAR ---
def para_sembolu_getir(birim):
    if birim == "USD": return "$"
    if birim == "EUR": return "€"
    return " TL"


def dil_degistir(secilen_dil):
    global aktif_dil
    aktif_dil = secilen_dil

    pencere.title(DIL_PAKETI[aktif_dil]["pencere_baslik"])
    panel_baslik_etiketi.config(text=DIL_PAKETI[aktif_dil]["panel_baslik"])
    lbl_isim.config(text=DIL_PAKETI[aktif_dil]["lbl_isim"])
    lbl_fiyat.config(text=DIL_PAKETI[aktif_dil]["lbl_fiyat"])
    lbl_kisi.config(text=DIL_PAKETI[aktif_dil]["lbl_kisi"])
    lbl_gun.config(text=DIL_PAKETI[aktif_dil]["lbl_gun"])
    lbl_doviz.config(text=DIL_PAKETI[aktif_dil]["lbl_doviz"])
    kaydet_butonu.config(text=DIL_PAKETI[aktif_dil]["btn_kaydet"])
    guncelle_butonu.config(text=DIL_PAKETI[aktif_dil]["btn_guncelle"])
    lbl_liste.config(text=DIL_PAKETI[aktif_dil]["lbl_liste"])
    sil_butonu.config(text=DIL_PAKETI[aktif_dil]["btn_sil"])

    tablo.heading("isim", text=DIL_PAKETI[aktif_dil]["tablo_isim"])
    tablo.heading("toplam_fiyat", text=DIL_PAKETI[aktif_dil]["tablo_fiyat"])
    tablo.heading("kisi", text=DIL_PAKETI[aktif_dil]["tablo_kisi"])
    tablo.heading("kisi_basi", text=DIL_PAKETI[aktif_dil]["tablo_kisi_basi"])
    tablo.heading("gun", text=DIL_PAKETI[aktif_dil]["tablo_gun"])

    if aktif_dil == "TR":
        btn_tr.config(bg="#1db954", fg="white")
        btn_en.config(bg="#2d2f34", fg="#aaaaaa")
    else:
        btn_tr.config(bg="#2d2f34", fg="#aaaaaa")
        btn_en.config(bg="#1db954", fg="white")


def abonelikleri_listele():
    for sira in tablo.get_children():
        tablo.delete(sira)

    uygulama_verisi.execute("SELECT id, isim, fiyat, kisi_sayisi, fatura_gunu, para_birimi FROM abonelikler")
    veriler = 应用数据 = uygulama_verisi.fetchall()

    for count, veri in enumerate(veriler):
        id_no, isim, fiyat, kisi_sayisi, fatura_gunu, para_birimi = veri
        kisi_basi = fiyat / kisi_sayisi

        sembol = para_sembolu_getir(para_birimi)
        if para_birimi == "TL":
            fiyat_gosterim = f"{fiyat:.2f}{sembol}"
            kisi_basi_gosterim = f"{kisi_basi:.2f}{sembol}"
        else:
            fiyat_gosterim = f"{sembol}{fiyat:.2f}"
            kisi_basi_gosterim = f"{sembol}{kisi_basi:.2f}"

        etiket = "cift" if count % 2 == 0 else "tek"
        tablo.insert("", tk.END, iid=id_no, values=(isim, fiyat_gosterim, kisi_sayisi, kisi_basi_gosterim, fatura_gunu),
                     tags=(etiket,))


def abonelik_kaydet():
    isim = isim_giris.get().strip()
    fiyat_metin = fiyat_giris.get().strip()
    kisi_metin = kisi_giris.get().strip()
    gun_metin = gun_giris.get().strip()
    para_birimi = doviz_secim.get()

    if not lazy_control(isim, fiyat_metin, kisi_metin, gun_metin):
        return

    try:
        fiyat = float(fiyat_metin)
        kisi_sayisi = int(kisi_metin)
        fatura_gunu = int(gun_metin)

        uygulama_verisi.execute("""
                                INSERT INTO abonelikler (isim, fiyat, kisi_sayisi, fatura_gunu, para_birimi)
                                VALUES (?, ?, ?, ?, ?)
                                """, (isim, fiyat, kisi_sayisi, fatura_gunu, para_birimi))
        baglanti.commit()

        messagebox.showinfo(DIL_PAKETI[aktif_dil]["msg_kayit_baslik"],
                            f"{isim}{DIL_PAKETI[aktif_dil]['msg_kayit_detay']}")
        kutulari_temizle()
        abonelikleri_listele()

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

    kutulari_temizle()
    isim_giris.insert(0, veriler[0])

    ham_fiyat = str(veriler[1]).replace(" TL", "").replace("$", "").replace("€", "")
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
        fiyat = float(fiyat_metin)
        kisi_sayisi = int(kisi_metin)
        fatura_gunu = int(gun_metin)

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
        secili_id = None
        abonelikleri_listele()

    except ValueError:
        messagebox.showerror(DIL_PAKETI[aktif_dil]["msg_format_baslik"], DIL_PAKETI[aktif_dil]["msg_format_detay"])


def abonelik_sil():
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
            abonelikleri_listele()

    except Exception as hata:
        messagebox.showerror("Hata / Error", f"{hata}")


def lazy_control(isim, f, k, g):
    if not (isim and f and k and g):
        messagebox.showwarning(DIL_PAKETI[aktif_dil]["msg_eksik_baslik"], DIL_PAKETI[aktif_dil]["msg_eksik_detay"])
        return False
    if not isim.replace(" ", "").isalpha():
        messagebox.showerror(DIL_PAKETI[aktif_dil]["msg_harf_baslik"], DIL_PAKETI[aktif_dil]["msg_harf_detay"])
        return False
    return True


def kutulari_temizle():
    isim_giris.delete(0, tk.END)
    fiyat_giris.delete(0, tk.END)
    kisi_giris.delete(0, tk.END)
    gun_giris.delete(0, tk.END)
    doviz_secim.set("TL")


# --- 4. GÖRSEL ARAYÜZ (TAMAMEN KARANLIK MOD & CLAM MOTORU) ---
pencere = tk.Tk()
pencere.title(DIL_PAKETI[aktif_dil]["pencere_baslik"])

# Uygulamayı varsayılan olarak tam ekran başlatır
pencere.state('zoomed')

pencere.configure(bg="#1e1e24")

stil = ttk.Style()
stil.theme_use("clam")

# Clam motoruna göre renk şeması kalibrasyonu
stil.configure("Treeview",
               background="#2d2f34",
               foreground="white",
               fieldbackground="#2d2f34",
               rowheight=35,
               borderwidth=0,
               font=("Helvetica", 10))

stil.configure("Treeview.Heading",
               background="#1a73e8",
               foreground="white",
               font=("Helvetica", 11, "bold"),
               borderwidth=0,
               relief="flat")

# Başlıklara tıklayınca ya da üzerine gelince Windows rengine dönmesini engelliyoruz
stil.map("Treeview.Heading",
         background=[('active', '#155cb4'), ('pressed', '#10468c')])

# Seçilen satır rengi
stil.map("Treeview",
         background=[("selected", "#1a73e8")],
         foreground=[("selected", "white")])

# Dil Seçimi
dil_cercevesi = tk.Frame(pencere, bg="#1e1e24")
dil_cercevesi.pack(anchor="ne", padx=25, pady=10)

btn_tr = tk.Button(dil_cercevesi, text="TR", command=lambda: dil_degistir("TR"), font=("Helvetica", 9, "bold"),
                   relief="flat", bd=0, width=6, height=1)
btn_tr.pack(side="left", padx=3)

btn_en = tk.Button(dil_cercevesi, text="EN", command=lambda: dil_degistir("EN"), font=("Helvetica", 9, "bold"),
                   relief="flat", bd=0, width=6, height=1)
btn_en.pack(side="left", padx=3)

panel_baslik_etiketi = tk.Label(pencere, text=DIL_PAKETI[aktif_dil]["panel_baslik"], font=("Helvetica", 16, "bold"),
                                bg="#1e1e24", fg="#1a73e8")
panel_baslik_etiketi.pack(pady=10)

form_cerceve = tk.Frame(pencere, bg="#1e1e24")
form_cerceve.pack(pady=5)


def modern_input_olustur(metin_anahtari):
    lbl = tk.Label(form_cerceve, text=DIL_PAKETI[aktif_dil][metin_anahtari], font=("Helvetica", 11, "bold"),
                   bg="#1e1e24", fg="#e8eaed")
    lbl.pack(anchor="w", padx=10, pady=2)

    kutu_cerceve = tk.Frame(form_cerceve, bg="#2d2f34", bd=0, highlightbackground="#3c4043", highlightthickness=1)
    kutu_cerceve.pack(fill="x", padx=10, pady=4)

    entry = tk.Entry(kutu_cerceve, font=("Helvetica", 12), width=42, bg="#2d2f34", fg="white", insertbackground="white",
                     relief="flat", bd=8)
    entry.pack()
    return lbl, entry


lbl_isim, isim_giris = modern_input_olustur("lbl_isim")
lbl_fiyat, fiyat_giris = modern_input_olustur("lbl_fiyat")

# Para Birimi Seçimi
lbl_doviz = tk.Label(form_cerceve, text=DIL_PAKETI[aktif_dil]["lbl_doviz"], font=("Helvetica", 11, "bold"),
                     bg="#1e1e24", fg="#e8eaed")
lbl_doviz.pack(anchor="w", padx=10, pady=2)

doviz_secim = tk.StringVar(value="TL")
doviz_cerceve = tk.Frame(form_cerceve, bg="#1e1e24")
doviz_cerceve.pack(anchor="w", padx=10, pady=4)

for birim in ["TL", "USD", "EUR"]:
    rb = tk.Radiobutton(doviz_cerceve, text=birim, variable=doviz_secim, value=birim,
                        bg="#1e1e24", fg="white", selectcolor="#2d2f34",
                        activebackground="#1e1e24", activeforeground="white",
                        font=("Helvetica", 10, "bold"), padx=10)
    rb.pack(side="left")

lbl_kisi, kisi_giris = modern_input_olustur("lbl_kisi")
lbl_gun, gun_giris = modern_input_olustur("lbl_gun")

# Butonlar
buton_cercevesi = tk.Frame(pencere, bg="#1e1e24")
buton_cercevesi.pack(pady=15)

kaydet_butonu = tk.Button(buton_cercevesi, text=DIL_PAKETI[aktif_dil]["btn_kaydet"], command=abonelik_kaydet,
                          bg="#1a73e8", fg="white", font=("Helvetica", 11, "bold"), width=20, height=1, relief="flat",
                          bd=0)
kaydet_butonu.pack(side="left", padx=12)

guncelle_butonu = tk.Button(buton_cercevesi, text=DIL_PAKETI[aktif_dil]["btn_guncelle"], command=abonelik_guncelle,
                            bg="#f9ab00", fg="black", font=("Helvetica", 11, "bold"), width=20, height=1, relief="flat",
                            bd=0)
guncelle_butonu.pack(side="left", padx=12)

# Çizgisel Ayrım
ayirici = tk.Frame(pencere, bg="#3c4043", height=1)
ayirici.pack(fill="x", padx=30, pady=5)

lbl_liste = tk.Label(pencere, text=DIL_PAKETI[aktif_dil]["lbl_liste"], font=("Helvetica", 14, "bold"), bg="#1e1e24",
                     fg="#1a73e8")
lbl_liste.pack(pady=10)

# Tablo Alanı
tablo_cercevesi = tk.Frame(pencere, bg="#2d2f34", bd=0, highlightbackground="#3c4043", highlightthickness=1)
tablo_cercevesi.pack(pady=5, padx=30, fill="x")

tablo = ttk.Treeview(tablo_cercevesi, columns=sutunlar, show="headings", height=8, style="Treeview")

tablo.heading("isim", text=DIL_PAKETI[aktif_dil]["tablo_isim"])
tablo.heading("toplam_fiyat", text=DIL_PAKETI[aktif_dil]["tablo_fiyat"])
tablo.heading("kisi", text=DIL_PAKETI[aktif_dil]["tablo_kisi"])
tablo.heading("kisi_basi", text=DIL_PAKETI[aktif_dil]["tablo_kisi_basi"])
tablo.heading("gun", text=DIL_PAKETI[aktif_dil]["tablo_gun"])

tablo.column("isim", width=150, anchor="center")
tablo.column("toplam_fiyat", width=110, anchor="center")
tablo.column("kisi", width=100, anchor="center")
tablo.column("kisi_basi", width=110, anchor="center")
tablo.column("gun", width=100, anchor="center")

tablo.tag_configure("cift", background="#2d2f34", foreground="white")
tablo.tag_configure("tek", background="#232529", foreground="white")

tablo.pack(fill="x")
tablo.bind("<<TreeviewSelect>>", abonelik_sec)

sil_butonu = tk.Button(pencere, text=DIL_PAKETI[aktif_dil]["btn_sil"], command=abonelik_sil, bg="#d93025", fg="white",
                       font=("Helvetica", 11, "bold"), width=28, height=1, relief="flat", bd=0)
sil_butonu.pack(pady=15)

# Pencerenin üst sol simgesi (İkon)
try:
    pencere.iconbitmap("logo.ico")
except:
    pass

dil_degistir("TR")
abonelikleri_listele()

pencere.mainloop()
baglanti.close()