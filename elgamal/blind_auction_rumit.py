# ==========================================
# FUNGSI MATEMATIKA DASAR (MURNI LOGIKA)
# ==========================================

def hitung_mod_exp(base, exp, mod):
    """
    Logika Square-and-Multiply (Eksponensial Modular).
    Mengubah rumus: base^exp mod mod
    """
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

def cari_invers_modulo(a, m):
    """
    Logika Extended Euclidean Algorithm (Iteratif).
    Mencari nilai x sedemikian hingga (a * x) mod m = 1
    """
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

def cek_akar_primitif(g, p):
    """
    Logika mengecek akar primitif tanpa fungsi bawaan.
    Syarat: g^1, g^2, ..., g^(p-1) mod p harus menghasilkan semua angka unik 1..p-1.
    """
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

# ==========================================
# MAIN PROGRAM (INPUT MANUAL FULL)
# ==========================================

def main():
    print("="*60)
    print("   SIMULASI LELANG BUTA (BLIND AUCTION) - INPUT MANUAL   ")
    print("="*60)

    # ==========================================
    # TAHAP 1: DIFFIE-HELLMAN
    # ==========================================
    print("\n--- TAHAP 1: DIFFIE-HELLMAN (Pertukaran Kunci Sesi) ---")
    print("Panitia & Peserta menyepakati parameter publik:")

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

    print("\n[PERTUKARAN KUNCI]")
    x_a = int(input("Masukkan kunci privat Panitia (x_A): "))
    x_b = int(input("Masukkan kunci privat Peserta (x_B): "))

    # Hitung nilai publik
    X_a = hitung_mod_exp(g_dh, x_a, p_dh)
    X_b = hitung_mod_exp(g_dh, x_b, p_dh)
    print(f"\nPanitia mengirim X_A = g^x_A mod p = {g_dh}^{x_a} mod {p_dh} = {X_a}")
    print(f"Peserta mengirim X_B = g^x_B mod p = {g_dh}^{x_b} mod {p_dh} = {X_b}")

    # Hitung kunci sesi
    K_panitia = hitung_mod_exp(X_b, x_a, p_dh)
    K_peserta = hitung_mod_exp(X_a, x_b, p_dh)
    print(f"\nPanitia menghitung K = X_B^x_A mod p = {X_b}^{x_a} mod {p_dh} = {K_panitia}")
    print(f"Peserta menghitung K = X_A^x_B mod p = {X_a}^{x_b} mod {p_dh} = {K_peserta}")

    if K_panitia == K_peserta:
        print(f"-> [SUKSES] Kunci Sesi disepakati: {K_panitia}")
    else:
        print("-> [GAGAL] Kunci Sesi tidak cocok!")

    # ==========================================
    # TAHAP 2: ELGAMAL (PEMBANGKITAN KUNCI)
    # ==========================================
    print("\n" + "="*60)
    print("--- TAHAP 2: ELGAMAL (Pembangkitan Kunci Panitia) ---")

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
    print(f"-> Kunci Publik Panitia (y) = g^x mod p = {g_el}^{x_el} mod {p_el} = {y_el}")

    # ==========================================
    # TAHAP 3: ENKRIPSI PENAWARAN (INPUT MANUAL)
    # ==========================================
    print("\n" + "="*60)
    print("--- TAHAP 3: PESERTA MENGIRIM PENAWARAN TERENKRIPSI ---")

    daftar_peserta = []

    # Minta input untuk 3 peserta
    for i in range(1, 4):
        print(f"\n[Peserta {i}]")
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

        # --- LOGIKA ENKRIPSI ELGAMAL ---
        # Rumus: a = g^k mod p
        a = hitung_mod_exp(g_el, k, p_el)

        # Rumus: b = (y^k * m) mod p
        y_pangkat_k = hitung_mod_exp(y_el, k, p_el)
        b = (y_pangkat_k * penawaran) % p_el

        print(f"-> Enkripsi {nama}:")
        print(f"   a = g^k mod p = {g_el}^{k} mod {p_el} = {a}")
        print(f"   b = (y^k * m) mod p = ({y_el}^{k} * {penawaran}) mod {p_el} = {b}")
        print(f"   Cipherteks: (a={a}, b={b})")

        # Simpan ke daftar
        peserta_data = {
            "nama": nama,
            "penawaran_asli": penawaran,
            "cipher_a": a,
            "cipher_b": b
        }
        daftar_peserta.append(peserta_data)

    # ==========================================
    # TAHAP 4: DEKRIPSI & PENENTUAN PEMENANG
    # ==========================================
    print("\n" + "="*60)
    print("--- TAHAP 4: PANITIA MENDEKRIPSI & MENENTUKAN PEMENANG ---")

    pemenang = ""
    harga_tertinggi = -1

    for peserta in daftar_peserta:
        a = peserta["cipher_a"]
        b = peserta["cipher_b"]
        nama = peserta["nama"]

        print(f"\nMendekripsi penawaran dari {nama}:")

        # LOGIKA DEKRIPSI ELGAMAL (Dibedah total)
        # Rumus: m = b * (a^x)^-1 mod p

        # Langkah 1: Hitung s = a^x mod p
        s = hitung_mod_exp(a, x_el, p_el)
        print(f"  [Langkah 1] Hitung s = a^x mod p = {a}^{x_el} mod {p_el} = {s}")

        # Langkah 2: Cari s_inv = s^-1 mod p (pakai Extended Euclidean)
        s_inv = cari_invers_modulo(s, p_el)
        print(f"  [Langkah 2] Cari invers dari {s} mod {p_el} = {s_inv}")
        print(f"              (Cek: {s} * {s_inv} mod {p_el} = {(s * s_inv) % p_el})")

        # Langkah 3: m = b * s_inv mod p
        m_dekripsi = (b * s_inv) % p_el
        print(f"  [Langkah 3] Hitung m = b * s_inv mod p = {b} * {s_inv} mod {p_el} = {m_dekripsi}")

        # Verifikasi
        if m_dekripsi == peserta["penawaran_asli"]:
            print(f"  -> [VALID] Pesan berhasil didekripsi.")
        else:
            print(f"  -> [ERROR] Terjadi kesalahan dekripsi!")

        # Logika penentuan pemenang
        if m_dekripsi > harga_tertinggi:
            harga_tertinggi = m_dekripsi
            pemenang = nama

    # ==========================================
    # TAHAP 5: HASIL AKHIR
    # ==========================================
    print("\n" + "="*60)
    print("--- HASIL AKHIR LELANG ---")
    print(f"Pemenang Lelang: {pemenang}")
    print(f"Harga Penawaran Tertinggi: {harga_tertinggi}")
    print("="*60)
    print("Catatan Analisis untuk Laporan:")
    print("1. Kunci Sesi DH digunakan untuk mengamankan jalur transmisi (simulasi).")
    print("2. Enkripsi ElGamal membutuhkan 2 parameter (a, b) sehingga ukuran data 2x lipat.")
    print("3. Jika dua peserta memasukkan 'penawaran' yang sama tapi 'k' berbeda,")
    print("   maka cipherteks (a, b) yang dihasilkan akan berbeda (Probabilistik).")
    print("="*60)

if __name__ == "__main__":
    main()