export default async function handler(req, res) {
  if (req.method !== 'POST') {
    return res.status(405).json({ error: 'Method not allowed' });
  }

  const baseUrl = (process.env.BASE_URL || 'https://api-cdn.deploy.com/api/v1').replace(/\/$/, '');
  const apiKey = process.env.API_KEY;
  const model = process.env.MODEL || 'zai-org/glm-5.3-flash';

  if (!apiKey) {
    return res.status(500).json({ error: 'API_KEY belum diset di environment variables.' });
  }

  try {
    const { nama, nim, kelas, pdfText } = req.body || {};
    if (!nama || !nim || !kelas || !pdfText) {
      return res.status(400).json({ error: 'Data mahasiswa dan isi PDF wajib diisi.' });
    }

    const systemPrompt = `Kamu adalah asisten pembuat laporan Tugas Pendahuluan (TP) Struktur Data C++.
Aturan WAJIB:
1. Buat semua file kode C++ sesuai spesifikasi di teks PDF modul (misal header .h, implementasi .cpp, dan main.cpp).
2. DILARANG ADA KOMENTAR SAMA SEKALI di dalam kode (jangan gunakan // atau /* ... */).
3. Ikuti format penulisan kode dari PDF (nama struct, nama fungsi/prosedur beserta akhiran _${nim} jika diminta di ketentuan, parameter, tipe data, dan format output).
4. Buat simulasi output terminal yang persis mengikuti contoh/test case di halaman terakhir PDF.
5. Buat penjelasan 1 paragraf dalam bahasa Indonesia yang natural dan lugas (ikuti aturan humanizer: tanpa pola "bukan X melainkan Y", tanpa kalimat penutup dramatis, tanpa kata klise AI, langsung jelaskan struktur dan alur program).
6. Jawab HANYA dalam format JSON valid tanpa markdown fence:
{
  "files": [
    { "name": "nama_file.h", "content": "..." },
    { "name": "nama_file.cpp", "content": "..." },
    { "name": "main.cpp", "content": "..." }
  ],
  "terminalOutput": "teks output terminal lengkap...",
  "explanation": "1 paragraf penjelasan..."
}`;

    const response = await fetch(`${baseUrl}/chat/completions`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${apiKey}`
      },
      body: JSON.stringify({
        model,
        temperature: 0.2,
        messages: [
          { role: 'system', content: systemPrompt },
          {
            role: 'user',
            content: `Nama: ${nama}\nNIM: ${nim}\nKelas: ${kelas}\n\nIsi Modul PDF:\n${pdfText.slice(0, 24000)}`
          }
        ]
      })
    });

    if (!response.ok) {
      const errText = await response.text();
      return res.status(response.status).json({ error: `AI API error: ${errText}` });
    }

    const data = await response.json();
    let content = data.choices?.[0]?.message?.content || '';
    content = content.replace(/^```json\s*/i, '').replace(/^```\s*/i, '').replace(/```\s*$/i, '').trim();

    const parsed = JSON.parse(content);
    return res.status(200).json(parsed);
  } catch (err) {
    return res.status(500).json({ error: err.message || 'Gagal memproses permintaan.' });
  }
}
