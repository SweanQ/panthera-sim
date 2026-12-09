<?php

use App\Models\Product;
use Database\Seeders\DatabaseSeeder;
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

it('links each landing contact label to the correct destination', function () {
    $landing = $this->get('/')->assertOk()->assertSeeText('Hubungi Panthera');
    $html = new DOMDocument;
    $html->loadHTML($landing->getContent(), LIBXML_NOERROR | LIBXML_NOWARNING);
    $xpath = new DOMXPath($html);

    $contactLinks = $xpath->query('//*[@id="kontak"]//a');
    expect($contactLinks->length)->toBe(4);

    $destinations = [];
    foreach ($contactLinks as $link) {
        $label = $xpath->evaluate('normalize-space(text()[1])', $link);
        $destinations[$label] = $link->getAttribute('href');
    }

    expect($destinations)->toBe([
        'WhatsApp' => 'https://wa.me/6281283207532',
        'Instagram' => 'https://www.instagram.com/panthera.jambi/',
        'Shopee' => 'https://shopee.co.id/panthera.sablon',
        'TikTok' => 'https://www.tiktok.com/@panthera.production',
    ])->and($xpath->evaluate('string(//a[normalize-space(text()[1]) = "Chat WhatsApp"]/@href)'))
        ->toBe($destinations['WhatsApp']);
});


it('shows the seeded starting prices in the landing catalog and product API', function () {
    $this->seed(DatabaseSeeder::class);

    $prices = [
        'Jaket Varsity / Coach Custom' => 140000,
        'Kaos Custom Sablon Plastisol' => 50000,
        'Kemeja PDH / Kerja Custom' => 100000,
        'Topi & Armband Custom' => 20000,
    ];

    $landing = $this->get('/')->assertOk();
    $html = new DOMDocument;
    $html->loadHTML($landing->getContent(), LIBXML_NOERROR | LIBXML_NOWARNING);
    $xpath = new DOMXPath($html);
    $cards = $xpath->query('//*[@id="koleksi"]//li');

    $displayed = [];
    foreach ($cards as $card) {
        $displayed[$xpath->evaluate('normalize-space(h3)', $card)] = $xpath->evaluate('normalize-space(strong)', $card);
    }

    expect($displayed)->toEqual(array_map(
        fn (int $price): string => 'Mulai Rp ' . number_format($price, 0, ',', '.'),
        $prices,
    ));

    $products = $this->getJson('/api/products')->assertOk()->json('data');
    $apiPrices = collect($products)->mapWithKeys(fn (array $product): array => [
        $product['name'] => (float) $product['base_price'],
    ])->all();

    expect($apiPrices)->toEqual($prices);
});
