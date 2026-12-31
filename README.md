# Trainz 22 DLSS & Frame Generation Enabler

[Download installer Windows x64](https://github.com/mrkhoirul/Trainz22-DLSS-FG-Enabler/releases/latest) · [Builds](https://github.com/mrkhoirul/Trainz22-DLSS-FG-Enabler/actions) · [Panduan](installer/BACA-DULU.txt)

Installer komunitas untuk **Trainz 22 Platinum Edition, Steam build 143832, DirectX 11**.
Proyek ini memasang MFG Unlocker dan perbaikan untuk jendela render Trainz saat berpindah ke fullscreen.
Trainz tetap menggunakan DirectX 11. Dukungan GPU dan hasil performa bisa berbeda. Prototipe diuji pada RTX 4060, driver 621.47, Windows 11, 1920 × 1080.

## Mulai bermain

1. Cek build di launcher. Pilih DirectX 11 dan hilangkan centang Full screen. Tutup game dan launcher.
2. Ambil EXE dan SHA256SUMS.txt dari rilis yang sama. Di PowerShell, bandingkan hasil perintah berikut dengan isi file checksum.

   ```powershell
   Get-FileHash .\Trainz22-DLSS-FG-Enabler-v1.0.0.exe -Algorithm SHA256
   ```

3. Jalankan installer dengan akun biasa. Pastikan folder yang terdeteksi berisi TRS22.exe, lalu pilih **Install**.
4. Buka Trainz dalam mode windowed. Tekan Backspace. Cek **FG state On** dan **Applied 2x** sebelum mencoba Alt+Enter. DLSS Super Resolution awalnya mati. Untuk DLAA, aktifkan DLSS lalu pilih DLAA bila tersedia.
5. Jika muncul *Waiting for DLSS*, tunggu sampai menu utama siap. Bila tetap muncul, tutup game lalu periksa versi game dan konflik mod sebelum mencoba **Repair**.

## Perubahan di komputer

- Installer dan DLL pendamping belum ditandatangani. Jangan matikan proteksi Windows. Gunakan hanya rilis dari sumber yang kamu percaya.
- Installer mencari Python x64 3.10+ atau mengunduh Python embeddable 3.14.4 dari python.org ke `%LOCALAPPDATA%\TRS22Combo`. Install dan Repair memerlukan internet. Paket Python dan MFG diperiksa dengan SHA-256.
- Installer mengunduh [MFG Unlocker v1.8.2](https://github.com/dashdogy/MFG-Unlocker/releases/tag/v1.8.2), menyesuaikan salinan lokal DLL versi tersebut untuk child window dan kepemilikan hidden window, lalu memverifikasi hasilnya. Source ada di `installer/Trainz.py` dan `installer/TRS22Owner.c`. Upstream [PR #289](https://github.com/dashdogy/MFG-Unlocker/pull/289) menggunakan implementasi C++ terpisah.
- File mod meliputi `WINMM.dll`, `TRS22Owner.dll`, `TRS22-Community-1.txt`, `MFG-Unlocker` dan `RTXMFG-Streamline`. TRS22.exe tetap utuh.
- **Repair** memasang ulang komponen yang dikenali sambil mempertahankan konfigurasi. **Remove** melepas mod. Keduanya mencadangkan file di `TRS22-Combo-Backups`. Backup dan Python lokal tetap ada setelah Remove. Simpan backup secara pribadi.
- Jika DLL asing terdeteksi, ikuti petunjuk mod asal. Jangan menimpa file yang belum dikenali.

## Build dan pengujian

Gunakan Debian 13 x86-64 atau WSL Debian 13. Dari root repo, pasang dependensi dengan hak administrator lalu build sebagai pengguna biasa.

```bash
sudo apt-get update
sudo apt-get install -y ca-certificates curl gcc-mingw-w64-x86-64-posix mingw-w64-x86-64-dev nsis python3 7zip
bash build.sh
```

Build mengompilasi DLL dari source, memasukkan hash DLL dan versi ke salinan sementara, mengemas EXE dengan NSIS, lalu memeriksa isi EXE. Pengujian menggunakan folder game tiruan dan arsip MFG asli tanpa menjalankan DLL. Untuk memakai arsip lokal, jalankan `MFG_ARCHIVE=/absolute/path/MFGUnlocker-v1.8.2.zip bash build.sh`.

Hasil ada di `dist/`. Hash DLL bisa berubah saat toolchain berubah. Tinjau hash build terdahulu di `installer/manage.py` sebelum rilis baru. Uji GUI, deteksi Steam, unduhan Python, Repair, Remove, FG dan Alt+Enter di Windows sebelum membuat tag. CI Linux tidak menjalankan Trainz.

## Rilis

Push ke main, pull request dan Run workflow membuat artefak pengujian. Unduh artefak dari Actions untuk tes Windows. Push tag vX.Y.Z yang sama dengan isi VERSION memublikasikan EXE dan SHA256SUMS.txt secara otomatis. Untuk versi baru, ubah VERSION, commit, push dan tunggu build hijau sebelum membuat tag baru. Jangan pindahkan tag yang sudah dirilis.

## Kredit dan lisensi

**Credits to Khoirul Azkiya (mrkhoirul)** · [MIT](LICENSE) untuk kode installer dan helper.
MFG Unlocker oleh Michael Robles (dashdogy) memiliki [lisensi](LICENSE-MFG) dan [pemberitahuan pihak ketiga](NOTICE.md) tersendiri. Game, Python, model NVIDIA dan paket MFG tidak disertakan dalam repositori. Proyek independen ini tidak berafiliasi dengan N3V Games atau NVIDIA.
