# PacilFind — Lost & Found Fasilkom UI

Platform Lost & Found untuk mahasiswa dan civitas akademika Fakultas Ilmu Komputer Universitas Indonesia (Fasilkom UI / Pacil). Memudahkan pelaporan dan pencarian barang hilang maupun barang temuan di lingkungan kampus.

## Anggota Kelompok

- Azka Nirwasita Yudya 2606806995
- Madina Azkiya Shafira 2606859515
- Rifky Reyaldo 2606860113

## Cara Menjalankan Server

1. Buat dan aktifkan virtual environment:

   ```bash
   # Windows (PowerShell)
   python -m venv venv
   .\venv\Scripts\Activate.ps1

   # macOS / Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

2. Install dependensi:

   ```bash
   pip install -r requirements.txt
   ```

3. Jalankan migrasi database:

   ```bash
   python manage.py migrate
   ```

4. Jalankan server lokal:

   ```bash
   python manage.py runserver
   ```

5. Buka `http://127.0.0.1:8000/` di browser.
