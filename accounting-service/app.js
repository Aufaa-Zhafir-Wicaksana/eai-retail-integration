const amqp = require('amqplib');
const { MongoClient } = require('mongodb');

async function startAccounting() {
    // 1. Koneksi ke MongoDB (Gunakan nama container: eai-mongodb)
    const client = new MongoClient('mongodb://eai-mongodb:27017');
    await client.connect();
    console.log(" [x] Berhasil terhubung ke MongoDB");
    
    const db = client.db('accounting_db');
    const collection = db.collection('transactions');

    // 2. Koneksi ke RabbitMQ
    const conn = await amqp.connect('amqp://eai-rabbitmq');
    const channel = await conn.createChannel();
    
    // Deklarasi Exchange, Antrean, dan BINDING (KUNCI INTEGRASI)
    await channel.assertExchange('retail.events', 'fanout', { durable: true });
    await channel.assertQueue('accounting.queue', { durable: true });
    
    // Menyambungkan accounting.queue ke exchange retail.events
    await channel.bindQueue('accounting.queue', 'retail.events', '');

    console.log(" [*] Accounting Service siap. Menunggu transaksi...");

    // 3. Menunggu pesan masuk (Consumer)
    console.log("========================================");
console.log(" [x] ACCOUNTING SERVICE: DATA DITERIMA");
console.log(" [x] Transaction ID :", data.transaction_id);
console.log(" [x] Data Lengkap   :", JSON.stringify(data, null, 2));
console.log(" [x] STATUS         : BERHASIL DISIMPAN KE MONGODB");
console.log("========================================");
    };


startAccounting().catch(console.error);