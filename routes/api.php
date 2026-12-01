<?php

use App\Http\Controllers\Api\ProductApiController;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Route;

Route::get('/user', function (Request $request) {
    return $request->user();
})->middleware('auth:sanctum');

Route::get('/health', function () {
    return response()->json([
        'status' => 'ok',
        'service' => 'Panthera Laravel API',
        'timestamp' => now()->toDateTimeString(),
    ]);
});

Route::get('/products', [ProductApiController::class, 'index']);