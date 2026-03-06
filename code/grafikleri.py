#2023 yılı grafikleri
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Arc
import mplcursors
import os


# Excel dosyasının yolu
dosya_yolu = "D:/server/10.06.2025/10.06.2025/TUBITAK 2021.xlsx"



# Excel dosyasını oku ve hata kontrolü
try:
    df = pd.read_excel(dosya_yolu)
except Exception as e:
    print(f"Hata: {e}")
    exit()

# Verilerin tamamını yazdır
print("Verilerin tamamı:")
print(df)

# Verileri kontrol et
if df.empty:
    print("Uyarı: DataFrame boş!")
    exit()

# 'Kalite P' ve 'Hacim P' sütunlarını al ve sayısal verilere dönüştür
df['Kalite P'] = pd.to_numeric(df['Kalite P'], errors='coerce')
df['Hacim P'] = pd.to_numeric(df['Hacim P'], errors='coerce')

# Eksik değerleri kontrol et
if df[['Kalite P', 'Hacim P']].isnull().values.any():
    print("Uyarı: Eksik değerler var!")
    df = df.dropna(subset=['Kalite P', 'Hacim P'])  # Eksik değerleri düşür

# 'Kalite P' ve 'Hacim P' sütunlarını x ve y olarak tanımla
x = df['Kalite P']
y = df['Hacim P']

# Ortalama değerleri ve standart sapmaları hesapla
ortalama_kalite = x.mean()
ortalama_hacim = y.mean()

# Doğru standart sapma hesaplaması (var sayısı)
std_kalite = x.std(ddof=0)  # Standart sapma hesaplama (n yerine n-1 kullanıyoruz)
std_hacim = y.std(ddof=0)

# Medyan değerleri hesapla
medyan_kalite = x.median()
medyan_hacim = y.median()

# Grafik çiz
plt.figure(figsize=(12, 8))  # Daha makul boyut
plt.scatter(x, y, facecolor='none', edgecolor='k', s=(100/3))  # İçi boş siyah noktalar (1/3 oranında küçültüldü)

# Orijinden geçen köşegen çizgisi (0,0) ile (60,40) arasına uzanarak, sonsuza gidecek şekilde
plt.plot([0, 60], [0, 40], color='saddlebrown', linestyle='--', linewidth=0.5)

# Kırmızı dolu nokta ekle
red_point_x = 60 * 0.32
red_point_y = 40 * 0.32
plt.scatter(red_point_x, red_point_y, color='r', s=(150/3))  # Kırmızı dolu nokta (1/3 oranında küçültüldü)

# Ortalama noktasını ekle (Mavi nokta)
plt.scatter(ortalama_kalite, ortalama_hacim, color='b', s=(150/3))  # Mavi dolu nokta (1/3 oranında küçültüldü)

# Mavi dairenin tam ortasından geçen yay (ortalamanın merkezinden geçen çeyrek daire yayı)
radius_mavi = (ortalama_kalite**2 + ortalama_hacim**2)**0.5  # Mavi noktasının mesafesi
mavi_arc = Arc((0, 0), width=2*radius_mavi, height=2*radius_mavi, angle=0, theta1=0, theta2=90,
               color='saddlebrown', linestyle='--', linewidth=1)  # Mavi dairenin ortasından geçen yay
plt.gca().add_patch(mavi_arc)

# (47.5, 22.5) noktasından geçen %75 yayı ekle
radius_75 = (47.5**2 + 22.5**2)**0.5  # (47.5, 22.5) noktasına olan mesafe
arc_75 = Arc((0, 0), width=2*radius_75, height=2*radius_75, angle=0, theta1=0, theta2=90,
             color='saddlebrown', linestyle='--', linewidth=1)  # %75 yayı (90 derece)
plt.gca().add_patch(arc_75)

# (54.0, 36.0) noktasından geçen %90 yayı ekle
radius_90 = (54.0**2 + 36.0**2)**0.5  # (54.0, 36.0) noktasına olan mesafe
arc_90 = Arc((0, 0), width=2*radius_90, height=2*radius_90, angle=0, theta1=0, theta2=90,
             color='saddlebrown', linestyle='--', linewidth=1)  # %90 yayı (90 derece)
plt.gca().add_patch(arc_90)

# (30.0, 20.0) noktasından geçen %50 yayı ekle
radius_50 = (30.0**2 + 20.0**2)**0.5  # (30.0, 20.0) noktasına olan mesafe
arc_50 = Arc((0, 0), width=2*radius_50, height=2*radius_50, angle=0, theta1=0, theta2=90,
             color='saddlebrown', linestyle='--', linewidth=1)  # %50 yayı (90 derece)
plt.gca().add_patch(arc_50)

