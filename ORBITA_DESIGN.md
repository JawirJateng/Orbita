# ORBITA — DESIGN.md
## Dark Satellite Intelligence / Earth Observation Command Center

**Dokumen:** Design specification & frontend implementation guide  
**Produk:** ORBITA — Multi-Source Earth Observation & Aerial Imagery Explorer  
**Versi:** 1.0  
**Status:** Design baseline  
**Design reference:** Hero ORBITA dengan background hitam, grid teknis, headline di kiri, satelit observasi Bumi besar di kanan, dan horizon Bumi sebagai elemen pendukung.

---

## 1. Design Vision

ORBITA harus terasa seperti platform **Earth Observation Intelligence** yang profesional: cinematic, presisi, teknis, minimalis, dan berorientasi pada data.

Arah visual utama:

> **Dark Satellite Intelligence** — sebuah command center observasi Bumi yang menggabungkan citra satelit, katalog multi-provider, pemantauan, dan analisis geospasial dalam satu antarmuka.

Desain mengambil karakter visual dari gambar referensi:
- Background hitam pekat.
- Grid koordinat tipis.
- Navigasi horizontal yang minimal.
- Headline besar dan tegas di sisi kiri.
- Satelit observasi Bumi realistis sebagai focal point di sisi kanan.
- Lengkungan Bumi dan atmosfer sebagai latar pendukung.
- Micro-label, orbit line, telemetry marker, dan status sistem yang halus.
- CTA putih dengan kontras tinggi.

**Jangan** menjadikan globe sebagai objek utama hero. Objek utama adalah satelit. Bumi hanya mendukung konteks orbital dan Earth observation.

## 2. Brand Personality

| Atribut | Arah |
|---|---|
| Karakter | Scientific, precise, confident |
| Kesan | Premium, cinematic, modern |
| Bahasa visual | Satellite intelligence / mission control |
| Kepadatan | Minimal pada public page, information-dense pada workspace |
| Interaksi | Responsif, jelas, tidak berlebihan |
| Animasi | Lambat, halus, purposeful |
| Prioritas | Data readability, usability, performance |

ORBITA bukan game luar angkasa, bukan website sci-fi fiksi, dan bukan dashboard SaaS generik. Semua elemen futuristik harus tetap masuk akal dalam konteks observasi Bumi.

## 3. Design Principles

1. **Satellite-first identity** — satelit menjadi simbol visual utama ORBITA.
2. **Function before decoration** — elemen visual harus membantu orientasi, konteks, atau interaksi.
3. **High contrast** — teks dan kontrol harus mudah dibaca di atas background gelap.
4. **Quiet precision** — garis, border, dan metadata dibuat tipis dan presisi.
5. **Real data only** — jangan menampilkan statistik, status live, telemetry, atau angka yang tidak berasal dari data aktual.
6. **Consistent system** — public pages, workspace, dan admin memiliki identitas visual sama, tetapi layout menyesuaikan tugas.
7. **Progressive enhancement** — efek 3D dan animasi tidak boleh menghambat fungsi utama.
8. **Accessible by default** — keyboard, focus, reduced motion, contrast, dan responsive behavior harus diperhatikan.

## 4. Color System

### 4.1 Core palette

| Token | Hex | Penggunaan |
|---|---|---|
| `--orbita-void` | `#050505` | Background utama public hero |
| `--orbita-black` | `#080A0B` | Background halaman |
| `--orbita-surface` | `#101214` | Surface/panel |
| `--orbita-surface-raised` | `#171A1D` | Panel elevated / popover |
| `--orbita-border` | `#292D31` | Border standar |
| `--orbita-grid` | `#202326` | Grid dekoratif |
| `--orbita-text` | `#F5F5F2` | Teks utama |
| `--orbita-text-secondary` | `#B0B4B8` | Teks sekunder |
| `--orbita-muted` | `#85898D` | Metadata |
| `--orbita-live` | `#35D07F` | Status aktif/online |
| `--orbita-info` | `#75B9FF` | Informasi/link/selection |
| `--orbita-warning` | `#F2B84B` | Peringatan |
| `--orbita-danger` | `#F06A6A` | Error/destructive |
| `--orbita-action` | `#F5F5F2` | Tombol CTA utama |
| `--orbita-action-text` | `#080A0B` | Teks tombol CTA |

