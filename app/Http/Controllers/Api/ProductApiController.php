<?php

namespace App\Http\Controllers\Api;

use App\Http\Controllers\Controller;
use App\Models\Product;
use Illuminate\Http\JsonResponse;

class ProductApiController extends Controller
{
    public function index(): JsonResponse
    {
        $products = Product::latest()->get();

        return response()->json([
            'status' => 'success',
            'total' => $products->count(),
            'data' => $products,
        ]);
    }
}
