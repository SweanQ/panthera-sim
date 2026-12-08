<?php

use App\Models\Product;

it('serves saved products as JSON to public catalog visitors', function () {
    $shirt = Product::create([
        'name' => 'Kaos Custom Panthera',
        'material' => 'Cotton Combed 24s',
        'stock_source' => 'mandiri',
        'base_price' => 85000.50,
    ]);

    $shirt->created_at = now()->subDay();
    $shirt->save();

    $jacket = Product::create([
        'name' => 'Jaket Custom Panthera',
        'material' => null,
        'stock_source' => 'jakarta',
        'base_price' => 210000,
    ]);

    $this->getJson('/api/products')
        ->assertOk()
        ->assertJsonPath('status', 'success')
        ->assertJsonPath('total', 2)
        ->assertJsonCount(2, 'data')
        ->assertJsonPath('data.0.id', $jacket->id)
        ->assertJsonPath('data.0.material', null)
        ->assertJsonPath('data.1.id', $shirt->id)
        ->assertJsonPath('data.1.name', 'Kaos Custom Panthera')
        ->assertJsonPath('data.1.material', 'Cotton Combed 24s')
        ->assertJsonPath('data.1.base_price', fn ($price) => (float) $price === 85000.50);
});

it('returns an empty list when the catalog has no products', function () {
    $this->getJson('/api/products')
        ->assertOk()
        ->assertExactJson([
            'status' => 'success',
            'total' => 0,
            'data' => [],
        ]);
});
