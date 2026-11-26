# ORBITA --- Master Development Specification

**Dokumen tunggal untuk perencanaan, desain, dan implementasi
menggunakan OpenCode**\
**Versi:** 1.0 --- 24 November 2026\
**Status:** Product & Technical Blueprint\
**Nama produk:** ORBITA\
**Deskripsi:** Multi-Source Earth Observation & Aerial Imagery Explorer\
**Slogan:** *Explore Earth. Understand More.*

------------------------------------------------------------------------

## 0. Instruksi Utama untuk OpenCode

Dokumen ini adalah sumber acuan utama (*single source of truth*) untuk
membangun ORBITA. Baca seluruh dokumen sebelum melakukan perubahan kode.

### Aturan kerja

1.  Jangan langsung membangun seluruh fitur sekaligus. Implementasikan
    berdasarkan fase pada bagian 18.
2.  Sebelum coding, periksa repository yang sudah ada. Pertahankan kode
    yang masih relevan dan jangan menimpa konfigurasi tanpa alasan.
3.  Jika repository kosong, buat monorepo sesuai struktur pada bagian 5.
4.  Jangan mengarang endpoint, parameter, koleksi STAC, ketersediaan
    aset, lisensi, atau kemampuan provider. Verifikasi melalui
    dokumentasi resmi dan buat adapter berdasarkan kemampuan aktual.
5.  Jangan menganggap semua provider menyediakan pencarian, preview,
    pemrosesan, dan unduhan. Bedakan layanan katalog, visualisasi,
    processing, dan akses aset asli.
6.  Gunakan versi dependency stabil yang saling kompatibel. Kunci versi
    dan catat keputusan versi dalam dokumentasi.
7.  Terapkan TypeScript strict mode, validasi Pydantic, linting,
    formatting, testing, dan type checking.
8.  Jangan menaruh API key, password, token, atau kredensial provider di
    frontend, repository, log, maupun file contoh.
9.  Gunakan data contoh/mock hanya untuk development dan testing. Tandai
    secara eksplisit; jangan tampilkan data simulasi seolah-olah data
    real-time.
10. Setiap fitur harus memiliki loading, empty, error, dan success state
    yang sesuai.
11. Jangan membuat tombol atau menu dekoratif yang tidak berfungsi. Jika
    fitur belum tersedia, tampilkan status *Coming soon* atau
    nonaktifkan dengan penjelasan.
12. Buat perubahan kecil, terukur, dan dapat diuji. Setelah setiap fase,
    jalankan test, lint, type check, dan build yang relevan.
13. Jangan melakukan refactor besar yang tidak diperlukan untuk
    menyelesaikan task.
14. Perbarui dokumentasi jika ada perubahan arsitektur, endpoint, skema
    database, konfigurasi, atau perilaku fitur.
15. Jika ada konflik antara implementasi lama dan dokumen ini, jelaskan
    konflik dan usulkan perubahan sebelum melakukan migrasi berisiko.

### Definition of Done

Sebuah fitur dianggap selesai jika: - Kebutuhan dan acceptance criteria
terpenuhi. - Validasi input dan error handling tersedia. - Loading,
empty, dan error state tersedia. - Hak akses diperiksa di backend. -
Test relevan lulus. - Tidak ada secret yang terekspos. - Dokumentasi
terkait diperbarui. - Build dan type checking berhasil.

------------------------------------------------------------------------

# 1. Product Requirements Document (PRD)

## 1.1 Ringkasan produk

ORBITA adalah platform web geospasial global yang mengintegrasikan
katalog citra satelit, citra udara, dan produk penginderaan jauh dari
berbagai penyedia data. Pengguna dapat mencari data berdasarkan lokasi,
waktu, satelit, sensor, resolusi, tutupan awan, dan provider; melihat
footprint serta preview; melakukan visualisasi dan analisis raster; lalu
mengunduh produk asli atau hasil pemrosesan sesuai ketersediaan dan
lisensi.

ORBITA bukan penyedia satelit dan tidak mengklaim memiliki seluruh data.
ORBITA bertindak sebagai lapisan integrasi, penemuan, visualisasi,
pemrosesan, dan pengelolaan akses data dari sumber eksternal.

## 1.2 Masalah yang ingin diselesaikan

-   Data penginderaan jauh tersebar di banyak katalog dan portal.
-   Format metadata dan mekanisme pencarian berbeda antar-provider.
-   Pengguna kesulitan membandingkan scene dari berbagai sumber.
-   Preview, analisis, dan unduhan sering berada pada layanan terpisah.
-   Pengguna membutuhkan alur kerja yang konsisten dari pencarian hingga
    hasil analisis.

## 1.3 Tujuan produk

1.  Menyediakan satu antarmuka untuk menemukan data dari banyak
    provider.
2.  Menormalkan metadata scene agar dapat dibandingkan.
3.  Menyediakan peta global dan pemilihan Area of Interest (AOI).
4.  Menyediakan preview dan visualisasi raster.
5.  Menyediakan analisis penginderaan jauh dasar.
6.  Mengelola unduhan asynchronous dan hasil pemrosesan.
7.  Menyediakan workspace proyek dan riwayat pengguna.
8.  Menyediakan monitoring provider dan administrasi platform.

## 1.4 Pengguna sasaran

-   Mahasiswa dan dosen geografi, geodesi, geomatika, serta penginderaan
    jauh.
-   Peneliti lingkungan, kehutanan, pertanian, kebencanaan, dan
    kelautan.
-   GIS analyst dan remote sensing analyst.
-   Instansi pemerintah, organisasi kemanusiaan, dan konsultan.
-   Pengguna umum yang membutuhkan eksplorasi citra.

## 1.5 Persona dan kebutuhan

  -----------------------------------------------------------------------
  Persona                             Kebutuhan utama
  ----------------------------------- -----------------------------------
  Mahasiswa                           Mencari citra, melihat metadata,
                                      membuat komposit, mengunduh data

  Peneliti                            Membandingkan waktu, resolusi,
                                      sensor, dan sumber data

  GIS analyst                         AOI, clipping, reprojection, indeks
                                      raster, ekspor

  Admin                               Memantau provider, user, kuota,
                                      job, storage, dan log
  -----------------------------------------------------------------------

## 1.6 Ruang lingkup

### Termasuk dalam produk

-   Public landing website.
-   Authentication dan role management.
-   User dashboard dan workspace.
-   Multi-provider catalog search.
-   Satellite/mission and sensor catalog.
-   Global map explorer.
-   AOI drawing dan upload GeoJSON.
-   Scene metadata dan footprint.
-   Raster preview dan band visualization.
-   Indeks raster dasar.
-   Download manager.
-   AOI clipping dan ekspor GeoTIFF.
-   Admin dashboard.
-   Logging, monitoring, dan dokumentasi.

### Tidak menjadi target awal

-   Mengoperasikan satelit sendiri.
-   Menyediakan semua arsip citra komersial secara gratis.
-   Mengunduh seluruh data provider tanpa batas.
-   Menggantikan software GIS desktop untuk seluruh analisis lanjutan.
-   Menjamin semua scene memiliki preview atau aset unduhan.
-   Menyediakan data drone mentah/telemetri penerbangan dari setiap item
    OpenAerialMap.