### 4.2 Color usage rules

- Gunakan hitam sebagai warna dominan, bukan navy sebagai background utama.
- Biru Bumi berasal dari imagery, horizon atmosfer, atau layer peta.
- Hijau hanya untuk status sukses/online/healthy yang benar-benar valid.
- Jangan menggunakan neon glow sebagai dekorasi default.
- Jangan menggunakan gradient besar yang mengubah karakter hitam minimalis.
- Pastikan teks sekunder tetap memiliki kontras yang cukup.

## 5. Typography

### 5.1 Font direction

Gunakan pasangan font modern dengan karakter teknis, tegas, dan mudah dibaca.

Rekomendasi:
- **Primary UI / headings:** Geist Sans atau Inter.
- **Technical labels / coordinates / telemetry:** Geist Mono atau IBM Plex Mono.

Jika UI UX Pro Max merekomendasikan pasangan font lain yang lebih sesuai, gunakan hasil skill tersebut selama tetap mempertahankan karakter desain referensi.

### 5.2 Typographic scale

| Token | Desktop | Mobile | Penggunaan |
|---|---:|---:|---|
| Display | 52–64 px | 36–42 px | Hero headline |
| H1 | 40–48 px | 32–36 px | Page title |
| H2 | 28–32 px | 24–28 px | Section title |
| H3 | 20–24 px | 20 px | Card/panel title |
| Body large | 16–18 px | 16 px | Hero description |
| Body | 14–16 px | 14–16 px | Isi |
| Label | 11–12 px | 11–12 px | Eyebrow / metadata |
| Micro | 9–10 px | 9–10 px | Telemetry dekoratif |

### 5.3 Typography rules

- Hero headline bold, rapat, dan maksimal 2–3 baris.
- Gunakan line-height sekitar 1.05–1.15 untuk display.
- Body copy memakai line-height sekitar 1.5–1.7.
- Letter spacing lebih lebar hanya untuk micro-label uppercase.
- Jangan memakai uppercase untuk paragraf.
- Hindari terlalu banyak font weight dalam satu halaman.

## 6. Layout & Grid

### 6.1 Public hero canvas

- Minimum height: `min-height: 720px` pada desktop besar atau `100svh`.
- Background: `--orbita-void`.
- Main content memakai container lebar dengan padding responsif.
- Navbar berada di atas dengan tinggi ringkas.
- Hero content menggunakan komposisi dua area:
  - Kiri: eyebrow, headline, deskripsi, CTA, status/metadata.
  - Kanan: satelit 3D sebagai visual utama.
- Grid overlay menggunakan garis sangat tipis dengan opacity rendah.
- Corner marks berada dekat sudut dalam hero frame.
- Orbit paths dan titik telemetry tidak boleh mengganggu teks.

### 6.2 Suggested desktop proportions

- Left text column: sekitar 38–44% lebar konten.
- Right satellite visual: sekitar 56–62%.
- Hero headline memiliki max-width yang cukup untuk menghasilkan baris seperti referensi.
- Satelit boleh overlap secara visual ke area tengah, tetapi tidak boleh menutupi teks dan CTA.

### 6.3 Spacing scale

Gunakan kelipatan 4 px:
`4, 8, 12, 16, 20, 24, 32, 40, 48, 64, 80, 96, 120`.

Jaga ritme spacing konsisten. Hindari padding acak antar-section.

## 7. Signature Hero — Satellite Intelligence

### 7.1 Composition

Hero merupakan identitas utama ORBITA.

**Top navigation**
- Logo ORBITA di kiri.
- Navigasi: Missions, Data, Analysis, Docs.
- Tombol `Launch App` di kanan.
- Navbar transparan/gelap, tanpa card besar.
- Gunakan border bawah tipis bila diperlukan.