# Kırmızı noktadan geçen 360 derece yayı ekle
radius_red = (red_point_x**2 + red_point_y**2)**0.5  # Kırmızı noktasına olan mesafe
arc_red = Arc((0, 0), width=2*radius_red, height=2*radius_red, angle=0, theta1=0, theta2=90,
              color='saddlebrown', linestyle='--', linewidth=1)  # Kırmızı noktadan geçen yay (90 derece)
plt.gca().add_patch(arc_red)

# Orijinden geçen ve Hacim P'nin %90'ını kesecek doğru parçası
plt.plot([0, 54], [0, 40], color='yellow', linestyle='--', linewidth=0.5)  # Çizgiyi inceltmek için linewidth 0.5 yapıldı

# Orijinden geçen ve Kalite P'nin %90'ını kesecek doğru parçası
plt.plot([0, 60], [0, 36], color='yellow', linestyle='--', linewidth=0.5)  # Çizgiyi inceltmek için linewidth 0.5 yapıldı

# Kırmızı noktadan geçen ve Hacim P'nin %90'ını kesecek doğru parçası (kesikli ve ince)
plt.plot([red_point_x, 54], [red_point_y, 40], color='green', linestyle='--', linewidth=0.5)

# Kırmızı noktadan geçen ve Kalite P'nin %90'ını kesecek doğru parçası (kesikli ve ince)
plt.plot([red_point_x, 60], [red_point_y, 36], color='green', linestyle='--', linewidth=0.5)

# Yatay çizgi ekleyin (Mavi noktanın yatay çizgisi) - Sürekli ve siyah
plt.axhline(y=ortalama_hacim, color='k', linestyle='-', linewidth=0.5)

# Dikey çizgi ekleyin (Mavi noktanın dikey çizgisi) - Sürekli ve siyah
plt.axvline(x=ortalama_kalite, color='k', linestyle='-', linewidth=0.5)

# Kırmızı noktadan geçen yatay doğrular (kesikli ve kırmızı)
plt.axhline(y=red_point_y, color='red', linestyle='--', linewidth=0.5)

# Kırmızı noktadan geçen dikey doğrular (kesikli ve kırmızı)
plt.axvline(x=red_point_x, color='red', linestyle='--', linewidth=0.5)

plt.title('Kalite P vs Hacim P', fontsize=25)
plt.xlabel('Kalite P', fontsize=20)
plt.ylabel('Hacim P', fontsize=20)
plt.grid(True, linestyle='--', linewidth=0.5, color='gray')  # Gri eksen çizgilerini kesikli ve ince yapın

# Ortalamaları ve standart sapmaları tablo şeklinde göster
cell_text = [
    ['Ortalama', f'{ortalama_kalite:.2f}', f'{ortalama_hacim:.2f}', f'{(ortalama_kalite**2 + ortalama_hacim**2)**0.5:.2f}'],
    ['Standart Sapma', f'{std_kalite:.2f}', f'{std_hacim:.2f}', f'{(std_kalite**2 + std_hacim**2)**0.5:.2f}']
]

# Tablonun konumunu ve boyutunu ayarla
table = plt.table(cellText=cell_text,
                  colLabels=['', 'KP', 'HP', 'MP'],
                  cellLoc='center',
                  loc='right',
                  bbox=[1.02, 0.4, 0.3, 0.3])  # Tabloyu daha geniş yaptık

# Hücre boyutlarını ayarla
for key, cell in table.get_celld().items():
    cell.set_fontsize(30)  # Yazı boyutunu 30'a çıkardık
    cell.set_height(0.2)   # Yüksekliği daha da artırdık
    cell.set_width(0.2)    # Genişliği daha da artırdık
    if key[0] == 0:  # Başlık hücreleri
        cell.set_fontsize(30)  # Başlık yazı boyutunu da 30 yaptık

# Eksen sınırlarını ayarla
plt.xlim(0, 60)  # X ekseni 0-60 arasında
plt.ylim(0, 40)  # Y ekseni 0-40 arasında

# Eksenlerin boyut oranını ayarlama
plt.gca().set_aspect('equal', adjustable='box')  # Yatay ve dikey eksen eşit boyutta

# Eksen dilimlerini ayarla
plt.xticks(range(0, 61, 10))  # X ekseni için 10'ar birim
plt.yticks(range(0, 41, 10))  # Y ekseni için 10'ar birim

# Grafiği kaydet
plt.savefig('kalite_vs_hacim_ve_orijinden_gecen_kosegen_sonsuz.png', dpi=300)

# Grafik gösterimi için
plt.show()  # Bu komut grafiği gösterecek

