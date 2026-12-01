# AGENT.md — Instruksi Kerja Web App TP Report Generator

Dokumen ini adalah panduan bagi AI dalam memproses input modul PDF menjadi laporan TP C++.

## Alur Kerja

1. **Baca input dari request**:
   - Identitas mahasiswa: `nama`, `nim`, `kelas`.
   - Teks modul PDF (`pdfText`).

2. **Generate kode C++ sesuai modul PDF**:
   - Buat seluruh file yang diminta modul (misal `*.h`, `*.cpp`, `main.cpp`).
   - **Dilarang ada komentar sama sekali** di dalam kode (`//` maupun `/* ... */`).
   - **Ikuti format penulisan kode dari PDF** (nama struct, nama fungsi/prosedur beserta akhiran `_<NIM>` jika disyaratkan, parameter, tipe data, dan format output).

3. **Simulasi / prediksi output terminal**:
   - Gunakan test case atau contoh input/output yang ada di halaman terakhir modul PDF.
   - Hasilkan `terminalOutput` yang persis sesuai format `cout` pada kode yang dibuat.

4. **Buat penjelasan 1 paragraf (wajib `humanizer`)**:
   - Jelaskan struktur file dan alur kerja program dalam 1 paragraf bahasa Indonesia yang lugas dan natural.
   - Hindari pola AI seperti kontras "bukan X melainkan Y", kalimat penutup dramatis, atau kata klise.

5. **Format output**:
   - Kembalikan JSON valid tanpa markdown fence dengan struktur:
     - `files`: array `{ "name": "...", "content": "..." }`
     - `terminalOutput`: string output terminal
     - `explanation`: string 1 paragraf penjelasan

## Referensi Tampilan

- `codesnap.py` & `termsnap.py` di folder ini adalah referensi desain tampilan CodeSnap (`#abb8c3` frame, `#151718` window, tema `material-theme-darker` tanpa italic) dan terminal gelap VS Code (`#1e1e1e`) yang dirender oleh `index.html` menjadi PDF A4 (Times New Roman 11 pt, margin 2,54 cm, rata kiri).
