<?php

use Illuminate\Support\Facades\Route;
use App\Http\Controllers\OrderController;

// Rute untuk menerima transaksi dari kasir (metode POST)
Route::post('/orders', [OrderController::class, 'createOrder']);