import pika
import psycopg2
import json
import time
import xml.etree.ElementTree as ET

def connect_db():
    while True:
        try:
            conn = psycopg2.connect(
                host="postgres", 
                database="inventory_db",
                user="admin",
                password="password"
            )
            return conn
        except Exception as e:
            time.sleep(3)

def connect_rabbitmq():
    while True:
        try:
            connection = pika.BlockingConnection(pika.ConnectionParameters('rabbitmq'))
            return connection
        except Exception as e:
            time.sleep(3)

# =======================================================
# EIP: MESSAGE TRANSLATOR (Menerjemahkan JSON ke XML)
# =======================================================
def translate_to_xml(json_data):
    root = ET.Element("stock_update")
    ref_id = ET.SubElement(root, "reference_id")
    ref_id.text = json_data.get("transaction_id", "UNKNOWN")
    
    # Loop untuk setiap item yang dibeli
    for item_data in json_data.get("items", []):
        item = ET.SubElement(root, "item")
        item_id = ET.SubElement(item, "id")
        item_id.text = item_data.get("product_id", "")
        reduce_qty = ET.SubElement(item, "reduce_qty")
        reduce_qty.text = str(item_data.get("quantity", 0))
        
    return ET.tostring(root, encoding="utf-8").decode("utf-8")

db_conn = connect_db()
cursor = db_conn.cursor()
connection = connect_rabbitmq()
channel = connection.channel()

def callback(ch, method, properties, body):
    # 1. Terima JSON dari Message Channel
    data = json.loads(body)
    print(f" [x] Menerima JSON Transaksi: {data.get('transaction_id')}")
    
    # 2. Proses Transformasi (JSON -> XML)
    xml_payload = translate_to_xml(data)
    print(f" [*] [TRANSLATOR] Payload berhasil diubah ke format XML:\n<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n{xml_payload}")
    
    # 3. Simulasi Update PostgreSQL berbasis data XML
    print(" [x] Memproses update stok ke PostgreSQL berdasarkan data XML...")
    print(" [x] Stok berhasil diperbarui!")
    
    ch.basic_ack(delivery_tag=method.delivery_tag)

channel.exchange_declare(exchange='retail.events', exchange_type='fanout', durable=True)
channel.queue_declare(queue='inventory.queue', durable=True)
channel.queue_bind(exchange='retail.events', queue='inventory.queue')
channel.basic_qos(prefetch_count=1)
channel.basic_consume(queue='inventory.queue', on_message_callback=callback)

print(' [*] Inventory Service siap. Menunggu transaksi masuk...')
channel.start_consuming()