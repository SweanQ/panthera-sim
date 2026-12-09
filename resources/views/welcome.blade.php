<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="theme-color" content="#111111">
    <meta name="description" content="Jelajahi desain dan katalog apparel custom Panthera untuk komunitas, tim, dan brand.">
    <title>Panthera Custom Apparel</title>
    <link rel="icon" type="image/png" href="{{ asset('images/panthera/logo-panthera.png') }}">
    <link rel="stylesheet" href="{{ asset('css/panthera-landing.css') }}">
</head>
<body>
    <a class="skip-link" href="#konten">Lewati navigasi</a>

    <header class="site-header" id="atas" tabindex="-1">
        <nav class="shell masthead" aria-label="Navigasi utama">
            <a class="brand" href="{{ route('home') }}" aria-label="Panthera, beranda">
                <img src="{{ asset('images/panthera/logo-panthera.png') }}" alt="" width="44" height="44">
                <span>Panthera<small>Custom Apparel</small></span>
            </a>
            <div class="masthead-links">
                <a class="section-link" href="#koleksi">Katalog</a>
                <a class="section-link" href="#inspirasi">Inspirasi</a>
                <a class="section-link" href="#proses">Cara kerja</a>
                <a class="section-link" href="#kontak">Kontak</a>
                <a class="portal-link" href="{{ auth()->check() ? route('dashboard') : route('login') }}">Portal staf</a>
            </div>
        </nav>
    </header>

    <main id="konten" tabindex="-1">
        @php($whatsappUrl = 'https://wa.me/6281283207532')

        <section class="hero" aria-labelledby="hero-title">
            <div class="shell hero-layout">
                <div class="hero-copy">
                    <p class="eyebrow">Studio sablon &amp; apparel custom</p>
                    <h1 id="hero-title">Kaosmu. <span>Identitasmu.</span></h1>
                    <p class="hero-description">Bikin kaos untuk komunitas, tim, atau brand dengan desain yang membawa ceritamu.</p>
                    <div class="hero-actions">
                        <a class="primary-link" href="{{ $whatsappUrl }}">Chat WhatsApp <span class="action-arrow action-arrow-out" aria-hidden="true"></span></a>
                        <a class="catalog-link" href="#koleksi">Lihat katalog <span class="action-arrow action-arrow-down" aria-hidden="true"></span></a>
                    </div>
                </div>

                <figure class="hero-gallery">
                    <div class="hero-photos">
                        <img class="hero-main" src="{{ asset('images/panthera/model-nongkrong-front.webp') }}"
                             alt="Model mengenakan kaos Panthera dengan desain Nongkrong tampak depan." fetchpriority="high">
                        <img src="{{ asset('images/panthera/model-1312-front.webp') }}"
                             alt="Model mengenakan kaos putih dengan grafis 1312.">
                        <img src="{{ asset('images/panthera/model-nongkrong-back.webp') }}"
                             alt="Detail punggung kaos Panthera dengan desain Nongkrong.">
                    </div>
                    <figcaption>Desain Nongkrong &amp; 1312 dari Panthera</figcaption>
                </figure>
            </div>
        </section>

        <section class="shell content-section" id="koleksi" aria-labelledby="catalog-title">
            <div class="section-heading">
                <h2 id="catalog-title">Katalog produk</h2>
                <p>Pilih jenis apparel, cek bahannya, dan lihat harga awal dari katalog Panthera.</p>
            </div>

            @if ($products->isEmpty())
                <div class="catalog-empty">
                    <h3>Koleksi sedang disiapkan</h3>
                    <p>Silakan kembali lagi untuk melihat produk Panthera.</p>
                </div>
            @else
                <ul class="catalog-grid">
                    @foreach ($products as $product)
                        <li class="catalog-card">
                            <h3>{{ $product->name }}</h3>
                            <p>{{ $product->material ?: 'Material dapat disesuaikan' }}</p>
                            <strong>Mulai Rp {{ number_format((float) $product->base_price, 0, ',', '.') }}</strong>
                        </li>
                    @endforeach
                </ul>
            @endif
        </section>

        <section class="shell content-section contact-section" id="kontak" aria-labelledby="contact-title">
            <div class="contact-panel">
                <div class="contact-copy">
                    <h2 id="contact-title">Hubungi Panthera</h2>
                    <p>Tanyakan bahan, jumlah, atau desain lewat WhatsApp.</p>
                </div>
                <div class="contact-actions">
                    <a class="primary-link" href="{{ $whatsappUrl }}">WhatsApp <span class="action-arrow action-arrow-out" aria-hidden="true"></span></a>
                    <a class="contact-link" href="https://www.instagram.com/panthera.jambi/">Instagram <span class="action-arrow action-arrow-out" aria-hidden="true"></span></a>
                    <a class="contact-link" href="https://shopee.co.id/panthera.sablon">Shopee <span class="action-arrow action-arrow-out" aria-hidden="true"></span></a>
                    <a class="contact-link" href="https://www.tiktok.com/@panthera.production">TikTok <span class="action-arrow action-arrow-out" aria-hidden="true"></span></a>
                </div>
            </div>
        </section>

        <section class="design-section" id="inspirasi" aria-labelledby="design-title">
            <div class="shell content-section">
                <div class="section-heading">
                    <h2 id="design-title">Inspirasi desain</h2>
                    <p>Contoh grafis dan model kaos dari koleksi Panthera.</p>
                </div>
                <div class="design-grid">
                    <figure>
                        <img src="{{ asset('images/panthera/nongkrong-showcase-still.png') }}"
                             alt="Tampilan depan dan belakang desain Nongkrong." loading="lazy" decoding="async">
                        <figcaption>Nongkrong</figcaption>
                    </figure>
                    <figure>
                        <img src="{{ asset('images/panthera/graphic-1312.png') }}"
                             alt="Ilustrasi kaos dengan grafis 1312." loading="lazy" decoding="async">
                        <figcaption>Graphic 1312</figcaption>
                    </figure>
                    <figure>
                        <img src="{{ asset('images/panthera/men-dont-talk.png') }}"
                             alt="Ilustrasi kaos hitam dengan desain Men Don’t Talk." loading="lazy" decoding="async">
                        <figcaption>Men Don’t Talk</figcaption>
                    </figure>
                    <figure>
                        <img src="{{ asset('images/panthera/custom-long-sleeve.png') }}"
                             alt="Contoh desain Panthera pada kaos lengan panjang." loading="lazy" decoding="async">
                        <figcaption>Custom Long Sleeve</figcaption>
                    </figure>
                </div>
            </div>
        </section>

        <section class="shell content-section process-section" id="proses" aria-labelledby="process-title" tabindex="-1">
            <h2 id="process-title">Dari desain ke produksi</h2>
            <ol>
                <li><strong>Pilih apparel</strong><span>Tentukan produk, bahan, dan jumlah yang dibutuhkan.</span></li>
                <li><strong>Siapkan desain</strong><span>Tentukan grafis, penempatan, dan warna yang diinginkan.</span></li>
                <li><strong>Konfirmasi produksi</strong><span>Tim Panthera memeriksa detail desain sebelum produksi.</span></li>
            </ol>
        </section>
    </main>

    <footer class="site-footer">
        <div class="shell footer-layout">
            <span>© {{ date('Y') }} Panthera Custom Apparel</span>
            <a href="#atas">Kembali ke atas</a>
        </div>
    </footer>
</body>
</html>