**Left content**
- Eyebrow: `ORBITA / EARTH OBSERVATION PLATFORM`.
- Headline: `God's Eye for Satellite Intelligence.`
- Deskripsi singkat tentang pencarian, visualisasi, pemrosesan, dan pengunduhan data satelit multi-provider.
- CTA utama: `[ LAUNCH EXPLORER → ]`.
- Metadata row: UTC, scenes indexed, providers, status.
- Metadata hanya menampilkan angka dan status yang benar-benar tersedia dari backend. Jika belum terhubung, tampilkan label non-realtime atau hilangkan.

**Right visual**
- Satelit pengamat Bumi realistis, berukuran besar.
- Detail yang dapat terlihat: bus satelit, panel surya, antena komunikasi, optical/radar instrument, thermal blanket, mounting structure.
- Gunakan sudut pandang tiga perempat (three-quarter view) agar bentuk satelit terbaca.
- Satelit menjadi objek paling dominan.
- Horizon Bumi dengan atmosfer biru dapat muncul di bagian bawah/kanan sebagai konteks.
- Jangan menjadikan Bumi lebih dominan daripada satelit.

**Technical overlays**
- Grid koordinat halus.
- Orbit arcs berupa garis putus-putus tipis.
- Tracking brackets.
- Crosshair kecil.
- Satellite identifier, misalnya `SENTINEL-2C`, hanya jika konteksnya jelas sebagai label contoh atau benar-benar model yang ditampilkan.
- Parameter seperti sensor, resolusi, altitude, dan orbit tidak boleh dibuat seolah telemetry live jika bukan data aktual.
- Gunakan `SCROLL` indicator di bagian bawah secara minimal.

### 7.2 Hero copy

Contoh copy utama:

**Eyebrow**
`ORBITA / EARTH OBSERVATION PLATFORM`

**Headline**
`God's Eye for Satellite Intelligence.`

**Description**
`Multi-source Earth observation data for monitoring, analysis, and understanding changes on our planet. Search, visualize, process, and download satellite data from global providers.`

**Primary CTA**
`LAUNCH EXPLORER →`

**Navigation**
`Missions` · `Data` · `Analysis` · `Docs` · `Launch App`

Copy dapat disesuaikan untuk bahasa produk, tetapi jangan mengubah karakter ringkas dan percaya diri.

### 7.3 Satellite visual requirements

- Utamakan model 3D realistis melalui Three.js/WebGL jika sesuai dengan stack dan performa.
- Gunakan model yang lisensinya mengizinkan penggunaan dalam proyek.
- Jangan mengklaim model sebagai satelit misi tertentu kecuali model dan labelnya memang cocok.
- Jika model 3D belum tersedia, gunakan image asset berkualitas tinggi yang legal sebagai fallback.
- Jangan menggunakan emoji, ikon datar, kartun, atau spaceship fiksi.
- Berikan pencahayaan terarah untuk memisahkan bentuk satelit dari background.
- Animasi rotasi/orbit lambat dan subtle; hindari gerakan cepat.
- Hormati `prefers-reduced-motion`.
- Sediakan fallback jika WebGL tidak tersedia atau gagal dimuat.

## 8. Navigation & Buttons

### 8.1 Navigation

- Horizontal, ringkas, dan ringan.
- Font kecil hingga sedang.
- Active state menggunakan perubahan warna atau underline tipis.
- Tidak menggunakan pill besar untuk setiap item.
- Mobile memakai menu yang mudah diakses.

### 8.2 Button styles

**Primary**
- Background putih/off-white.
- Teks hitam.
- Bentuk rectangular dengan radius kecil (2–4 px).
- Padding horizontal cukup lebar.
- Hover: sedikit redup atau berubah ke abu terang.
- Focus: outline jelas.

**Secondary**
- Transparent background.
- Border tipis.
- Teks putih.
- Hover: surface sedikit lebih terang.

**Text action**
- Tanpa background.
- Teks putih/sekunder.
- Panah atau icon kecil bila membantu.

Semua tombol harus memiliki aksi yang benar. Jangan membuat CTA dekoratif yang tidak berfungsi.