# C sütunundaki farklı alt araştırma alanlarını say
alt_arastirma_alanlari = df.iloc[:, 2].dropna().unique()  # C sütunundaki benzersiz değerler
farkli_alt_alan_sayisi = len(alt_arastirma_alanlari)

# B sütunundaki farklı ana araştırma alanlarını say
ana_arastirma_alanlari = df.iloc[:, 1].dropna().unique()  # B sütunundaki benzersiz değerler
farkli_ana_alan_sayisi = len(ana_arastirma_alanlari)

# Sonucu yazdır
print(f"Farklı alt araştırma alanı sayısı: {farkli_alt_alan_sayisi}")
print(f"Farklı ana araştırma alanı sayısı : {farkli_ana_alan_sayisi}")



#2021 yılı grafikleri
# Excel dosyasının yolu
dosya_yolu = "D:/server/10.06.2025/10.06.2025/TUBITAK 2023.xlsx"



# Excel dosyasının bulunduğu klasörü al
save_folder = os.path.dirname(dosya_yolu)

# Excel dosyasını oku ve hata kontrolü
try:
    df = pd.read_excel(dosya_yolu)
except Exception as e:
    print(f"Hata: {e}")
    exit()

# Verileri kontrol et
if df.empty:
    print("Uyarı: DataFrame boş!")
    exit()

# Gerekli sütunları kontrol et
required_columns = ['Kalite P', 'Hacim P', 'Ana Araştırma Alanı', 'Alt Araştırma Alanı İsmi']
missing_columns = [col for col in required_columns if col not in df.columns]

if missing_columns:
    print(f"Hata: Eksik kolonlar: {', '.join(missing_columns)}")
    exit()

# 'Kalite P' ve 'Hacim P' sütunlarını al ve sayısal verilere dönüştür
df['Kalite P'] = pd.to_numeric(df['Kalite P'], errors='coerce')
df['Hacim P'] = pd.to_numeric(df['Hacim P'], errors='coerce')

# Eksik değerleri kontrol et ve sil
df = df.dropna(subset=['Kalite P', 'Hacim P'])

# Ana araştırma alanlarındaki benzersiz değerler
ana_arastirma_alanlari = df['Ana Araştırma Alanı'].dropna().unique()