## 1.7 Functional requirements

  -----------------------------------------------------------------------
  ID                      Kebutuhan               Prioritas
  ----------------------- ----------------------- -----------------------
  FR-001                  Pengguna dapat          Must
                          registrasi, login, dan  
                          logout                  

  FR-002                  Sistem memiliki role    Must
                          user dan admin          

  FR-003                  Sistem menampilkan      Must
                          daftar provider dan     
                          status integrasi        

  FR-004                  Sistem menampilkan      Must
                          daftar                  
                          satellite/mission dan   
                          sensor                  

  FR-005                  Pengguna dapat mencari  Must
                          scene berdasarkan AOI   
                          dan tanggal             

  FR-006                  Pengguna dapat          Must
                          memfilter provider,     
                          mission, sensor,        
                          resolusi, dan cloud     
                          cover                   

  FR-007                  Sistem menampilkan      Must
                          footprint dan metadata  
                          scene                   

  FR-008                  Sistem menampilkan      Must
                          preview jika aset       
                          tersedia                

  FR-009                  Pengguna dapat          Must
                          menggambar atau         
                          mengunggah AOI          

  FR-010                  Pengguna dapat melihat  Should
                          RGB/false-color jika    
                          band tersedia           

  FR-011                  Pengguna dapat          Should
                          menjalankan NDVI dan    
                          NDWI untuk data yang    
                          kompatibel              

  FR-012                  Pengguna dapat membuat  Must
                          download job            

  FR-013                  Sistem memproses        Must
                          unduhan melalui         
                          background worker       

  FR-014                  Pengguna dapat melihat  Must
                          status dan riwayat      
                          unduhan                 

  FR-015                  Pengguna dapat          Should
                          menyimpan AOI dan       
                          proyek                  

  FR-016                  Admin dapat mengelola   Must
                          user dan provider       

  FR-017                  Admin dapat melihat     Must
                          job, error, dan         
                          penggunaan storage      

  FR-018                  Sistem menyediakan      Must
                          audit log untuk         
                          tindakan penting        

  FR-019                  Sistem dapat            Should
                          menampilkan data        
                          aerial/drone dari       
                          OpenAerialMap           

  FR-020                  Sistem mendukung        Later
                          provider komersial      
                          sesuai akses dan        
                          lisensi                 
  -----------------------------------------------------------------------

## 1.8 Non-functional requirements

-   **Reliability:** kegagalan satu provider tidak boleh menjatuhkan
    seluruh pencarian.
-   **Performance:** pencarian memakai pagination; peta memakai
    tile/lazy loading; pekerjaan berat berjalan asynchronous.
-   **Security:** semua akses privat divalidasi di backend.
-   **Scalability:** modular monolith dengan worker terpisah; dapat
    dikembangkan tanpa memecah layanan terlalu dini.
-   **Accessibility:** navigasi keyboard, kontras memadai, label
    kontrol, dan status yang dapat dibaca screen reader.
-   **Maintainability:** modul domain dan adapter provider terpisah.
-   **Observability:** structured logs, metrics, trace/correlation ID,
    dan status worker.
-   **Data integrity:** metadata sumber dipertahankan dan hasil
    normalisasi dapat ditelusuri ke provider asli.

## 1.9 MVP acceptance criteria

MVP dapat diterima jika: - Pengguna dapat login. - Pengguna dapat
membuka map explorer. - Pengguna dapat mencari Sentinel-2 dan Landsat
melalui minimal satu integrasi yang berfungsi per misi. - Hasil
pencarian memiliki metadata, footprint, dan status aset. - AOI dapat
digambar dan digunakan dalam pencarian. - Preview dapat ditampilkan jika
tersedia. - Pengguna dapat membuat job unduhan untuk aset yang memang
dapat diakses. - Worker dapat memproses AOI clip untuk format yang
didukung. - Hasil tersedia melalui signed URL yang memiliki masa
berlaku. - Admin dapat melihat status provider dan download jobs. - Test
utama dan build lulus.

------------------------------------------------------------------------

# 2. Product Information Architecture

## 2.1 Public website

  Halaman         Route              Keterangan
  --------------- ------------------ ---------------------------
  Home            `/`                Landing page
  About           `/about`           Misi dan informasi ORBITA
  Features        `/features`        Penjelasan fitur
  Data Sources    `/data-sources`    Provider, misi, koleksi
  Documentation   `/documentation`   Panduan pengguna dan API
  Login           `/login`           Login
  Register        `/register`        Registrasi

## 2.2 User workspace

  Halaman         Route                Keterangan
  --------------- -------------------- -------------------------
  Dashboard       `/app`               Ringkasan
  Explorer        `/app/explorer`      Map-centric search
  Catalog         `/app/catalog`       Daftar dan filter scene
  Scene details   `/app/scenes/[id]`   Detail scene
  Analysis        `/app/analysis`      Analisis raster
  Downloads       `/app/downloads`     Download manager
  Workspace       `/app/workspace`     Proyek, AOI, hasil
  Settings        `/app/settings`      Profil dan preferensi

## 2.3 Admin workspace

  Halaman     Route                Keterangan
  ----------- -------------------- --------------------------
  Overview    `/admin`             Status platform
  Users       `/admin/users`       Pengguna dan role
  Providers   `/admin/providers`   Provider dan konfigurasi
  Downloads   `/admin/downloads`   Job unduhan
  Storage     `/admin/storage`     Penggunaan storage
  Usage       `/admin/usage`       Statistik pemakaian
  Logs        `/admin/logs`        Audit dan system logs

Gunakan tiga layout terpisah: public, workspace, dan admin. Route group
Next.js tidak muncul pada URL. `/app` menjadi dashboard utama; jangan
membuat route overview dan dashboard yang saling tumpang tindih.

------------------------------------------------------------------------

# 3. Design System dan UI/UX

## 3.1 Arah desain

**Geospatial Intelligence + Hybrid Earth.**

Karakter: - Profesional, modern, minimalis, dan berorientasi data. -
Dark-first untuk workspace geospasial. - Public landing page dapat
menggunakan perpaduan dark dan light section secara terkontrol. - Peta
dan citra menjadi elemen visual utama. - Hindari dekorasi berlebihan,
gradient berlebihan, glassmorphism berlebihan, dan kartu tanpa fungsi.

## 3.2 Design tokens

  Token              Nilai
  ------------------ -----------
  Background         `#080F1C`
  Surface            `#101C2E`
  Surface elevated   `#17263B`
  Primary            `#3B82F6`
  Accent             `#22D3EE`
  Text primary       `#F1F5F9`
  Text secondary     `#94A3B8`
  Border             `#26364B`
  Success            `#22C55E`
  Warning            `#F59E0B`
  Danger             `#EF4444`

Gunakan semantic tokens untuk light/dark theme, bukan hardcode warna di
setiap komponen.

## 3.3 Typography

-   Geist Sans sebagai pilihan utama.
-   Inter sebagai alternatif.
-   Gunakan skala tipografi yang konsisten.
-   Angka teknis seperti resolusi, ukuran file, dan koordinat dapat
    menggunakan tabular numerals.

## 3.4 Komponen

-   Button, icon button, input, select, date picker.
-   Dialog, drawer, popover, tooltip.
-   Tabs, segmented control, dropdown.
-   Data table, pagination, filter chips.
-   Status badge, toast, skeleton, empty state.
-   Map toolbar, layer panel, legend.
-   Scene card, scene metadata panel.
-   Download progress, job status.
-   Chart, histogram, statistics panel.

## 3.5 Layout

### Landing page

1.  Sticky horizontal navbar.
2.  Hero: headline/CTA dan visual globe.
3.  Provider strip.
4.  Interactive map preview.
5.  Features.
6.  How it works.
7.  Use cases.
8.  CTA.
9.  Footer.

### Workspace

-   Sidebar navigasi.
-   Topbar dengan global search, notifikasi, profil.
-   Main content dengan grid responsif.
-   Explorer menggunakan layout map-centric.
-   Analysis menggunakan layout visualization-centric.
-   Downloads menggunakan layout task-centric.

### Explorer

-   Panel kiri: pencarian, tanggal, filter, AOI.
-   Tengah: MapLibre map.
-   Panel kanan: hasil scene/detail.
-   Panel dapat di-collapse.
-   Mobile: panel menjadi drawer/bottom sheet.

## 3.6 UX states

Setiap fitur data harus memiliki: - Initial state. - Loading state. -
Empty state. - Partial result state. - Error state. - Retry state. -
Success state.

Jangan menampilkan angka statistik palsu pada dashboard. Gunakan empty
state jika belum ada data.

------------------------------------------------------------------------


## 3.7 Mandatory UI UX Pro Max Skill

**UI UX Pro Max Skill sudah terinstal di environment OpenCode. Skill ini WAJIB digunakan** dalam seluruh proses perancangan, implementasi, evaluasi, dan penyempurnaan frontend ORBITA.

### 3.7.1 Aktivasi dan penggunaan skill

