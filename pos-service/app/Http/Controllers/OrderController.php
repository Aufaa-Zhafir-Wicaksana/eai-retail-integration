<?php

namespace App\Http\Controllers;

use Illuminate\Http\Request;
use PhpAmqpLib\Connection\AMQPStreamConnection;
use PhpAmqpLib\Message\AMQPMessage;

class OrderController extends Controller
{
    public function createOrder(Request $request)
    {
        $orderData = [
            "transaction_id" => "TX-" . date('Ymd-His'),
            "timestamp" => date('c'),
            "cashier_id" => "CSH-09",
            "items" => [
                [
                    "product_id" => "PROD-102",
                    "quantity" => 3,
                    "price" => 50000
                ]
            ],
            "total_payment" => 150000
        ];

        $payload = json_encode($orderData);
        $connection = new AMQPStreamConnection('rabbitmq', 5672, 'guest', 'guest');
        $channel = $connection->channel();

        $channel->exchange_declare('retail.events', 'fanout', false, true, false);

        $msg = new AMQPMessage($payload);
        $channel->basic_publish($msg, 'retail.events');

        $channel->close();
        $connection->close();

        return response()->json([
            'status' => 'success',
            'message' => 'Transaksi berhasil! Payload JSON telah dilempar ke RabbitMQ.',
            'data' => $orderData
        ]);
    }
}