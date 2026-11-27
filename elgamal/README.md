# Simulasi Lelang Buta (Blind Auction) — Diffie-Hellman & ElGamal

Program konsol Python yang mensimulasikan **lelang buta**: setiap peserta mengirim harga penawaran dalam bentuk **terenkripsi**, sehingga tidak ada yang bisa melihat penawaran orang lain. Hanya panitia, pemegang kunci privat, yang bisa membuka semua penawaran setelah lelang ditutup, lalu menentukan pemenangnya.

| Algoritma | Peran dalam program |
|---|---|
| **Diffie-Hellman** | Panitia dan peserta menyepakati **kunci sesi** bersama tanpa pernah mengirim kunci itu lewat jalur publik. |
| **ElGamal** | Peserta **mengenkripsi** harga penawaran dengan kunci publik panitia, lalu panitia **mendekripsinya** dengan kunci privat. |

Semua perhitungan **ditulis manual tanpa library**, dan setiap langkah dicetak lengkap dengan angkanya.

---

## Daftar Isi

1. [Kebutuhan & Cara Menjalankan](#kebutuhan--cara-menjalankan)
2. [Gambaran Alur](#gambaran-alur)
3. [Bagian 1 — Fungsi Matematika Dasar](#bagian-1--fungsi-matematika-dasar)
4. [Bagian 2 — Tahap 1: Diffie-Hellman](#bagian-2--tahap-1-diffie-hellman)
5. [Bagian 3 — Tahap 2: Pembangkitan Kunci ElGamal](#bagian-3--tahap-2-pembangkitan-kunci-elgamal)
6. [Bagian 4 — Tahap 3: Enkripsi Penawaran](#bagian-4--tahap-3-enkripsi-penawaran)
7. [Bagian 5 — Tahap 4: Dekripsi & Penentuan Pemenang](#bagian-5--tahap-4-dekripsi--penentuan-pemenang)
8. [Bagian 6 — Tahap 5: Hasil Akhir](#bagian-6--tahap-5-hasil-akhir)
9. [Contoh Menjalankan](#contoh-menjalankan)
10. [Konsep Penting & Batasan](#konsep-penting--batasan)

---

## Kebutuhan & Cara Menjalankan

- Python 3.x
- Tidak perlu install library apa pun

**Lewat terminal:**

```bash
python blind_auction_rumit.py
```

**Lewat Jupyter Notebook / Google Colab:** tempel seluruh kode ke satu sel, lalu jalankan.

Program bersifat interaktif: semua nilai (bilangan prima, akar primitif, kunci privat, harga penawaran, dan nilai `k`) **diketik sendiri** oleh pengguna.

---

## Gambaran Alur

```
TAHAP 1  Diffie-Hellman     → input p, g, x_A, x_B → hitung X_A, X_B → kunci sesi K
TAHAP 2  Kunci ElGamal      → input p, g, x        → hitung kunci publik y
TAHAP 3  Enkripsi (×3)      → input nama, m, k     → cipherteks (a, b)
TAHAP 4  Dekripsi (×3)      → (a, b) + x           → penawaran asli m
TAHAP 5  Hasil              → penawaran terbesar = pemenang
```

---

## Bagian 1 — Fungsi Matematika Dasar

Tiga fungsi pembantu ini dipakai berulang kali oleh Diffie-Hellman dan ElGamal.

### 1.1 `hitung_mod_exp()` — Eksponensial Modular

```python
def hitung_mod_exp(base, exp, mod):
    hasil = 1
    base = base % mod

    # Selama eksponen masih lebih dari 0
    while exp > 0:
        # Jika bit terakhir dari eksponen adalah 1 (ganjil)
        if (exp & 1) == 1:
            hasil = (hasil * base) % mod

        # Geser bit eksponen ke kanan (bagi 2)
        exp = exp >> 1

        # Kuadratkan base
        base = (base * base) % mod

    return hasil
```

**Penjelasan:**

Fungsi ini menghitung `base^exp mod mod` dengan metode **Square-and-Multiply**. Pangkat tidak dihitung langsung, karena `2^213` saja sudah sangat besar. Eksponen dibaca **bit per bit** dari kanan:

- `exp & 1` mengecek bit paling kanan. Jika bernilai 1, `hasil` dikalikan `base`.
- `exp >> 1` menggeser bit ke kanan, sama dengan membagi 2.
- `base * base` mengkuadratkan base untuk bit berikutnya.
- Setiap perkalian langsung di-`% mod`, sehingga angka tidak pernah membengkak.

**Contoh:** `5^6 mod 23`. Angka 6 dalam biner adalah `110`.

| Putaran | Bit | `hasil` | `base` berikutnya |
|---|---|---|---|
| 1 | 0 | 1 | 5² mod 23 = 2 |
| 2 | 1 | 1 × 2 = 2 | 2² mod 23 = 4 |
| 3 | 1 | 2 × 4 = **8** | – |

Jadi `5^6 mod 23 = 8`.

### 1.2 `cari_invers_modulo()` — Invers Modulo

```python
def cari_invers_modulo(a, m):
    t = 0
    new_t = 1
    r = m
    new_r = a % m

    while new_r != 0:
        q = r // new_r

        # Update t (koefisien Bezout)
        temp_t = t - (q * new_t)
        t = new_t
        new_t = temp_t

        # Update r (sisa pembagian)
        temp_r = r - (q * new_r)
        r = new_r
        new_r = temp_r

    # Jika r != 1, berarti tidak ada invers (a dan m tidak relatif prima)
    if r != 1:
        return None

    # Pastikan t positif
    if t < 0:
        t = t + m

    return t
```

**Penjelasan:**

Fungsi ini mencari `x` sehingga `(a · x) mod m = 1`, memakai **Extended Euclidean Algorithm**. Invers ini dibutuhkan saat dekripsi ElGamal, karena dalam aritmetika modulo "pembagian" dilakukan dengan mengalikan invers.

- `r` dan `new_r` menjalankan algoritma Euclid biasa (pembagian bersisa berulang) sampai sisanya 0.
- `t` dan `new_t` ikut diperbarui dengan hasil bagi `q` yang sama. Di akhir, `t` adalah koefisien yang memenuhi `a · t ≡ 1 (mod m)`.
- Jika FPB akhir (`r`) bukan 1, `a` dan `m` tidak relatif prima sehingga invers tidak ada, dan fungsi mengembalikan `None`.
- Jika `t` negatif, ditambah `m` agar berada di rentang 0 sampai m−1.

**Contoh:** invers 354 mod 467 adalah **405**, karena `354 × 405 mod 467 = 1`.

### 1.3 `cek_akar_primitif()` — Validasi Akar Primitif

```python
def cek_akar_primitif(g, p):
    daftar_hasil = []
    nilai_sekarang = 1

    # Looping sebanyak p-1 kali
    for i in range(1, p):
        nilai_sekarang = (nilai_sekarang * g) % p

        # Cek apakah nilai sudah pernah muncul (pakai looping manual)
        sudah_ada = False
        for val in daftar_hasil:
            if val == nilai_sekarang:
                sudah_ada = True
                break

        if sudah_ada:
            return False # Ada nilai yang berulang, bukan akar primitif

        daftar_hasil.append(nilai_sekarang)

    # Jika panjang daftar pas p-1 dan tidak ada yang berulang
    if len(daftar_hasil) == p - 1:
        return True
    return False
```

**Penjelasan:**

`g` disebut **akar primitif** dari `p` jika pangkat-pangkatnya `g¹, g², …, g^(p−1) mod p` menghasilkan **semua** angka 1 sampai p−1 tanpa ada yang berulang. Syarat ini penting agar kunci publik `g^x` bisa bernilai apa saja dan sulit ditebak.

- `nilai_sekarang` dikalikan `g` setiap putaran, sehingga berturut-turut menjadi `g¹, g², g³, …`.
- Loop dalam (`for val in daftar_hasil`) mengecek apakah nilai itu sudah pernah muncul.
- Jika ada yang berulang, fungsi langsung `return False`.
- Jika semua `p−1` nilai unik, fungsi mengembalikan `True`.

**Contoh:**

| p | g | Hasil |
|---|---|---|
| 23 | 5 | Valid |
| 23 | 2 | Tidak valid, karena `2^11 mod 23 = 1` sehingga nilainya berulang sebelum mencapai 22 |

**Daftar akar primitif yang bisa dipakai:**

| p | Akar primitif `g` |
|---|---|
| 23 | 5, 7, 10, 11, 14, 15, 17, 19, 20, 21 |
| 467 | 2, 5, 6, 8, 11, 14, 15, 18, 19, 20, … |

---

## Bagian 2 — Tahap 1: Diffie-Hellman

### 2.1 Input parameter publik

```python
while True:
    try:
        p_dh = int(input("Masukkan bilangan prima (p) [disarankan 23/467]: "))
        g_dh = int(input(f"Masukkan akar primitif dari {p_dh} (g): "))

        # Logika validasi akar primitif
        if cek_akar_primitif(g_dh, p_dh):
            print(f"-> [VALID] {g_dh} adalah akar primitif dari {p_dh}.")
            break
        else:
            print(f"-> [INVALID] {g_dh} BUKAN akar primitif dari {p_dh}. Coba lagi.\n")
    except ValueError:
        print("-> Input harus berupa angka!\n")
```

**Penjelasan:**

- Panitia dan peserta menyepakati `p` (bilangan prima) dan `g` (akar primitif). Kedua nilai ini **publik**, jadi boleh diketahui siapa saja.
- `while True` membuat program terus meminta input sampai `g` valid. Loop baru berhenti di `break`.
- `try ... except ValueError` menangkap input yang bukan angka, sehingga program tidak berhenti dengan error.

### 2.2 Pertukaran kunci dan kunci sesi

```python
x_a = int(input("Masukkan kunci privat Panitia (x_A): "))
x_b = int(input("Masukkan kunci privat Peserta (x_B): "))

# Hitung nilai publik
X_a = hitung_mod_exp(g_dh, x_a, p_dh)
X_b = hitung_mod_exp(g_dh, x_b, p_dh)

# Hitung kunci sesi
K_panitia = hitung_mod_exp(X_b, x_a, p_dh)
K_peserta = hitung_mod_exp(X_a, x_b, p_dh)

if K_panitia == K_peserta:
    print(f"-> [SUKSES] Kunci Sesi disepakati: {K_panitia}")
else:
    print("-> [GAGAL] Kunci Sesi tidak cocok!")
```

**Penjelasan:**

| Langkah | Panitia | Peserta |
|---|---|---|
| Kunci privat (rahasia) | `x_A` | `x_B` |
| Nilai publik (dikirim) | `X_A = g^x_A mod p` | `X_B = g^x_B mod p` |
| Kunci sesi | `K = X_B^x_A mod p` | `K = X_A^x_B mod p` |

- Yang dikirim lewat jalur publik hanya `X_A` dan `X_B`. Kunci privat `x_A` dan `x_B` tidak pernah dikirim.
- Kedua pihak pasti mendapat `K` yang sama, karena:
  `X_B^x_A = (g^x_B)^x_A = g^(x_A·x_B) = (g^x_A)^x_B = X_A^x_B`
- Penyadap yang hanya tahu `p`, `g`, `X_A`, dan `X_B` sulit menghitung `K`, karena ia harus mencari `x_A` dari `X_A`. Ini disebut *Discrete Logarithm Problem*.

**Contoh:** p = 23, g = 5, x_A = 6, x_B = 15

- `X_A = 5^6 mod 23 = 8`
- `X_B = 5^15 mod 23 = 19`
- Panitia: `K = 19^6 mod 23 = 2`
- Peserta: `K = 8^15 mod 23 = 2`

---

## Bagian 3 — Tahap 2: Pembangkitan Kunci ElGamal

```python
while True:
    try:
        p_el = int(input("Masukkan bilangan prima untuk ElGamal (p): "))
        g_el = int(input(f"Masukkan akar primitif dari {p_el} (g): "))
        if cek_akar_primitif(g_el, p_el):
            break
        else:
            print("-> Bukan akar primitif, coba lagi.\n")
    except ValueError:
        print("-> Input harus angka!\n")

x_el = int(input(f"Masukkan Kunci Privat Panitia (x) [1 < x < {p_el-1}]: "))

# Hitung Kunci Publik Panitia: y = g^x mod p
y_el = hitung_mod_exp(g_el, x_el, p_el)
```

**Penjelasan:**

- Panitia membuat pasangan kunci ElGamal sendiri. Nilai `p` dan `g` boleh berbeda dari tahap Diffie-Hellman, dan divalidasi dengan cara yang sama.
- **Kunci privat** `x` dipegang panitia dan **dirahasiakan**.
- **Kunci publik** `(p, g, y)` dengan `y = g^x mod p` **diumumkan** ke semua peserta untuk mengenkripsi penawaran.

**Contoh:** p = 467, g = 2, x = 127, sehingga `y = 2^127 mod 467 = 132`.

---

## Bagian 4 — Tahap 3: Enkripsi Penawaran

### 4.1 Input data peserta

```python
daftar_peserta = []

# Minta input untuk 3 peserta
for i in range(1, 4):
    nama = input(f"Masukkan nama peserta {i}: ")

    while True:
        try:
            penawaran = int(input(f"Masukkan harga penawaran {nama} [1 sampai {p_el-1}]: "))
            if 1 <= penawaran <= p_el - 1:
                break
            else:
                print("-> Harga tidak valid (harus di rentang 1 s/d p-1).")
        except ValueError:
            print("-> Harus berupa angka!")

    # Peserta memilih k acak (Input Manual)
    k = int(input(f"Masukkan nilai k acak untuk {nama} [1 < k < {p_el-1}]: "))
```

**Penjelasan:**

- `for i in range(1, 4)` mengulang proses untuk **3 peserta**.
- Harga penawaran wajib di rentang **1 sampai p−1**, karena ElGamal hanya bisa mengenkripsi angka yang lebih kecil dari `p`.
- `k` adalah bilangan acak **sekali pakai** yang dipilih peserta. Nilai `k` inilah yang membuat cipherteks selalu berbeda walaupun penawarannya sama.

### 4.2 Rumus enkripsi ElGamal

```python
# Rumus: a = g^k mod p
a = hitung_mod_exp(g_el, k, p_el)

# Rumus: b = (y^k * m) mod p
y_pangkat_k = hitung_mod_exp(y_el, k, p_el)
b = (y_pangkat_k * penawaran) % p_el

# Simpan ke daftar
peserta_data = {
    "nama": nama,
    "penawaran_asli": penawaran,
    "cipher_a": a,
    "cipher_b": b
}
daftar_peserta.append(peserta_data)
```

**Penjelasan:**

| Komponen | Rumus | Fungsi |
|---|---|---|
| `a` | `g^k mod p` | "Petunjuk" bagi panitia untuk membuka penutup tanpa tahu `k` |
| `b` | `y^k · m mod p` | Penawaran `m` yang ditutupi dengan `y^k` |

- Cipherteks berupa **pasangan** `(a, b)`, sehingga ukurannya 2× plaintext.
- `y^k` berfungsi sebagai "penutup" penawaran. Tanpa kunci privat `x`, penutup ini tidak bisa dihilangkan.
- Data setiap peserta disimpan ke list `daftar_peserta` dalam bentuk **dictionary**, agar bisa didekripsi di tahap berikutnya.

**Contoh:** Alice menawar m = 100 dengan k = 213

- `a = 2^213 mod 467 = 29`
- `b = (132^213 × 100) mod 467 = 375`
- Cipherteks = **(29, 375)**

---

## Bagian 5 — Tahap 4: Dekripsi & Penentuan Pemenang

### 5.1 Tiga langkah dekripsi

```python
pemenang = ""
harga_tertinggi = -1

for peserta in daftar_peserta:
    a = peserta["cipher_a"]
    b = peserta["cipher_b"]
    nama = peserta["nama"]

    # Langkah 1: Hitung s = a^x mod p
    s = hitung_mod_exp(a, x_el, p_el)

    # Langkah 2: Cari s_inv = s^-1 mod p (pakai Extended Euclidean)
    s_inv = cari_invers_modulo(s, p_el)

    # Langkah 3: m = b * s_inv mod p
    m_dekripsi = (b * s_inv) % p_el
```

**Penjelasan:**

Rumus dekripsi ElGamal adalah `m = b · (a^x)⁻¹ mod p`. Di kode, rumus ini dipecah menjadi 3 langkah:

| Langkah | Rumus | Keterangan |
|---|---|---|
| 1 | `s = a^x mod p` | Panitia memakai kunci privat `x` untuk mendapatkan kembali penutup `y^k` |
| 2 | `s_inv = s⁻¹ mod p` | Invers dari penutup, dicari dengan `cari_invers_modulo()` |
| 3 | `m = b · s_inv mod p` | Penutup dihilangkan dari `b`, dan penawaran asli kembali |

**Kenapa hasilnya pasti benar:**

```
s = a^x = (g^k)^x = (g^x)^k = y^k        → s sama dengan penutup yang dipakai peserta
b · s⁻¹ = (y^k · m) · (y^k)⁻¹ = m         → penutup hilang, tersisa m
```

**Contoh:** dekripsi cipherteks Alice (29, 375)

- `s = 29^127 mod 467 = 354`
- `s⁻¹ = 405` (cek: 354 × 405 mod 467 = 1)
- `m = 375 × 405 mod 467 = 100`, yaitu penawaran asli Alice

### 5.2 Verifikasi dan penentuan pemenang

```python
    # Verifikasi
    if m_dekripsi == peserta["penawaran_asli"]:
        print(f"  -> [VALID] Pesan berhasil didekripsi.")
    else:
        print(f"  -> [ERROR] Terjadi kesalahan dekripsi!")

    # Logika penentuan pemenang
    if m_dekripsi > harga_tertinggi:
        harga_tertinggi = m_dekripsi
        pemenang = nama
```

**Penjelasan:**

- **Verifikasi**: hasil dekripsi dibandingkan dengan penawaran asli untuk membuktikan bahwa proses enkripsi dan dekripsi berjalan benar.
- **Pemenang**: `harga_tertinggi` dimulai dari −1. Setiap kali ada penawaran yang **lebih besar**, nilai itu dan nama pesertanya disimpan. Setelah loop selesai, yang tersimpan adalah penawaran terbesar.
- Karena memakai `>` (bukan `>=`), jika ada penawaran tertinggi yang sama, peserta yang **diinput lebih dulu** yang menang.

---

## Bagian 6 — Tahap 5: Hasil Akhir

```python
print("--- HASIL AKHIR LELANG ---")
print(f"Pemenang Lelang: {pemenang}")
print(f"Harga Penawaran Tertinggi: {harga_tertinggi}")
print("Catatan Analisis untuk Laporan:")
print("1. Kunci Sesi DH digunakan untuk mengamankan jalur transmisi (simulasi).")
print("2. Enkripsi ElGamal membutuhkan 2 parameter (a, b) sehingga ukuran data 2x lipat.")
print("3. Jika dua peserta memasukkan 'penawaran' yang sama tapi 'k' berbeda,")
print("   maka cipherteks (a, b) yang dihasilkan akan berbeda (Probabilistik).")
```

**Penjelasan:** program mencetak nama pemenang, harga tertinggi, dan tiga catatan analisis tentang peran Diffie-Hellman, ukuran cipherteks ElGamal, dan sifat probabilistiknya.

Baris paling bawah program:

```python
if __name__ == "__main__":
    main()
```

memastikan `main()` hanya berjalan jika file dijalankan langsung, bukan saat di-*import* oleh file lain.

---

## Contoh Menjalankan

**Input:**

| Tahap | Input |
|---|---|
| Diffie-Hellman | p = 23, g = 5, x_A = 6, x_B = 15 |
| ElGamal | p = 467, g = 2, x = 127 |
| Peserta 1 | Alice, penawaran 100, k = 213 |
| Peserta 2 | Bob, penawaran 300, k = 50 |
| Peserta 3 | Charlie, penawaran 300, k = 77 |

**Output (diringkas):**

```
--- TAHAP 1: DIFFIE-HELLMAN (Pertukaran Kunci Sesi) ---
-> [VALID] 5 adalah akar primitif dari 23.
Panitia mengirim X_A = g^x_A mod p = 5^6 mod 23 = 8
Peserta mengirim X_B = g^x_B mod p = 5^15 mod 23 = 19
Panitia menghitung K = X_B^x_A mod p = 19^6 mod 23 = 2
Peserta menghitung K = X_A^x_B mod p = 8^15 mod 23 = 2
-> [SUKSES] Kunci Sesi disepakati: 2

--- TAHAP 2: ELGAMAL (Pembangkitan Kunci Panitia) ---
-> Kunci Publik Panitia (y) = g^x mod p = 2^127 mod 467 = 132

--- TAHAP 3: PESERTA MENGIRIM PENAWARAN TERENKRIPSI ---
-> Enkripsi Alice:    Cipherteks: (a=29,  b=375)
-> Enkripsi Bob:      Cipherteks: (a=225, b=335)
-> Enkripsi Charlie:  Cipherteks: (a=424, b=338)

--- TAHAP 4: PANITIA MENDEKRIPSI & MENENTUKAN PEMENANG ---
Mendekripsi penawaran dari Alice:
  [Langkah 1] Hitung s = a^x mod p = 29^127 mod 467 = 354
  [Langkah 2] Cari invers dari 354 mod 467 = 405
              (Cek: 354 * 405 mod 467 = 1)
  [Langkah 3] Hitung m = b * s_inv mod p = 375 * 405 mod 467 = 100
  -> [VALID] Pesan berhasil didekripsi.
...
--- HASIL AKHIR LELANG ---
Pemenang Lelang: Bob
Harga Penawaran Tertinggi: 300
```

Perhatikan bahwa **Bob dan Charlie sama-sama menawar 300, tetapi cipherteksnya berbeda**: (225, 335) dan (424, 338). Inilah sifat **probabilistik** ElGamal.

---

## Konsep Penting & Batasan

**Konsep penting:**

- **Keamanan Diffie-Hellman & ElGamal** bertumpu pada sulitnya *Discrete Logarithm Problem*: dari `y = g^x mod p`, sangat sulit menemukan `x` jika `p` besar.
- **Ukuran cipherteks 2× plaintext**, karena satu penawaran menjadi pasangan `(a, b)`.
- **Probabilistik**: penawaran yang sama tidak bisa dikenali dari cipherteksnya.

**Batasan program** (dibuat untuk simulasi dan pembelajaran):

1. **Bilangan prima kecil** (23, 467) dipakai agar perhitungan mudah dicek manual. Implementasi nyata memakai bilangan prima ribuan bit.
2. **Kunci sesi Diffie-Hellman hanya disimulasikan**: kunci `K` dihitung dan ditampilkan, tetapi tidak dipakai untuk mengenkripsi data.
3. **Input `x_A`, `x_B`, `x`, dan `k` tidak divalidasi**: input berupa huruf membuat program berhenti dengan error. Hindari `k = 0` atau `k = p−1`, karena cipherteksnya menjadi `(1, m)` dan penawaran terlihat jelas.
4. **Penawaran seri**: peserta yang diinput lebih dulu dinyatakan menang.
5. **Pengecekan `[VALID]`** hanya untuk membuktikan dekripsi benar; dalam lelang nyata panitia tidak mengetahui penawaran asli.
6. **`cek_akar_primitif()` lambat untuk `p` besar**, karena pengecekan duplikat memakai loop bersarang.