Sebelum mengerjakan UI atau frontend:

1. Temukan skill UI UX Pro Max melalui mekanisme skill discovery yang tersedia di OpenCode.
2. Baca instruksi lengkap skill dan file referensi yang diwajibkan oleh skill.
3. Ikuti workflow resmi UI UX Pro Max. Jangan hanya menyebut nama skill dalam dokumentasi atau prompt.
4. Gunakan rekomendasi dan kemampuan skill untuk menghasilkan design direction, design system, layout, typography, color palette, component patterns, interaction patterns, dan responsive behavior.
5. Jika skill menyediakan fitur design search, guideline lookup, atau design validation, gunakan sesuai kebutuhan.
6. Jangan menginstal ulang skill karena skill sudah tersedia.
7. Jika skill tidak dapat ditemukan atau dijalankan, laporkan masalahnya secara eksplisit. Jangan mengklaim telah menggunakannya.

### 3.7.2 Design workflow wajib

Sebelum implementasi halaman:

1. Jalankan workflow UI UX Pro Max.
2. Tentukan design direction yang sesuai dengan karakter ORBITA.
3. Tentukan color palette, typography pairing, spacing scale, radius, elevation, dan semantic tokens.
4. Tentukan layout dan visual hierarchy setiap halaman.
5. Tentukan reusable component system dan interaction patterns.
6. Tentukan responsive behavior untuk desktop, tablet, dan mobile.
7. Dokumentasikan hasil keputusan desain dalam `DESIGN_SYSTEM.md`.
8. Implementasikan desain menggunakan design tokens dan reusable components.
9. Lakukan visual inspection setelah implementasi dan perbaiki temuan.

### 3.7.3 Design direction ORBITA

Pertahankan konsep **Geospatial Intelligence + Hybrid Earth** dengan karakter:

- Premium geospatial platform.
- Professional scientific software.
- Modern minimalist interface.
- Sophisticated visual hierarchy.
- Data-focused interaction.
- Dark-first workspace.
- Responsive and accessible design.

UI UX Pro Max harus membantu menentukan keputusan desain yang tepat untuk kebutuhan geospasial ORBITA. Jangan menyalin identitas visual produk lain.

### 3.7.4 Cakupan halaman

Gunakan workflow dan pedoman UI UX Pro Max pada seluruh halaman berikut:

- Public landing page.
- About, Features, Data Sources, dan Documentation.
- Login dan Register.
- User Dashboard.
- Map Explorer.
- Satellite Catalog.
- Scene Details.
- Analysis Workspace.
- Download Manager.
- User Workspace.
- Settings.
- Admin Dashboard.

Sesuaikan layout dengan tujuan halaman: landing page bersifat editorial, Explorer bersifat map-centric, Analysis bersifat visualization-centric, Download Manager bersifat task-centric, dan Admin bersifat operational-monitoring-centric.

### 3.7.5 Anti AI-slop design rules

Hindari:

- Generic AI dashboard layouts.
- Gradient berlebihan.
- Glassmorphism berlebihan.
- Elemen dekoratif tanpa fungsi.
- Floating cards yang tidak diperlukan.
- Terlalu banyak rounded cards.
- Gaya ikon yang tidak konsisten.
- Animasi berlebihan.
- Statistik palsu.
- Lorem ipsum pada halaman final.
- Layout berulang tanpa mempertimbangkan fungsi halaman.

### 3.7.6 UI quality assurance

Setiap halaman wajib diperiksa terhadap:

- Visual hierarchy.
- Typography dan spacing consistency.
- Alignment dan component consistency.
- Responsive behavior.
- Accessibility dan color contrast.
- Hover, focus, active, disabled, loading, dan error states.
- Overflow dan layout breaking.
- Konsistensi antarhalaman.
- Fungsi nyata setiap tombol dan interaksi.

Jika browser automation, screenshot testing, atau visual inspection tersedia, gunakan untuk memeriksa hasil render dan memperbaiki masalah yang ditemukan.

**Acceptance rule:** halaman tidak dianggap selesai hanya karena berhasil dirender. Halaman harus memenuhi kebutuhan fungsional, konsistensi design system, responsive behavior, accessibility, dan hasil pemeriksaan visual.

**Ketentuan final:** UI UX Pro Max adalah skill wajib dan harus digunakan secara aktif dalam seluruh pekerjaan UI/UX ORBITA. Spesifikasi produk dan arsitektur dalam dokumen ini tetap menjadi acuan kebutuhan; UI UX Pro Max menjadi acuan proses dan kualitas desain.

# 4. Technology Stack dan Engineering Standards

## 4.1 Frontend

-   Next.js App Router.
-   React.
-   TypeScript strict.
-   Tailwind CSS.
-   shadcn/ui dan Radix UI.
-   Lucide icons.
-   MapLibre GL JS.
-   TanStack Query untuk server state.
-   Zustand untuk client state yang benar-benar diperlukan.
-   Zod untuk validasi frontend.
-   React Hook Form untuk form.
-   Vitest dan React Testing Library.
-   Playwright untuk end-to-end test.

## 4.2 Backend

-   Python.
-   FastAPI.
-   Pydantic.
-   SQLAlchemy 2.
-   Alembic.
-   HTTPX untuk HTTP client.
-   Pytest dan HTTPX test client.
-   Ruff untuk lint/format.
-   Pyright atau mypy untuk type checking.

## 4.3 Geospatial

-   PostgreSQL + PostGIS.
-   GDAL.
-   Rasterio.
-   NumPy.
-   Shapely.
-   PyProj.
-   GeoJSON.
-   STAC.
-   Cloud Optimized GeoTIFF (COG).
-   TiTiler untuk tile rendering bila sesuai.

## 4.4 Infrastructure

-   Redis.
-   Celery.
-   MinIO atau S3-compatible object storage.
-   Docker dan Docker Compose.
-   Nginx atau reverse proxy setara.
-   GitHub Actions untuk CI.

## 4.5 Standards

-   Conventional Commits.
-   ESLint dan Prettier.
-   Ruff.
-   Strict typing.
-   Environment-based configuration.
-   Alembic migrations.
-   API versioning `/api/v1`.
-   Structured logging.
-   Unit, integration, dan E2E tests.
-   Dependency lockfiles.
-   Secret scanning dan vulnerability checks.

Gunakan versi stabil dan kompatibel. Verifikasi kompatibilitas Python,
GDAL, Rasterio, PostGIS, dan image Docker sebelum mengunci versi. Jangan
mengasumsikan versi terbaru selalu kompatibel.

------------------------------------------------------------------------

# 5. Repository dan Folder Structure

``` text
orbita/
├── apps/
│   ├── web/
│   │   ├── public/
│   │   ├── src/
│   │   │   ├── app/
│   │   │   │   ├── (public)/
│   │   │   │   ├── (auth)/
│   │   │   │   ├── (workspace)/app/
│   │   │   │   └── (admin)/admin/
│   │   │   ├── components/
│   │   │   │   ├── ui/
│   │   │   │   ├── shared/
│   │   │   │   ├── navigation/
│   │   │   │   └── feedback/
│   │   │   ├── features/
│   │   │   │   ├── landing/
│   │   │   │   ├── auth/
│   │   │   │   ├── dashboard/
│   │   │   │   ├── explorer/
│   │   │   │   ├── catalog/
│   │   │   │   ├── scenes/
│   │   │   │   ├── raster-analysis/
│   │   │   │   ├── downloads/
│   │   │   │   ├── workspace/
│   │   │   │   └── admin/
│   │   │   ├── lib/
│   │   │   ├── hooks/
│   │   │   ├── stores/
│   │   │   ├── providers/
│   │   │   ├── types/
│   │   │   └── config/
│   │   └── tests/
│   │
│   └── api/
│       ├── app/
│       │   ├── main.py
│       │   ├── core/
│       │   ├── api/v1/
│       │   ├── domains/
│       │   │   ├── identity/
│       │   │   ├── catalog/
│       │   │   ├── providers/
│       │   │   ├── explorer/
│       │   │   ├── geospatial/
│       │   │   ├── raster_analysis/
│       │   │   ├── downloads/
│       │   │   ├── workspace/
│       │   │   └── administration/
│       │   ├── integrations/
│       │   │   ├── satellite/
│       │   │   │   ├── copernicus/
│       │   │   │   ├── planetary_computer/
│       │   │   │   ├── earth_search/
│       │   │   │   ├── usgs/
│       │   │   │   ├── nasa_cmr/
│       │   │   │   ├── asf/
│       │   │   │   └── nasa_gibs/
│       │   │   ├── commercial/
│       │   │   │   ├── airbus/
│       │   │   │   └── dinamis/
│       │   │   └── aerial/
│       │   │       └── openaerialmap/
│       │   ├── infrastructure/
│       │   └── workers/
│       ├── migrations/
│       └── tests/
│
├── packages/
│   ├── shared-types/
│   ├── api-client/
│   └── config/
├── infrastructure/
│   ├── docker/
│   ├── nginx/
│   ├── postgres/
│   ├── redis/
│   └── minio/
├── docs/
├── scripts/
├── .github/workflows/
├── docker-compose.yml
├── .env.example
├── README.md
└── package.json
```

