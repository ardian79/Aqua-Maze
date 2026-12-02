# Aqua Maze

**Petualangan Edukasi Ekosistem Bawah Laut** — Game arcade 2D bergaya labirin (*Pac-Man style*) yang dibangun menggunakan **Python**, **Pygame**, dan **PyCairo**. Pemain mengendalikan ikan karang untuk mengumpulkan plankton, menghindari sampah mikroplastik dan ubur-ubur beracun, serta menjelajahi tiga zona kedalaman laut.

---

## Tampilan Game

| Menu Utama | Gameplay |
| :---: | :---: |
| ![Tampilan Menu Aqua Maze](assets/tampilan-menu.png) | ![Tampilan Gameplay Aqua Maze](assets/tampilan-game.png) |

---

## Fitur Utama

* **Aset Vektor Prosedural (PyCairo):** Seluruh sprite karakter, musuh, item, dinding karang, dan efek *spotlight* digambar melalui kode vektor di `generator.py` lalu diekspor ke PNG.
* **3 Zona Kedalaman Laut:** Progresi level dengan perubahan tampilan dinding, tingkat pencahayaan, jumlah mikroplastik, dan kecepatan musuh.
* **AI Musuh Beragam:** Tiga pola perilaku ubur-ubur berbeda (pengejar, acak, dan penjaga area).
* **Power-Up Bubble Guard:** Perisai sementara yang mempercepat renang, menyapu mikroplastik menjadi poin bonus, serta mengusir ubur-ubur.
* **Pojok Edukasi Laut:** Menampilkan fakta singkat mengenai pelestarian ekosistem laut di setiap akhir level dan layar selesai.
* **Menu Interaktif:** Dilengkapi Menu Utama, halaman **Cara Main**, tombol **Pause** di HUD, serta dukungan background eksternal (`background-menu` dan `background-laut`) di folder `assets/external/`.

---

## Elemen Permainan

| Elemen | Keterangan |
| :--- | :--- |
| **Ikan Karang (Pemain)** | Karakter utama dengan 3 nyawa yang bergerak menyusuri labirin. |
| **Plankton (`+10 Poin`)** | Makanan alami ikan yang harus dihabiskan seluruhnya untuk naik level. |
| **Mikroplastik (`-15 Poin`)** | Sampah plastik yang memperlambat gerak ikan selama 3 detik (menjadi `+15 Poin` saat *Bubble Guard* aktif). |
| **Gelembung Filter (`+50 Poin`)** | Mengaktifkan **Bubble Guard** selama 6 detik untuk menyapu mikroplastik dan mengusir ubur-ubur (`+100 Poin`). |
| **Ubur-ubur Beracun (Musuh)** | Mengurangi 1 nyawa saat tersentuh. **Merah:** mengejar pemain, **Ungu:** bergerak acak, **Oranye:** mengejar dari jauh dan menjaga sudut labirin saat dekat. |

---

## Zona Kedalaman Laut

1. **Level 1 — Zona Fotik (0 – 200 m):** Perairan dangkal yang terang dengan terumbu karang biru.
2. **Level 2 — Zona Twilight (200 – 1.000 m):** Perairan remang-remang dengan visibilitas lebih gelap, mikroplastik tambahan, dan musuh lebih cepat.
3. **Level 3 — Zona Abisal (> 1.000 m):** Laut dalam yang gelap gulita dengan efek cahaya *spotlight* yang mengikuti posisi ikan.

---

## Konsep Grafika Komputer yang Diterapkan

| Konsep | Implementasi |
| :--- | :--- |
| **Translasi** | `ctx.translate()` untuk memusatkan titik asal kanvas PyCairo, pergerakan karakter antar-grid, animasi mengapung (*sinusoidal*), dan *spotlight* Zona Abisal. |
| **Skala (*Scaling*)** | `ctx.scale()` membentuk elips badan ikan dari lingkaran; `pygame.transform.smoothscale()` menyesuaikan ukuran sprite dan background. |
| **Rotasi** | `ctx.rotate()` pada aset botol mikroplastik; `pygame.transform.rotate()` untuk arah hadap atas/bawah ikan. |
| **Refleksi (*Flip*)** | `pygame.transform.flip()` untuk membalik arah hadap ikan ke kiri. |
| **Primitif 2D & Poligon** | `move_to()`, `line_to()`, `rectangle()`, dan `arc()` untuk membentuk siluet botol plastik, dinding karang, dan mata karakter. |
| **Kurva Bézier Kubik** | `ctx.curve_to()` untuk lekukan ekor/sirip ikan serta animasi tentakel ubur-ubur 2 *frame*. |
| **Region Clipping** | `ctx.clip_preserve()` dipadukan dengan `ctx.save()` dan `ctx.restore()` untuk mengisolasi corak garis pada badan ikan. |
| **Shading & Gradasi** | `cairo.LinearGradient` dan `cairo.RadialGradient` untuk efek pencahayaan, kilau gelembung, aura *Bubble Guard*, dan *spotlight*. |
| **Alpha Blending** | Format `cairo.FORMAT_ARGB32` dan `pygame.SRCALPHA` untuk transparansi ubur-ubur serta *overlay* kegelapan laut dalam. |

---

## Struktur Proyek

```text
Aqua Maze/
├── assets/
│   ├── cairo/
│   ├── external/
│   ├── tampilan-menu.png
│   └── tampilan-game.png
├── entities.py
├── generator.py
├── graphic.py
├── main.py
├── maze.py
├── settings.py
└── README.md
```

---

## Prasyarat & Instalasi

Pastikan **Python 3.10+** sudah terpasang di perangkat kamu, lalu instal pustaka yang dibutuhkan:

```bash
pip install pygame pycairo
```

---

## Cara Menjalankan

1. Masuk ke direktori proyek:
   ```bash
   cd "Aqua Maze"
   ```
2. *(Opsional)* Generate ulang seluruh aset PyCairo:
   ```bash
   python generator.py
   ```
3. Jalankan game:
   ```bash
   python main.py
   ```

---

## Kontrol Permainan

| Tombol | Fungsi |
| :--- | :--- |
| `Panah` / `W A S D` | Menggerakkan ikan atau navigasi menu dan pause |
| `Mouse Klik Kiri` | Memilih tombol pada Menu Utama, Cara Main (`Kembali`), tombol `Pause` di HUD, dan menu Pause |
| `Enter` / `Spasi` | Konfirmasi pilihan menu/pause, lanjut level, atau main lagi |
| `Esc` | Jeda (*Pause*) / lanjutkan permainan, kembali ke Menu Utama (dari Cara Main / Game Over / Menang), atau keluar saat di Menu Utama |
| `R` | Main lagi saat layar *Game Over* atau *Menang* |
