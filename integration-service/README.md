# Integrasi Sistem Retail Berbasis Event-Driven Microservices (EAI)

Proyek ini merupakan implementasi Tugas Besar mata kuliah Enterprise Application Integration (EAI). Sistem ini mengintegrasikan tiga layanan mandiri yang heterogen (POS Service, Inventory Service, dan Accounting Service) menggunakan arsitektur Event-Driven dengan Message Broker RabbitMQ dan kontainerisasi Docker.

## Anggota Kelompok
* Ardian Nugroho Jati (102022400232)
* Aufaa Zhafir Wicaksana (102022400259)
* Muhammad Maulana (102022400296)
* Muhammad Maulana Hendri (102022400111)

---

## Deliverables Utama
* Link Video Demonstrasi Sistem: [MASUKKAN_LINK_YOUTUBE_ATAU_DRIVE_DI_SINI]
* Laporan Akhir (PDF): Terlampir pada pengumpulan LMS Kampus

---

## Arsitektur dan Spesifikasi Sistem

Sistem ini menerapkan komunikasi asinkron (Asynchronous Messaging) antar komponen berikut:
1. POS Service (Producer): Berbasis PHP/Laravel dan database MySQL. Berperan menangkap data transaksi kasir dan mengirimkan pesan event penjualan.
2. Inventory Service (Consumer 1): Berbasis Python dan database PostgreSQL. Berperan mengelola dan memotong stok gudang berdasarkan pesan transaksi.
3. Accounting Service (Consumer 2): Berbasis Node.js dan database MongoDB. Berperan mencatat riwayat jurnal keuangan dari pesan transaksi yang sama.
4. Message Broker (RabbitMQ): Menggunakan Exchange berjenis fanout dengan nama retail.events untuk menyiarkan data transaksi secara serentak ke antrean inventory.queue dan accounting.queue.

---

## Panduan Menjalankan Sistem (Deployment)

Pastikan Docker Desktop dan Git sudah terinstal di perangkat Anda sebelum memulai proses ini.

1. Kloning repositori kode dari GitHub:
git clone https://github.com/USERNAME_ANDA/eai-retail-integration.git
cd eai-retail-integration

2. Jalankan seluruh service dan database menggunakan Docker Compose:
docker compose up --build

3. Tunggu hingga terminal menampilkan log bahwa layanan POS, Inventory, dan Accounting telah aktif. Untuk menghentikan seluruh layanan secara bersih, gunakan perintah:
docker compose down

---

## Dokumentasi API dan Skema Pesan

### 1. Endpoint POS Service (Producer)
* HTTP Method: POST
* URL: http://localhost:8080/api/v1/sales
* Format Data: JSON

### 2. Transformasi Data (Message Pattern: Message Translator)

Ketika transaksi dipicu di POS, payload dikirim dalam format JSON. Melalui pola Message Translator pada sistem integrasi, Inventory Service akan menangkap data tersebut lalu menerjemahkannya secara on-the-fly menjadi format XML sebelum dieksekusi ke database PostgreSQL.

#### A. Payload Sebelum Transformasi (Format JSON dari POS dan ke Accounting)
{
  "transaction_id": "TX-20260611-154603",
  "store_id": "STORE-BDG01",
  "items": [
    {
      "product_id": "PROD-102",
      "quantity": 3,
      "price": 15000
    }
  ],
  "total_payment": 45000,
  "transaction_date": "2026-06-11 15:46:03"
}

#### B. Payload Sesudah Transformasi (Format XML di Inventory Service)
<?xml version="1.0" encoding="UTF-8"?>
<stock_update>
  <reference_id>TX-20260611-154603</reference_id>
  <item>
    <id>PROD-102</id>
    <reduce_qty>3</reduce_qty>
  </item>
</stock_update>

---

## Alur Demonstrasi Integrasi (End-to-End)
1. Kirim request POST menggunakan Postman ke endpoint POS Service dengan contoh payload JSON di atas.
2. POS Service menyimpan data ke MySQL lokal, lalu meneruskan pesan ke Exchange RabbitMQ.
3. RabbitMQ menyebarkan pesan tersebut secara serentak ke dua antrean.
4. Di terminal, eai-inventory-service akan menampilkan log penerjemahan JSON ke XML dan melakukan pemotongan stok di PostgreSQL.
5. Di saat yang sama, eai-accounting-service menerima data tersebut untuk dicatat ke database NoSQL MongoDB.