### Struktur internal domain backend

Gunakan pemisahan pragmatis: - `domain/`: entities, enums, exceptions,
repository interfaces. - `application/`: use cases, services, DTOs. -
`infrastructure/`: repository implementation, provider/storage/queue
integration. - `presentation/`: router, request/response schemas,
dependencies.

Jangan membuat lapisan abstraksi yang tidak memiliki kebutuhan nyata.
Gunakan modular monolith terlebih dahulu.

------------------------------------------------------------------------

# 6. Provider Integration Specification

## 6.1 Daftar provider

  -----------------------------------------------------------------------
  No.               Provider          Fungsi utama      Catatan
  ----------------- ----------------- ----------------- -----------------
  1                 Copernicus Data   Sentinel catalog, Beberapa layanan
                    Space Ecosystem   data access,      memerlukan
                                      processing        autentikasi

  2                 Microsoft         STAC catalog dan  Akses aset dapat
                    Planetary         cloud-hosted      memakai SAS/token
                    Computer          geospatial data   dan kebijakan
                                                        layanan

  3                 Earth Search /    STAC catalog      Periksa
                    Element 84                          collection dan
                                                        asset
                                                        availability

  4                 USGS M2M          Landsat dan       Memerlukan
                                      dataset USGS      akun/token untuk
                                                        operasi tertentu

  5                 NASA CMR          Katalog misi dan  Akses aset
                                      dataset NASA      tertentu
                                                        memerlukan
                                                        Earthdata Login

  6                 Alaska Satellite  SAR dan dataset   Beberapa download
                    Facility (ASF)    terkait           memerlukan
                                                        autentikasi

  7                 NASA GIBS         Visualization     Utamanya
                                      tiles             visualisasi,
                                                        bukan unduhan
                                                        produk asli

  8                 Airbus OneAtlas   Citra komersial   Lisensi,
                                      Airbus            entitlement, dan
                                                        biaya berlaku

  9                 DINAMIS           Akses dataset     Eligibility dan
                                      penginderaan jauh lisensi
                                      tertentu          bergantung
                                                        layanan

  10                OpenAerialMap     Katalog citra     Platform dan
                                      drone/aerial      lisensi harus
                                                        diperiksa per
                                                        item
  -----------------------------------------------------------------------

## 6.2 Endpoint referensi resmi

Endpoint berikut adalah titik awal integrasi; verifikasi dokumentasi
terbaru sebelum implementasi.

### Copernicus Data Space

-   STAC: `https://stac.dataspace.copernicus.eu/v1/`
-   OData: `https://catalogue.dataspace.copernicus.eu/odata/v1/`
-   Process API: `https://sh.dataspace.copernicus.eu/process/v1`
-   Docs: https://documentation.dataspace.copernicus.eu/APIs.html

### Microsoft Planetary Computer

-   STAC: `https://planetarycomputer.microsoft.com/api/stac/v1/`
-   Docs: https://planetarycomputer.microsoft.com/docs/

### Earth Search

-   STAC: `https://earth-search.aws.element84.com/v1/`
-   Docs: https://element84.com/earth-search/

### USGS M2M

-   API: `https://m2m.cr.usgs.gov/api/api/json/stable/`
-   Docs: https://m2m.cr.usgs.gov/api/docs/reference/

### NASA CMR

-   Search: `https://cmr.earthdata.nasa.gov/search/`
-   STAC: `https://cmr.earthdata.nasa.gov/stac/`
-   Docs:
    https://cmr.earthdata.nasa.gov/search/site/docs/search/api.html

### Alaska Satellite Facility

-   Search: `https://api.daac.asf.alaska.edu/services/search/param`
-   Docs: https://docs.asf.alaska.edu/

### NASA GIBS

-   WMTS: `https://gibs.earthdata.nasa.gov/wmts/`
-   Docs: https://nasa-gibs.github.io/gibs-api-docs/

### Airbus OneAtlas

-   API portal: https://api.oneatlas.airbus.com/
-   Docs: https://api.oneatlas.airbus.com/getting-started/apis-overview/

### DINAMIS

-   Catalog: https://dinamis.data-terra.org/en/catalogue-2/
-   Geodes tools: https://geodes-tools.cnes.fr/

### OpenAerialMap

-   API docs: https://docs.openaerialmap.org/api/api/
-   Browser guide: https://docs.openaerialmap.org/browser/user-guide/
-   Imagery data: https://docs.openaerialmap.org/ecosystem/imagery-data/
-   Current HOTOSM imagery docs:
    https://docs.imagery.hotosm.org/usage/using-imagery/
-   Current STAC search endpoint documented by HOTOSM:
    `https://api.imagery.hotosm.org/stac/search`
-   Global mosaic tiles documented by HOTOSM:
    `https://global.imagery.hotosm.org/{z}/{x}/{y}.png`

Do not use deprecated OpenAerialMap tile endpoints. Check current
documentation and individual item assets. OAM is a catalog of aerial
imagery; not every item is necessarily captured by a drone. Determine
platform from metadata. Aerial imagery license is item-specific.

## 6.3 Provider adapter contract

Setiap provider adapter minimal menyediakan operasi yang didukung oleh
provider tersebut: - `health_check()` - `search_items(search_request)` -
`get_item(item_id)` - `get_assets(item_id)` - `get_preview(item_id)`
jika tersedia - `get_download_access(item_id, asset_key)` jika
tersedia - `get_capabilities()` untuk mendeklarasikan dukungan

Tidak semua adapter wajib mengimplementasikan seluruh operasi. Gunakan
capability flags dan respons `unsupported` yang eksplisit.

## 6.4 Unified scene model

Normalisasikan data ke model internal, tetapi simpan metadata asli
provider.

Field minimum: - `id` - `provider_id` - `provider_item_id` -
`collection_id` - `mission_id` - `sensor_id` - `platform_type` -
`datetime` - `geometry` - `bbox` - `gsd` - `cloud_cover` -
`processing_level` - `assets` - `license` - `source_metadata` -
`created_at` - `updated_at`

Gunakan ID internal stabil dan simpan identifier eksternal provider.
Hindari menganggap ID item STAC selalu unik secara global tanpa
namespace provider/collection.

## 6.5 Provider failure isolation

-   Timeout per provider.
-   Retry terbatas dengan exponential backoff dan jitter.
-   Circuit breaker atau mekanisme isolasi kegagalan.
-   Partial results jika satu provider gagal.
-   Error terstruktur per provider.
-   Jangan menyimpan response error sebagai scene.
-   Cache sesuai ketentuan provider.
-   Hormati rate limits dan terms of service.

------------------------------------------------------------------------

# 7. Satellite, Mission, Sensor, dan Collection Catalog

## 7.1 Prinsip katalog

Pisahkan entitas berikut: - **Mission/platform:** nama misi atau
platform pengamatan. - **Satellite:** unit satelit jika memang dapat
diidentifikasi. - **Sensor/instrument:** instrumen penghasil data. -
**Collection:** kumpulan produk/data dalam katalog. - **Scene/item:**
satu rekaman akuisisi atau produk. - **Provider:** sumber API tempat
item ditemukan.