## 9. Technical Visual Language

Elemen berikut boleh digunakan secara konsisten:
- Coordinate grid.
- Orbital arcs.
- Crosshair.
- Corner brackets.
- Fine divider lines.
- Telemetry labels.
- UTC timestamps.
- Satellite identifiers.
- Sensor labels.
- Scene footprints.
- Small status indicators.

Aturan:
- Dekorasi harus memiliki opacity rendah.
- Jangan menumpuk terlalu banyak overlay.
- Jangan menutupi konten utama.
- Gunakan mono font untuk data teknis.
- Data teknis real harus dibedakan dari decorative labels.

## 10. Design System per Application Area

Identitas hitam dan teknis dipertahankan di semua area, tetapi komposisi harus menyesuaikan pekerjaan pengguna.

### 10.1 Public website

Halaman:
- `/`
- `/about`
- `/features`
- `/data-sources`
- `/documentation`
- `/login`
- `/register`

Karakter:
- Cinematic dan editorial.
- Banyak ruang kosong.
- Visual satelit dan imagery geospasial berkualitas.
- Navigasi minimal.
- CTA jelas.

### 10.2 User workspace

Halaman:
- `/app`
- `/app/explorer`
- `/app/catalog`
- `/app/scenes/[id]`
- `/app/analysis`
- `/app/downloads`
- `/app/workspace`
- `/app/settings`

Karakter:
- Dark operational workspace.
- Sidebar/topbar sesuai information architecture.
- Panel dengan border tipis.
- Density lebih tinggi daripada public pages.
- Data, peta, filter, dan status menjadi prioritas.
- Hindari dekorasi yang mengurangi ruang kerja.

**Explorer**
- MapLibre map sebagai pusat.
- Search/filter panel di kiri.
- Scene results/detail panel di kanan.
- Panel dapat collapse.
- Map controls mudah dijangkau.

**Catalog**
- Table/list yang mudah discan.
- Filter terstruktur.
- Thumbnail imagery.
- Metadata teknis jelas.

**Scene details**
- Preview imagery dan footprint dominan.
- Metadata dan assets terstruktur.
- Provider dan collection jelas.

**Analysis**
- Raster canvas dominan.
- Layer manager, legend, band controls, histogram, dan parameter analisis.
- Output dan provenance harus jelas.

**Downloads**
- Queue dan job status.
- Progress dan status yang mudah dipahami.
- Error dan retry actions jelas.

### 10.3 Admin

Halaman:
- `/admin`
- `/admin/users`
- `/admin/providers`
- `/admin/downloads`
- `/admin/storage`
- `/admin/usage`
- `/admin/logs`

Karakter:
- Operational command center.
- Dense but readable.
- Status provider dan sistem jelas.
- Tabel, filter, audit logs, dan actions konsisten.
- Backend authorization tetap wajib; UI bukan mekanisme keamanan.

## 11. Components

Bangun reusable components, sekurang-kurangnya:

- `SiteHeader`
- `SiteFooter`
- `HeroSection`
- `SatelliteHeroVisual`
- `OrbitalGrid`
- `TelemetryLabel`
- `StatusIndicator`
- `PrimaryButton`
- `SecondaryButton`
- `SectionHeading`
- `WorkspaceShell`
- `WorkspaceSidebar`
- `WorkspaceTopbar`
- `MapCanvas`
- `FilterPanel`
- `SceneCard`
- `SceneTable`
- `MetadataPanel`
- `LayerManager`
- `Legend`
- `AnalysisControlPanel`
- `DownloadJobRow`
- `EmptyState`
- `ErrorState`
- `LoadingState`

Jangan membuat semua komponen menjadi card. Gunakan layout, divider, typography, dan whitespace untuk membangun hierarchy.

## 12. Interaction & Motion

### 12.1 Motion principles

- Motion harus memberi feedback atau konteks.
- Durasi umum: 150–250 ms untuk UI feedback.
- Hero satellite motion: lambat dan subtle.
- Hindari parallax agresif.
- Hindari animasi looping yang mengganggu.
- Hormati `prefers-reduced-motion`.

