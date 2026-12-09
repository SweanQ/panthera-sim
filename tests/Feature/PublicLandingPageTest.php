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