Satu misi atau scene dapat ditemukan melalui beberapa provider. Jangan
membuat duplikasi satelit hanya karena sumbernya berbeda.

## 7.2 Daftar target misi berdasarkan provider

Daftar ini adalah kandidat integrasi, bukan jaminan seluruh arsip
tersedia melalui semua provider. Status ketersediaan harus diverifikasi
melalui API dan koleksi aktual.

### Copernicus Data Space

-   Sentinel-1A, Sentinel-1B, Sentinel-1C, dan misi Sentinel-1 lain yang
    didukung katalog.
-   Sentinel-2A, Sentinel-2B, Sentinel-2C.
-   Sentinel-3A, Sentinel-3B, dan misi lanjutan yang tersedia.
-   Sentinel-5P.

### Microsoft Planetary Computer

Koleksi dapat mencakup: - Sentinel-1. - Sentinel-2. - Landsat Collection
2. - MODIS. - ASTER dan dataset elevasi/lingkungan tertentu. - Dataset
lain yang terdaftar pada katalog aktif.

### Earth Search

Koleksi dapat mencakup: - Sentinel-2. - Landsat Collection 2. -
Sentinel-1 atau koleksi terkait jika tersedia pada katalog aktif. -
Dataset lain sesuai collection catalog saat implementasi.

### USGS M2M

-   Landsat 1--5 (arsip yang tersedia).
-   Landsat 7.
-   Landsat 8.
-   Landsat 9.
-   Dataset USGS lain sesuai entitlement dan katalog.

Catatan: Landsat 6 gagal mencapai orbit dan tidak menghasilkan arsip
operasional.

### NASA CMR / NASA GIBS

Kandidat misi/instrumen yang relevan: - Terra: MODIS, ASTER, MISR,
MOPITT. - Aqua: MODIS, AIRS. - Suomi NPP: VIIRS. - NOAA-20: VIIRS. -
NOAA-21: VIIRS. - Aura: instrumen atmosfer. - ICESat dan ICESat-2. -
GEDI (instrumen pada ISS). - OCO-2 dan OCO-3. - ECOSTRESS (instrumen
pada ISS). - Misi oceanographic dan altimetry NASA yang tersedia di
koleksi aktif.

GIBS adalah layanan visualisasi layer dari berbagai misi, bukan misi
satelit itu sendiri.

### Alaska Satellite Facility

Kandidat dataset/misi: - Sentinel-1. - ALOS PALSAR. - ALOS-2 PALSAR-2. -
ALOS-4 jika produk tersedia pada layanan yang didukung. - RADARSAT-1 dan
RADARSAT-2 sesuai dataset. - ERS-1 dan ERS-2 sesuai arsip. - JERS-1. -
Seasat. - NISAR sesuai ketersediaan produk dan integrasi.

### Airbus OneAtlas

Kandidat produk/misi: - SPOT 6. - SPOT 7. - Pléiades 1A. - Pléiades
1B. - Pléiades Neo. - TerraSAR-X. - TanDEM-X. - PAZ. - Produk Airbus
lain sesuai katalog dan entitlement akun.

### DINAMIS

Kandidat produk: - SPOT 6/7. - SPOT World Heritage. - Dataset
aerial/space imagery lain sesuai katalog, program, eligibility, dan
lisensi yang berlaku.

### OpenAerialMap

OpenAerialMap bukan satelit. Data dapat berasal dari: - UAV/drone. -
Aircraft/pesawat. - Sumber aerial imagery lain sesuai metadata item.

Jangan menandai seluruh item OpenAerialMap sebagai UAV secara otomatis.

## 7.3 Data tambahan yang belum termasuk integrasi awal

Himawari, GOES, Meteosat, PlanetScope, SkySat, WorldView, KOMPSAT,
PRISMA, EnMAP, dan misi lainnya dapat dipertimbangkan sebagai integrasi
lanjutan hanya setelah sumber API, akses, lisensi, serta koleksi aktual
diverifikasi. Jangan memasukkannya ke katalog aktif hanya karena namanya
dikenal.

## 7.4 Filter katalog

-   Provider.
-   Mission/satellite.
-   Sensor/instrument.
-   Platform type: satellite, UAV, aircraft, unknown.
-   Data family: optical, SAR, hyperspectral, thermal, atmospheric,
    oceanographic, elevation, aerial.
-   Date range.
-   AOI/bbox.
-   GSD/spatial resolution.
-   Cloud cover.
-   Collection.
-   Processing level.
-   License/access type.

------------------------------------------------------------------------

# 8. Map Explorer Specification

## 8.1 Teknologi peta

-   MapLibre GL JS.
-   Basemap provider yang lisensinya sesuai.
-   GeoJSON untuk AOI dan footprint.
-   STAC geometry untuk footprint scene.
-   COG/tile service untuk raster visualization.
-   TiTiler bila diperlukan.

## 8.2 AOI tools

-   Draw rectangle.
-   Draw polygon.
-   Input coordinates.
-   Upload GeoJSON.
-   Edit geometry.
-   Clear AOI.
-   Save AOI ke workspace.
-   Validate geometry.
-   Reproject ke CRS yang dibutuhkan.

Validasi: - Geometry valid. - Polygon tidak kosong. - Batas jumlah
vertex. - Luas AOI tidak melebihi batas kebijakan. - Coordinate
reference system diketahui. - Cegah geometry terlalu besar atau
kompleks.

## 8.3 Map layers

-   Basemap.
-   Satellite footprints.
-   Selected scene footprint.
-   Preview imagery.
-   AOI polygon.
-   Analysis output.
-   User layers.

## 8.4 Explorer search flow

1.  Pengguna menentukan AOI atau lokasi.
2.  Pengguna menentukan rentang tanggal.
3.  Pengguna memilih filter.
4.  Frontend mengirim query ke backend.
5.  Backend menerjemahkan query ke provider.
6.  Provider adapter mencari item.
7.  Backend menormalisasi hasil.
8.  Hasil digabungkan, dideduplikasi secara hati-hati, dan dipaginasi.
9.  Peta menampilkan footprint.
10. Pengguna membuka detail scene.

Jangan menggabungkan hasil provider dengan deduplikasi berdasarkan nama
saja. Gunakan provider ID, collection ID, item ID, acquisition time, dan
metadata lain yang relevan.

------------------------------------------------------------------------

# 9. Raster Visualization Specification

## 9.1 Asset types

Bedakan: - Original scientific product. - Original multispectral
raster. - COG. - Rendered preview. - XYZ/WMTS tile. - Thumbnail. -
Derived raster.

Preview PNG/JPEG tidak boleh dianggap sebagai original multispectral
data.

## 9.2 Visualization features

-   True color.
-   False color.
-   Band selection.
-   RGB composite.
-   Min/max stretch.
-   Percentile stretch.
-   Gamma/contrast.
-   Opacity.
-   Layer ordering.
-   Histogram.
-   Legend.
-   Pixel inspection jika didukung.
-   Swipe comparison.

## 9.3 Contoh band combination

### Sentinel-2

  Komposit                 RGB
  ------------------------ --------------
  True Color               B4, B3, B2
  False Color Vegetation   B8, B4, B3
  Agriculture              B11, B8, B2
  Urban                    B12, B11, B4

### Landsat 8/9

  Komposit                 RGB
  ------------------------ ------------
  True Color               B4, B3, B2
  False Color Vegetation   B5, B4, B3
  Agriculture              B6, B5, B2
  Urban                    B7, B6, B4

Pastikan band mapping sesuai sensor dan produk. Jangan menggunakan
preset Sentinel-2 untuk Landsat tanpa mapping yang benar.

------------------------------------------------------------------------

# 10. Remote Sensing Processing Specification

## 10.1 Processing engine

Gunakan Python dengan GDAL, Rasterio, NumPy, Shapely, dan PyProj.
Pekerjaan berat harus berjalan di worker, bukan request HTTP yang
menahan koneksi.