### 12.2 Required states

Setiap komponen interaktif harus memiliki:
- Default.
- Hover.
- Focus-visible.
- Active.
- Disabled.
- Loading bila relevan.
- Error bila relevan.
- Success bila relevan.

## 13. Responsive Behavior

### Desktop (≥ 1200 px)
- Hero dua kolom.
- Satelit besar di kanan.
- Navigasi penuh.
- Workspace dapat menampilkan beberapa panel berdampingan.

### Tablet (768–1199 px)
- Hero tetap mempertahankan hierarki headline dan satelit.
- Ukuran satelit disesuaikan agar tidak menutupi teks.
- Navigasi dapat dipadatkan.
- Workspace panel dapat collapse.

### Mobile (< 768 px)
- Hero disusun vertikal.
- Headline dan CTA muncul sebelum visual satelit.
- Visual satelit ditampilkan di bawah copy dengan crop yang tetap terbaca.
- Kurangi grid dan telemetry dekoratif.
- Gunakan menu mobile.
- Workspace mengutamakan satu panel utama pada satu waktu.
- Kontrol map tetap dapat digunakan dengan sentuhan.

Jangan sekadar mengecilkan layout desktop. Rancang ulang hierarchy untuk mobile.

## 14. Accessibility

- Semantic HTML.
- Navigasi keyboard.
- Focus-visible yang jelas.
- Contrast memadai untuk teks dan kontrol.
- Alt text deskriptif untuk imagery.
- Informasi tidak hanya dibedakan melalui warna.
- Label input dan error message yang jelas.
- Reduced motion support.
- Tombol dan target sentuh memiliki ukuran yang memadai.
- Jangan menggunakan teks metadata terlalu kecil untuk informasi penting.

## 15. Performance

- Lazy-load visual non-kritis.
- Optimalkan model 3D dan tekstur.
- Gunakan dynamic import untuk komponen WebGL jika diperlukan.
- Sediakan static image fallback.
- Hindari layout shift saat visual dimuat.
- Batasi jumlah particle dan overlay.
- Jangan menjalankan animasi berat pada perangkat mobile low-power.
- Ukur performa; jangan menganggap efek visual gratis.

## 16. Asset Direction

Aset visual yang dibutuhkan:
- Realistic Earth-observation satellite 3D model atau high-quality render.
- Earth horizon / atmospheric rim sebagai background pendukung.
- Satellite imagery thumbnails.
- Provider/mission logos jika penggunaan merek dan lisensinya diizinkan.
- Icons untuk map, layers, analysis, download, settings, dan system status.

Gunakan aset yang memiliki lisensi jelas. Simpan aset lokal proyek dengan nama yang deskriptif dan dokumentasikan sumber serta lisensinya.

## 17. UI UX Pro Max — Mandatory Workflow

UI UX Pro Max Skill sudah terinstal pada environment pengembangan dan wajib digunakan.

Sebelum implementasi UI:
1. Temukan dan baca instruksi lengkap skill melalui mekanisme skill discovery yang tersedia.
2. Jalankan workflow resmi UI UX Pro Max.
3. Gunakan skill untuk mengevaluasi typography, palette, hierarchy, layout, components, interaction, responsiveness, dan accessibility.
4. Terapkan hasilnya ke seluruh halaman ORBITA.
5. Gunakan fitur design search/validation jika disediakan.
6. Jangan mengklaim skill telah digunakan jika belum benar-benar dijalankan.

Dokumen ini menetapkan arah visual produk. UI UX Pro Max menjadi alat wajib untuk membantu memvalidasi dan menyempurnakan keputusan desain.

## 18. Frontend Implementation Guidance

Stack frontend mengikuti master specification ORBITA:
- Next.js App Router.
- React.
- TypeScript strict.
- Tailwind CSS.
- shadcn/ui dan Radix UI sesuai kebutuhan.
- Lucide icons.
- MapLibre GL JS untuk map workspace.
- Three.js/WebGL untuk satellite hero jika layak.

