<?php

use App\Models\Product;
use Illuminate\Foundation\Testing\RefreshDatabase;

uses(RefreshDatabase::class);

it('shows the branded landing page and database catalog without authentication', function () {
    Product::create([
        'name' => 'Kaos Custom Panthera',
        'material' => 'Cotton Combed 24s',
        'stock_source' => 'mandiri',
        'base_price' => 85000,
    ]);

    $this->get('/')
        ->assertOk()
        ->assertSeeText('Kaosmu. Identitasmu.')
        ->assertSee(asset('images/panthera/model-nongkrong-front.webp'), false)
        ->assertSee(asset('css/panthera-landing.css'), false)
        ->assertSeeText('Kaos Custom Panthera')
        ->assertSeeText('Cotton Combed 24s')
        ->assertSeeText('Mulai Rp 85.000')
        ->assertSee(route('login'), false)
        ->assertDontSee('images.unsplash.com');
});

it('shows an empty state when there are no products', function () {
    $this->get('/')
        ->assertOk()
        ->assertSeeText('Koleksi sedang disiapkan')
        ->assertDontSeeText('Mulai Rp');
});