## 10.2 Indeks dan analisis

  ---------------------------------------------------------------------------------------------
  Analisis                Rumus umum                                    Catatan
  ----------------------- --------------------------------------------- -----------------------
  NDVI                    `(NIR - Red) / (NIR + Red)`                   Memerlukan NIR dan Red

  NDWI McFeeters          `(Green - NIR) / (Green + NIR)`               Definisi NDWI harus
                                                                        dicantumkan

  MNDWI                   `(Green - SWIR) / (Green + SWIR)`             Memerlukan SWIR

  NDBI                    `(SWIR - NIR) / (SWIR + NIR)`                 Memerlukan SWIR dan NIR

  SAVI                    `((NIR - Red) / (NIR + Red + L)) * (1 + L)`   Parameter L perlu
                                                                        ditentukan

  NDMI                    `(NIR - SWIR) / (NIR + SWIR)`                 Memerlukan band yang
                                                                        sesuai

  LST                     Sensor-specific retrieval                     Bukan sekadar indeks
                                                                        rasio sederhana
  ---------------------------------------------------------------------------------------------

Catatan: - Formula dapat memiliki variasi ilmiah; dokumentasikan
definisi yang digunakan. - Validasi band, scale factor, offset, nodata,
QA mask, dan satuan. - Jangan menjalankan analisis jika band tidak
tersedia. - Jangan menyamakan surface reflectance dengan
top-of-atmosphere reflectance. - Mask cloud/shadow jika produk dan QA
band mendukung. - Tangani pembagian nol dan nodata. - Simpan metadata
parameter proses.

## 10.3 Processing operations

-   AOI clipping.
-   Reprojection.
-   Resampling.
-   Band stacking.
-   RGB rendering.
-   Index calculation.
-   Raster statistics.
-   Zonal statistics.
-   Change detection.
-   Export GeoTIFF/COG.
-   Export PNG/JPEG.
-   Optional report generation.

## 10.4 Processing result metadata

Simpan: - Input scene IDs. - Input assets. - AOI geometry/version. -
Algorithm. - Formula/version. - Band mapping. - Parameters. - CRS. -
Resolution. - Nodata. - Output asset. - Processing time. - Software
versions. - User ID. - Created timestamp.

------------------------------------------------------------------------

# 11. Download Manager Specification

## 11.1 Jenis download

A. Original provider product.\
B. Full-scene raster jika tersedia dan diizinkan.\
C. AOI-clipped GeoTIFF.\
D. Rendered PNG/JPEG.\
E. Processed raster/result.

Jangan menjanjikan semua format tersedia untuk setiap scene.

## 11.2 Job lifecycle

``` text
requested
   -> validating
   -> queued
   -> downloading
   -> processing
   -> uploading
   -> completed

Alternative terminal states:
failed
cancelled
expired
```

## 11.3 Workflow

1.  User memilih scene, asset, output type, dan AOI.
2.  Backend memvalidasi user, entitlement, lisensi, kuota, dan ukuran.
3.  Job dan event dicatat ke PostgreSQL.
4.  Task dikirim ke Redis/Celery.
5.  Worker mengambil asset dari provider.
6.  Worker melakukan processing jika diminta.
7.  Output disimpan ke private object storage.
8.  Database diperbarui.
9.  User mendapatkan status dan signed URL.
10. File dihapus sesuai retention policy.

## 11.4 Database entities

-   `download_jobs`
-   `download_assets`
-   `download_events`
-   `download_quotas`

Field penting job: - id, user_id, scene_id. - provider_id, asset_key. -
output_type, output_format. - aoi_geometry, target_crs,
target_resolution. - status, progress. - error_code, error_message. -
file_size, storage_key. - created_at, started_at, completed_at,
expires_at.

## 11.5 Storage

-   Private bucket.
-   Object key contoh: `downloads/{user_id}/{download_id}/output.tif`.
-   Signed URL dengan expiry yang dapat dikonfigurasi.
-   Retention policy yang dapat dikonfigurasi.
-   Jangan expose bucket credentials.
-   Verifikasi ownership sebelum memberikan URL.

## 11.6 Queue separation

Queue yang disarankan: - `downloads` - `processing` - `uploads` -
`cleanup`

Implementasikan retry terbatas, timeout, cancellation yang aman, dan
idempotency. Hindari duplikasi job saat client mengulang request;
gunakan idempotency key jika sesuai.

------------------------------------------------------------------------

# 12. Database Specification

## 12.1 Database

-   PostgreSQL.
-   PostGIS extension.
-   SQLAlchemy 2.
-   Alembic migrations.
-   UUID untuk identifier internal.
-   UTC untuk penyimpanan timestamp.
-   Index pada kolom pencarian dan geometri.

## 12.2 Core tables

### Identity

-   `users`
-   `roles`
-   `user_roles` bila many-to-many
-   `sessions` atau token/session store sesuai strategi auth
-   `password_reset_tokens` jika password login digunakan

### Catalog

-   `providers`
-   `provider_credentials` atau secret reference
-   `missions`
-   `satellites` jika unit satelit dibedakan dari mission
-   `sensors`
-   `collections`
-   `scenes`
-   `scene_assets`
-   `scene_footprints`

### Workspace

-   `projects`
-   `saved_aois`
-   `saved_scenes`
-   `project_layers`

### Processing

-   `analysis_jobs`
-   `analysis_inputs`
-   `analysis_results`
-   `processing_events`

### Downloads

-   `download_jobs`
-   `download_assets`
-   `download_events`
-   `download_quotas`

### Administration

-   `system_logs`
-   `audit_logs`
-   `provider_health_checks`
-   `usage_metrics`

## 12.3 Relationships

``` text
providers 1---N collections
collections 1---N scenes
missions 1---N scenes
sensors 1---N scenes
scenes 1---N scene_assets
scenes 1---1/N scene_footprints

users 1---N projects
users 1---N saved_aois
users 1---N analysis_jobs
users 1---N download_jobs

projects 1---N saved_aois
projects 1---N saved_scenes
analysis_jobs 1---N analysis_results
download_jobs 1---N download_assets
download_jobs 1---N download_events
```

## 12.4 Spatial data

-   Simpan geometry dengan SRID yang jelas.
-   Gunakan PostGIS geometry/geography sesuai operasi.
-   Buat GiST index pada geometry.
-   Validasi geometry sebelum penyimpanan.
-   Simpan bbox untuk query cepat bila relevan.
-   Tetapkan strategi antimeridian untuk AOI global.
-   Jangan menyimpan raster besar sebagai bytea di tabel utama; gunakan
    object storage/COG.

## 12.5 Data integrity

-   Unique constraint pada provider + collection + external item ID.
-   Foreign key.
-   Check constraints untuk status dan nilai yang valid.
-   Soft delete hanya jika diperlukan.
-   Audit perubahan entitas sensitif.
-   Migrations harus dapat direview dan diuji.

------------------------------------------------------------------------

# 13. Internal API Specification

Base path: `/api/v1`

## 13.1 Authentication

-   `POST /auth/register`
-   `POST /auth/login`
-   `POST /auth/logout`
-   `POST /auth/refresh`
-   `GET /auth/me`

## 13.2 Providers and catalog

-   `GET /providers`
-   `GET /providers/{provider_id}`
-   `GET /providers/{provider_id}/health`
-   `GET /missions`
-   `GET /satellites`
-   `GET /sensors`
-   `GET /collections`
-   `POST /scenes/search`
-   `GET /scenes/{scene_id}`
-   `GET /scenes/{scene_id}/assets`

## 13.3 Explorer and AOI

-   `POST /aois`
-   `GET /aois`
-   `GET /aois/{aoi_id}`
-   `PATCH /aois/{aoi_id}`
-   `DELETE /aois/{aoi_id}`
-   `POST /explorer/search`

## 13.4 Visualization

-   `POST /visualization/render`
-   `GET /visualization/scenes/{scene_id}/metadata`
-   `GET /visualization/layers`

Jika tile endpoint disediakan oleh TiTiler, batasi akses dan validasi
sumber raster. Jangan menjadikan endpoint arbitrary URL sebagai proxy
terbuka.