Ketentuan implementasi:
- Gunakan design tokens, jangan hardcode nilai warna berulang.
- Pisahkan komponen visual, data, dan business logic.
- Gunakan reusable components.
- Hindari giant components.
- Gunakan semantic HTML.
- Pastikan semua CTA dan navigation memiliki destination/action nyata.
- Jangan memasukkan statistik palsu.
- Jangan membuat visual provider/API seolah-olah live jika belum terhubung.

## 19. Visual QA Checklist

Sebelum halaman dinyatakan selesai, periksa:

### Brand & composition
- [ ] Background hitam pekat dan konsisten.
- [ ] Satelit adalah focal point utama hero.
- [ ] Bumi hanya menjadi elemen pendukung.
- [ ] Headline berada di sisi kiri pada desktop.
- [ ] Navigasi minimal dan rapi.
- [ ] Grid dan telemetry tidak terlalu ramai.

### Typography
- [ ] Font memiliki karakter seperti referensi.
- [ ] Headline tegas dan mudah dibaca.
- [ ] Body text memiliki line-height nyaman.
- [ ] Metadata tidak terlalu kecil untuk informasi penting.

### Interaction
- [ ] CTA berfungsi.
- [ ] Navigation berfungsi.
- [ ] Hover/focus/active states tersedia.
- [ ] Reduced motion didukung.
- [ ] Loading/error/empty states tersedia sesuai kebutuhan.

### Responsive
- [ ] Desktop diperiksa.
- [ ] Tablet diperiksa.
- [ ] Mobile diperiksa.
- [ ] Satelit tidak menutupi konten.
- [ ] Tidak ada horizontal overflow.

### Technical
- [ ] Model 3D atau fallback termuat.
- [ ] Tidak ada console error.
- [ ] Performa visual dapat diterima.
- [ ] Tidak ada data realtime palsu.
- [ ] Aset dan lisensi terdokumentasi.

Gunakan screenshot/browser visual inspection jika tersedia. Perbaiki masalah yang ditemukan sebelum menyatakan halaman selesai.

## 20. Final Acceptance Criteria

Desain ORBITA diterima apabila:

1. Landing page memiliki identitas Dark Satellite Intelligence yang jelas.
2. Satelit observasi Bumi realistis menjadi focal point utama hero.
3. Komposisi headline kiri dan visual satelit kanan mengikuti referensi.
4. Typography, warna, grid, CTA, dan micro-label konsisten.
5. Bumi hanya menjadi konteks visual pendukung.
6. Seluruh halaman mempertahankan brand identity tanpa memaksakan satu layout.
7. UI UX Pro Max telah digunakan secara nyata.
8. Desktop, tablet, dan mobile telah diperiksa.
9. Semua interaksi yang ditampilkan berfungsi.
10. Tidak ada statistik, telemetry, atau status live yang dibuat-buat.

---

## 21. Instruksi untuk AI Agent

Baca `ORBITA_MASTER_DEVELOPMENT_SPEC_SATELLITE_HERO.md` dan dokumen `DESIGN.md` ini sebelum mengerjakan frontend.

Urutan kerja:
1. Audit repository dan frontend yang sudah ada.
2. Temukan dan baca UI UX Pro Max Skill.
3. Gunakan skill untuk memvalidasi arah desain pada dokumen ini.
4. Buat atau perbarui design tokens dan `DESIGN_SYSTEM.md`.
5. Implementasikan public landing page terlebih dahulu, terutama hero satellite intelligence.
6. Implementasikan halaman public lainnya.
7. Lanjutkan ke user workspace dan admin sesuai roadmap master specification.
8. Jalankan lint, typecheck, test, build, dan visual QA.
9. Catat progress dan blocker dalam dokumentasi proyek.

**Jangan berhenti pada mockup atau rencana. Implementasikan desain ke dalam kode frontend yang berfungsi. Jangan mengubah arsitektur atau kebutuhan produk yang sudah ditetapkan dalam master specification tanpa alasan teknis yang terdokumentasi.**