# Grafiklerin oluşturulması
for ana_alan in ana_arastirma_alanlari:
    # Ana araştırma alanına göre veriyi filtrele
    df_ana_alan = df[df['Ana Araştırma Alanı'] == ana_alan]

    # 'Kalite P' ve 'Hacim P' sütunlarını al
    x = df_ana_alan['Kalite P']
    y = df_ana_alan['Hacim P']
    names = df_ana_alan['Alt Araştırma Alanı İsmi']

    # Ortalama değerleri hesapla
    ortalama_kalite = x.mean()
    ortalama_hacim = y.mean()

    # Standart sapmalar
    std_kalite = x.std(ddof=0)
    std_hacim = y.std(ddof=0)

    # Mesafe (KP, HP, MP için) hesapla
    mp = (ortalama_kalite**2 + ortalama_hacim**2)**0.5

    # Grafik çizimi için hazırlık
    fig, ax = plt.subplots(figsize=(12, 8))

    
    # Orijinden geçen köşegen çizgisi
    ax.plot([0, 60], [0, 40], color='saddlebrown', linestyle='--', linewidth=0.5)

    # Kırmızı nokta (örnek olarak 0.32 oranında yerleştirildi)
    red_point_x = 60 * 0.32
    red_point_y = 40 * 0.32
    ax.scatter(red_point_x, red_point_y, color='r', s=(150/3))

    # Ortalama noktasını (mavi nokta) ekle
    ax.scatter(ortalama_kalite, ortalama_hacim, color='b', s=(150/3))

    # Mavi dairenin ortasından geçen yay (kahverengi, kesikli çizgi)
    radius_mavi = (ortalama_kalite**2 + ortalama_hacim**2)**0.5
    mavi_arc = Arc((0, 0), width=2*radius_mavi, height=2*radius_mavi, angle=0, theta1=0, theta2=90,
                   color='saddlebrown', linestyle='--', linewidth=1)
    ax.add_patch(mavi_arc)

    # %75 yayının çizilmesi
    radius_75 = (47.5**2 + 22.5**2)**0.5
    arc_75 = Arc((0, 0), width=2*radius_75, height=2*radius_75, angle=0, theta1=0, theta2=90,
                 color='saddlebrown', linestyle='--', linewidth=1)
    ax.add_patch(arc_75)

    # %90 yayının çizilmesi
    radius_90 = (54.0**2 + 36.0**2)**0.5
    arc_90 = Arc((0, 0), width=2*radius_90, height=2*radius_90, angle=0, theta1=0, theta2=90,
                 color='saddlebrown', linestyle='--', linewidth=1)
    ax.add_patch(arc_90)

    # %50 yayının çizilmesi
    radius_50 = (30.0**2 + 20.0)**0.5
    arc_50 = Arc((0, 0), width=2*radius_50, height=2*radius_50, angle=0, theta1=0, theta2=90,
                 color='saddlebrown', linestyle='--', linewidth=1)
    ax.add_patch(arc_50)

    # Kırmızı noktadan geçen yay
    radius_red = (red_point_x**2 + red_point_y**2)**0.5
    arc_red = Arc((0, 0), width=2*radius_red, height=2*radius_red, angle=0, theta1=0, theta2=90,
                  color='saddlebrown', linestyle='--', linewidth=1)
    ax.add_patch(arc_red)

    # Orijinden geçen ve Hacim P'nin %90'ını kesecek doğru parçası
    ax.plot([0, 54], [0, 40], color='yellow', linestyle='--', linewidth=0.5)

    # Orijinden geçen ve Kalite P'nin %90'ını kesecek doğru parçası
    ax.plot([0, 60], [0, 36], color='yellow', linestyle='--', linewidth=0.5)

    # Kırmızı noktadan geçen ve Hacim P'nin %90'ını kesecek doğru parçası (kesikli ve ince)
    ax.plot([red_point_x, 54], [red_point_y, 40], color='green', linestyle='--', linewidth=0.5)

    # Kırmızı noktadan geçen ve Kalite P'nin %90'ını kesecek doğru parçası (kesikli ve ince)
    ax.plot([red_point_x, 60], [red_point_y, 36], color='green', linestyle='--', linewidth=0.5)

    # Kırmızı noktadan geçen yatay ve dikey çizgiler (kesikli kırmızı)
    ax.axhline(y=red_point_y, color='red', linestyle='--', linewidth=0.5)
    ax.axvline(x=red_point_x, color='red', linestyle='--', linewidth=0.5)

    # Ortalama noktalarının yatay ve dikey çizgileri (sürekli siyah)
    ax.axhline(y=ortalama_hacim, color='k', linestyle='-', linewidth=0.5)
    ax.axvline(x=ortalama_kalite, color='k', linestyle='-', linewidth=0.5)

    # Grafik sınırlarını ayarla
    ax.set_xlim(0, 60)
    ax.set_ylim(0, 40)
    ax.set_aspect('equal', adjustable='box')

    # Y eksenini 10'un katları olarak ayarlamak için
    ax.set_yticks(range(0, 41, 10))  # Y ekseninin 10, 20, 30, 40 şeklinde olmasını sağla

    # Eksen etiketlerini ayarla
    ax.set_xlabel('Kalite P', fontsize=16)
    ax.set_ylabel('Hacim P', fontsize=16)
    
    # Grafik başlığı
    ax.set_title(f"Ana Araştırma Alanı: {ana_alan}", fontsize=18)

    # Üst tabloyu oluştur ve sayıları iki ondalık basamağa yuvarla
    table_data1 = {
        'Özellik': ['Ortalama', 'Standart Sapma'],
        'KP': [round(ortalama_kalite, 2), round(std_kalite, 2)],
        'HP': [round(ortalama_hacim, 2), round(std_hacim, 2)],
        'MP': [round(mp, 2), None]
    }
    table_data1 = pd.DataFrame(table_data1)

    # Alt tablo: Noktaların isimleri
    table_data2 = pd.DataFrame({
        'Sıra': range(1, len(names) + 1),
        'İsim': names
    })

    # Üst tabloyu ekle
    ax.table(cellText=table_data1.values, colLabels=table_data1.columns, loc='upper left', cellLoc='center', 
             bbox=[-0.5, 0.75, 0.4, 0.2], fontsize=14)

    # Alt tabloyu ekle
    ax.table(cellText=table_data2.values, colLabels=table_data2.columns, loc='upper left', cellLoc='center', 
             bbox=[-0.5, 0.5, 0.4, 0.2], fontsize=12)

    # Gri kesikli çizgiler ekle
    ax.grid(True, which='both', axis='both', linestyle='--', color='gray', linewidth=0.5)

    # Grafik dosyasını başlık ismine göre kaydet
    grafik_dosyasi = os.path.join(save_folder, f"{ana_alan}.png")
    plt.savefig(grafik_dosyasi, dpi=300, bbox_inches='tight')


# Grafik dosyasını başlık ismine göre kaydet
    grafik_dosyasi = os.path.join(save_folder, f"{ana_alan}.png")
    plt.savefig(grafik_dosyasi, dpi=300)  # Grafik dosyasını yüksek çözünürlükle kaydet

    # Grafik gösterimi için
    plt.show()  # Grafiği ekranda göster