## 13.5 Analysis

-   `POST /analysis/ndvi`
-   `POST /analysis/ndwi`
-   `POST /analysis/mndwi`
-   `POST /analysis/ndbi`
-   `POST /analysis/change-detection`
-   `GET /analysis/jobs`
-   `GET /analysis/jobs/{job_id}`
-   `POST /analysis/jobs/{job_id}/cancel`

## 13.6 Downloads

-   `POST /downloads`
-   `GET /downloads`
-   `GET /downloads/{download_id}`
-   `GET /downloads/{download_id}/events`
-   `POST /downloads/{download_id}/cancel`
-   `POST /downloads/{download_id}/retry`
-   `GET /downloads/{download_id}/file`
-   `DELETE /downloads/{download_id}`

## 13.7 Workspace

-   `GET /workspace/projects`
-   `POST /workspace/projects`
-   `GET /workspace/projects/{project_id}`
-   `PATCH /workspace/projects/{project_id}`
-   `DELETE /workspace/projects/{project_id}`

## 13.8 Admin

-   `GET /admin/overview`
-   `GET /admin/users`
-   `PATCH /admin/users/{user_id}`
-   `GET /admin/providers`
-   `PATCH /admin/providers/{provider_id}`
-   `GET /admin/downloads`
-   `GET /admin/storage`
-   `GET /admin/usage`
-   `GET /admin/logs`

Endpoint di atas adalah rancangan kontrak. Tentukan request/response
schema, pagination, error model, permission, dan acceptance test sebelum
dianggap final.

## 13.9 API conventions

-   JSON request/response.
-   UTC ISO 8601 timestamps.
-   Pagination konsisten.
-   Error response memiliki `code`, `message`, `details`, dan
    `request_id`.
-   Validasi Pydantic.
-   OpenAPI docs.
-   Rate limiting.
-   Idempotency untuk operasi job creation bila sesuai.
-   Jangan mengirim provider credentials ke client.

------------------------------------------------------------------------

# 14. Security Specification

## 14.1 Authentication and authorization

-   Gunakan strategi auth yang aman dan terdokumentasi.
-   Hash password dengan algoritma password hashing modern.
-   Gunakan secure, HttpOnly, SameSite cookies jika memakai cookie
    session.
-   Lindungi CSRF sesuai pola autentikasi.
-   Terapkan RBAC di backend.
-   Validasi ownership untuk setiap resource pengguna.
-   Admin endpoints harus memerlukan role dan permission khusus.

## 14.2 Secrets

-   Simpan secret di environment/secret manager.
-   `.env` tidak boleh masuk version control.
-   Sediakan `.env.example` tanpa secret nyata.
-   Mask token pada logs.
-   Rotasi credentials.
-   Batasi akses provider credentials hanya pada backend/worker terkait.

## 14.3 API and network security

-   HTTPS pada production.
-   CORS allowlist.
-   Rate limiting per user/IP/provider.
-   Request size limits.
-   Timeout dan response size limits.
-   SSRF protection untuk URL eksternal.
-   Allowlist host provider jika worker mengambil URL eksternal.
-   Validasi redirect dan DNS resolution bila relevan.
-   Jangan membuka arbitrary raster URL dari user ke TiTiler/proxy.

## 14.4 File security

-   Validasi tipe file berdasarkan konten, bukan ekstensi saja.
-   Batasi ukuran dan jumlah file upload.
-   Validasi GeoJSON dan geometry.
-   Isolasi temporary files.
-   Private object storage.
-   Signed URL dengan expiry.
-   Scan file bila sesuai risiko deployment.
-   Hapus temporary files setelah job selesai/gagal.

## 14.5 Privacy and audit

-   Kumpulkan data pengguna seminimal mungkin.
-   Jangan mencatat password, token, atau data rahasia.
-   Audit tindakan admin dan perubahan hak akses.
-   Tentukan retention policy.
-   Sediakan penghapusan akun/data sesuai kebijakan platform.

------------------------------------------------------------------------

# 15. Testing Strategy

## 15.1 Frontend

-   Unit test utility dan hooks.
-   Component test untuk form, filter, dan status.
-   Accessibility checks.
-   E2E untuk login, search, scene details, AOI, analysis, download.

## 15.2 Backend

-   Unit test domain services.
-   API integration test.
-   Provider adapter contract tests.
-   Database migration tests.
-   Authorization tests.
-   Queue/worker tests.
-   Raster processing tests menggunakan fixture kecil.

## 15.3 Provider testing

-   Gunakan mock HTTP responses untuk unit tests.
-   Buat optional live smoke tests yang tidak berjalan pada setiap CI.
-   Jangan mengandalkan provider eksternal untuk semua test.
-   Simpan fixture metadata yang sudah disanitasi.
-   Test partial failure, timeout, rate limit, malformed response, dan
    empty result.

## 15.4 Geospatial tests

-   CRS correctness.
-   Geometry validity.
-   AOI clipping correctness.
-   Nodata handling.
-   Pixel dimensions.
-   Band mapping.
-   Index calculation.
-   Raster bounds.
-   Output metadata.
-   Antimeridian edge cases bila mendukung AOI global.

## 15.5 Release gates

Sebelum merge: - Lint lulus. - Type check lulus. - Unit test lulus. -
Integration test lulus. - Build lulus. - Migration tervalidasi. - Tidak
ada secret scan finding kritis. - Dokumentasi diperbarui.

------------------------------------------------------------------------

# 16. Deployment and Infrastructure

## 16.1 Local development services

Docker Compose minimal: - `web` - `api` - `worker` - `scheduler` bila
diperlukan - `postgres` - `redis` - `minio` - `nginx` opsional untuk
local reverse proxy

## 16.2 Environment variables

Contoh nama variabel:

``` env
APP_ENV=development
WEB_URL=http://localhost:3000
API_URL=http://localhost:8000
DATABASE_URL=
REDIS_URL=
OBJECT_STORAGE_ENDPOINT=
OBJECT_STORAGE_BUCKET=
OBJECT_STORAGE_ACCESS_KEY=
OBJECT_STORAGE_SECRET_KEY=
JWT_SECRET=
COPERNICUS_CLIENT_ID=
COPERNICUS_CLIENT_SECRET=
USGS_USERNAME=
USGS_TOKEN=
NASA_EARTHDATA_USERNAME=
NASA_EARTHDATA_PASSWORD=
AIRBUS_API_KEY=
```

Daftar di atas hanya contoh nama konfigurasi. Jangan mengisi kredensial
asli dalam repository. Gunakan secret manager untuk production dan
hindari menyimpan password provider jika OAuth/token flow yang lebih
aman tersedia.

## 16.3 Environments

-   Development.
-   Testing.
-   Staging.
-   Production.

## 16.4 Production considerations

-   TLS.
-   Database backup dan restore test.
-   Object storage lifecycle policy.
-   Worker autoscaling sesuai kebutuhan.
-   Health checks.
-   Metrics dan alerting.
-   Centralized logs.
-   Database migration process.
-   Rollback plan.
-   Resource limits.
-   Disaster recovery plan.

------------------------------------------------------------------------

# 17. Observability and Operations

## 17.1 Provider health

Catat: - Last successful check. - Latency. - Error rate. -
Authentication status. - Rate-limit response. - Supported
capabilities. - Last successful search. - Status: healthy, degraded,
unavailable, disabled, unknown.

Status harus berdasarkan hasil pemeriksaan aktual, bukan status
hardcoded.

## 17.2 Job observability

Catat: - Job ID. - User ID. - Queue. - Task name. - Start/end time. -
Retry count. - Progress. - Error code. - Correlation ID.

## 17.3 Metrics

-   API request rate.
-   API latency.
-   Error rate.
-   Provider latency/error rate.
-   Queue length.
-   Worker utilization.
-   Storage used.
-   Download volume.
-   Processing duration.
-   Database connection health.

Jangan memasukkan data sensitif atau token ke metric labels/logs.

------------------------------------------------------------------------

# 18. Development Roadmap dan Milestones

## Phase 0 --- Repository audit and planning

-   Periksa repository.
-   Identifikasi framework dan konfigurasi yang sudah ada.
-   Buat implementation plan.
-   Catat keputusan arsitektur.
-   Tentukan versi dependency kompatibel.

**Exit criteria:** struktur dan rencana implementasi disetujui.

## Phase 1 --- Foundation

-   Setup monorepo.
-   Setup Next.js.
-   Setup FastAPI.
-   Setup PostgreSQL/PostGIS.
-   Setup Docker Compose.
-   Setup lint, format, type checking, test.
-   Implementasi design tokens dan shared components.
-   Public landing page.
-   Authentication dasar.

**Exit criteria:** aplikasi web dan API dapat dijalankan lokal,
test/build lulus.

## Phase 2 --- Catalog foundation

-   Database provider, mission, sensor, collection, scene.
-   Unified metadata model.
-   Provider adapter interface.
-   Integrasi awal Copernicus.
-   Integrasi awal Planetary Computer atau Earth Search.
-   Integrasi Landsat melalui sumber yang terverifikasi.
-   Provider health check.

**Exit criteria:** pencarian menghasilkan scene nyata dengan sumber dan
metadata yang dapat ditelusuri.

## Phase 3 --- Explorer

-   MapLibre.
-   AOI drawing.
-   GeoJSON upload.
-   Scene footprint.
-   Search filters.
-   Results list.
-   Scene details.
-   Partial provider failure handling.

**Exit criteria:** user dapat mencari dan memeriksa scene pada peta.

## Phase 4 --- Visualization

-   COG/tile support.
-   Preview.
-   RGB/false color.
-   Band mapping.
-   Layer management.
-   Legend dan histogram dasar.

**Exit criteria:** citra yang didukung dapat divisualisasikan tanpa
mengunduh seluruh raster ke browser.

## Phase 5 --- Processing

-   Background worker.
-   AOI clipping.
-   NDVI dan NDWI.
-   Raster statistics.
-   Output metadata.
-   Result preview.

**Exit criteria:** satu alur analisis raster dapat berjalan dan
menghasilkan output tervalidasi.

## Phase 6 --- Download manager

-   Job lifecycle.
-   Queue.
-   Original asset download bila diizinkan.
-   AOI clipping.
-   Object storage.
-   Signed URL.
-   History, retry, cancel, expiry.

**Exit criteria:** download job end-to-end berhasil dan aman.

## Phase 7 --- Workspace and admin

-   Projects.
-   Saved AOI.
-   Saved scenes.
-   User management.
-   Provider dashboard.
-   Download monitoring.
-   Storage usage.
-   Audit logs.

**Exit criteria:** admin dan user dapat menggunakan area masing-masing
dengan RBAC.

## Phase 8 --- Additional providers and hardening

-   ASF.
-   NASA CMR/GIBS.
-   OpenAerialMap.
-   DINAMIS.
-   Airbus OneAtlas.
-   Additional collections.
-   Performance optimization.
-   Security review.
-   Staging and production deployment.

**Exit criteria:** integrasi tambahan telah diuji, dokumentasi lengkap,
dan deployment siap.

------------------------------------------------------------------------

# 19. Prioritas Implementasi

Gunakan urutan prioritas ini untuk menghindari pengembangan fitur yang
belum memiliki fondasi.

  Prioritas   Modul                                  Alasan
  ----------- -------------------------------------- ----------------------------
  P0          Repository, Docker, database, auth     Fondasi
  P0          Provider adapter dan unified catalog   Inti integrasi
  P0          Scene search dan metadata              Nilai utama produk
  P0          Map explorer dan AOI                   Interaksi geospasial
  P1          Preview dan visualization              Memudahkan pemilihan citra
  P1          Download manager                       Akses data
  P1          AOI clipping                           Alur kerja praktis
  P1          NDVI/NDWI                              Analisis dasar
  P2          Projects dan workspace                 Produktivitas
  P2          Admin analytics                        Operasional
  P2          Provider komersial                     Perlu entitlement
  P3          Analisis lanjutan dan automation       Pengembangan lanjutan

------------------------------------------------------------------------

# 20. Risiko dan Mitigasi

  -----------------------------------------------------------------------
  Risiko                  Dampak                  Mitigasi
  ----------------------- ----------------------- -----------------------
  Provider API berubah    Integrasi gagal         Adapter terisolasi,
                                                  contract tests,
                                                  monitoring

  Token/akses provider    Data tidak dapat        Capability flags dan
  terbatas                diunduh                 status akses

  Lisensi komersial       Pelanggaran penggunaan  Simpan license metadata
                                                  dan validasi
                                                  entitlement

  Raster berukuran besar  Lambat dan mahal        COG, range requests,
                                                  background processing

  Provider rate limit     Search gagal            Cache, backoff,
                                                  concurrency limit

  Metadata berbeda        Katalog tidak konsisten Unified model + raw
                                                  metadata

  Duplicate scenes        Hasil membingungkan     Deduplication dengan
                                                  identifier dan metadata

  Geometri invalid        Query spasial gagal     Geometry validation

  Worker gagal            Job menggantung         Retry, timeout,
                                                  dead-letter/error
                                                  handling

  Storage membengkak      Biaya meningkat         Quota, retention,
                                                  lifecycle policy

  Credential bocor        Risiko keamanan         Secret manager,
                                                  masking, rotation
  -----------------------------------------------------------------------

------------------------------------------------------------------------

# 21. Product Principles dan Keputusan yang Tidak Boleh Dilanggar

1.  ORBITA adalah platform integrasi data, bukan pemilik seluruh data.
2.  Semua data harus menyimpan asal provider dan identifier sumber.
3.  Metadata asli harus tetap dapat ditelusuri.
4.  Katalog harus memisahkan provider, mission, satellite, sensor,
    collection, scene, dan asset.
5.  GIBS adalah layanan visualisasi, bukan katalog produk unduhan
    universal.
6.  OpenAerialMap adalah sumber aerial imagery, bukan satelit.
7.  COG/preview/tile/original product adalah jenis aset berbeda.
8.  Lisensi dan akses diperiksa per item/provider.
9.  Jangan menjanjikan unlimited download.
10. Jangan menyebut data simulasi sebagai data aktual.
11. Jangan menampilkan hasil analisis jika band atau input tidak
    memenuhi syarat.
12. Semua operasi berat dilakukan asynchronous.
13. Backend adalah otoritas untuk authorization dan akses data.
14. Mulai dengan modular monolith, bukan microservices.
15. Bangun MVP yang benar-benar berfungsi sebelum memperluas jumlah
    provider.

------------------------------------------------------------------------

# 22. Instruksi Eksekusi Pertama untuk OpenCode

Setelah membaca dokumen ini, lakukan langkah berikut:

1.  Audit repository saat ini dan laporkan struktur, framework,
    dependency, dan fitur yang sudah ada.
2.  Bandingkan kondisi repository dengan spesifikasi ORBITA.
3.  Buat daftar gap dan risiko teknis.
4.  Usulkan implementation plan per fase, dengan estimasi kompleksitas
    relatif dan dependency antar-task.
5.  Jangan langsung mengimplementasikan seluruh sistem.
6.  Jika repository kosong, mulai dari Phase 0 dan Phase 1.
7.  Buat atau perbarui `README.md` dengan instruksi setup lokal.
8.  Buat `.env.example` tanpa kredensial nyata.
9.  Pastikan `docker compose up` dapat menjalankan layanan development
    yang sudah disiapkan.
10. Jalankan lint, type check, tests, dan build; laporkan hasil aktual.
11. Setelah Phase 1 selesai, berhenti dan berikan ringkasan file yang
    dibuat, keputusan teknis, hasil pengujian, dan rekomendasi fase
    berikutnya.

**Output yang diharapkan dari OpenCode pada tahap pertama:** - Audit
repository. - Gap analysis. - Implementation plan. - Struktur project
yang disepakati. - Fondasi development yang dapat dijalankan. -
Dokumentasi setup. - Test/build report.

Jangan mengklaim fitur selesai jika belum benar-benar diimplementasikan
dan diuji.
