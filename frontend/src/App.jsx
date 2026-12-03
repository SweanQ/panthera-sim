import { useMemo, useState } from 'react';
import pantheraMark from './assets/panthera-mark.svg';
import teeImage from './assets/product-tee.svg';
import jerseyImage from './assets/product-jersey.svg';
import hoodieImage from './assets/product-hoodie.svg';
import AdminApp from './admin/AdminApp.jsx';

const products = [
  {
    id: 'everyday-tee',
    name: 'Everyday Panthera Tee',
    category: 'Kaos',
    description: 'Kaos premium untuk menemani hari-harimu.',
    price: 189000,
    image: teeImage,
    label: 'BEST SELLER',
  },
  {
    id: 'matchday-jersey',
    name: 'Matchday Jersey 07',
    category: 'Jersey',
    description: 'Ringan, breathable, siap untuk bergerak.',
    price: 289000,
    image: jerseyImage,
    label: 'BARU',
  },
  {
    id: 'studio-hoodie',
    name: 'Studio Oversized Hoodie',
    category: 'Hoodie',
    description: 'Potongan relaxed dengan sentuhan hangat.',
    price: 379000,
    image: hoodieImage,
    label: 'LIMITED',
  },
];

const categories = ['Semua', 'Kaos', 'Jersey', 'Hoodie'];
const currency = new Intl.NumberFormat('id-ID', {
  style: 'currency',
  currency: 'IDR',
  maximumFractionDigits: 0,
});

function ArrowIcon() {
  return (
    <svg viewBox="0 0 20 20" aria-hidden="true">
      <path d="M4 10h11m-4-4 4 4-4 4" />
    </svg>
  );
}

function BagIcon() {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d="M5 8h14l1 13H4L5 8Z" />
      <path d="M9 9V6a3 3 0 0 1 6 0v3" />
    </svg>
  );
}

function App() {
  return window.location.pathname.startsWith('/staff') ? <AdminApp /> : <LandingPage />;
}

function LandingPage() {
  const [activeCategory, setActiveCategory] = useState('Semua');
  const [search, setSearch] = useState('');
  const [cartItems, setCartItems] = useState({});
  const [isCartOpen, setIsCartOpen] = useState(false);
  const [announcement, setAnnouncement] = useState('');

  const filteredProducts = useMemo(() => {
    const normalizedSearch = search.trim().toLowerCase();

    return products.filter((product) => {
      const matchesCategory =
        activeCategory === 'Semua' || product.category === activeCategory;
      const matchesSearch =
        !normalizedSearch ||
        `${product.name} ${product.category} ${product.description}`
          .toLowerCase()
          .includes(normalizedSearch);

      return matchesCategory && matchesSearch;
    });
  }, [activeCategory, search]);

  const cartCount = Object.values(cartItems).reduce(
    (total, quantity) => total + quantity,
    0,
  );
  const cartProducts = products.filter((product) => cartItems[product.id]);
  const cartTotal = cartProducts.reduce(
    (total, product) => total + product.price * cartItems[product.id],
    0,
  );

  function addToCart(product) {
    setCartItems((currentItems) => ({
      ...currentItems,
      [product.id]: (currentItems[product.id] || 0) + 1,
    }));
    setAnnouncement(`${product.name} ditambahkan ke keranjang.`);
  }

  function removeFromCart(productId) {
    setCartItems((currentItems) => {
      const nextItems = { ...currentItems };
      delete nextItems[productId];
      return nextItems;
    });
  }

  function updateQuantity(productId, amount) {
    setCartItems((currentItems) => {
      const nextQuantity = (currentItems[productId] || 0) + amount;
      if (nextQuantity <= 0) {
        const nextItems = { ...currentItems };
        delete nextItems[productId];
        return nextItems;
      }

      return { ...currentItems, [productId]: nextQuantity };
    });
  }

  return (
    <>
      <header className="site-header">
        <a className="brand" href="#home" aria-label="Panthera, kembali ke beranda">
          <img src={pantheraMark} alt="" className="brand-mark" />
          <span>PANTHERA</span>
        </a>

        <nav className="main-nav" aria-label="Navigasi utama">
          <a href="#home">Beranda</a>
          <a href="#catalog">Koleksi</a>
          <a href="#story">Tentang kami</a>
          <a href="/staff/login">Portal staf</a>
        </nav>

        <button
          className="cart-button"
          type="button"
          aria-expanded={isCartOpen}
          aria-controls="cart-panel"
          onClick={() => setIsCartOpen((isOpen) => !isOpen)}
        >
          <BagIcon />
          <span className="cart-label">Tas belanja</span>
          <span className="cart-count" aria-label={`${cartCount} item`}>
            {cartCount}
          </span>
        </button>
      </header>

      {isCartOpen && (
        <div className="cart-panel" id="cart-panel">
          <div className="cart-heading">
            <div>
              <span className="eyebrow">PANTHERA STORE</span>
              <h2>Keranjangmu</h2>
            </div>
            <button
              className="icon-button"
              type="button"
              aria-label="Tutup keranjang"
              onClick={() => setIsCartOpen(false)}
            >
              ×
            </button>
          </div>
          {cartProducts.length === 0 ? (
            <p className="empty-cart">Belum ada produk di tas belanjamu.</p>
          ) : (
            <>
              <div className="cart-items">
                {cartProducts.map((product) => (
                  <div className="cart-item" key={product.id}>
                    <img src={product.image} alt="" />
                    <div className="cart-item-info">
                      <strong>{product.name}</strong>
                      <span>{currency.format(product.price)}</span>
                      <div className="quantity-control" aria-label={`Jumlah ${product.name}`}>
                        <button
                          type="button"
                          aria-label={`Kurangi ${product.name}`}
                          onClick={() => updateQuantity(product.id, -1)}
                        >
                          −
                        </button>
                        <span>{cartItems[product.id]}</span>
                        <button
                          type="button"
                          aria-label={`Tambah ${product.name}`}
                          onClick={() => updateQuantity(product.id, 1)}
                        >
                          +
                        </button>
                        <button
                          className="remove-item"
                          type="button"
                          onClick={() => removeFromCart(product.id)}
                        >
                          Hapus
                        </button>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
              <div className="cart-total">
                <span>Subtotal</span>
                <strong>{currency.format(cartTotal)}</strong>
              </div>
              <p className="cart-note">Ongkir dihitung saat checkout.</p>
            </>
          )}
        </div>
      )}

      <main>
        <section className="hero" id="home">
          <div className="hero-copy">
            <span className="eyebrow"><span className="eyebrow-line" /> APPAREL FOR YOUR EVERYDAY</span>
            <h1>
              Dibuat untuk
              <br />
              bergerak <em>bebas.</em>
            </h1>
            <p>
              Esensial sehari-hari dengan karakter yang kuat. Temukan potongan
              favoritmu, dibuat untuk menemani setiap langkah.
            </p>
            <a className="primary-button" href="#catalog">
              Jelajahi koleksi <ArrowIcon />
            </a>
            <div className="hero-footnote">
              <span className="hero-footnote-mark">P</span>
              <span>Nyaman dipakai. Berani jadi diri sendiri.</span>
            </div>
          </div>

          <div className="hero-art">
            <div className="hero-orbit" />
            <div className="hero-image-frame">
              <img src={jerseyImage} alt="Ilustrasi Panthera Matchday Jersey" />
            </div>
            <div className="hero-sticker">
              <span>OWN</span>
              <strong>YOUR<br />PACE</strong>
              <span>EST. 2024</span>
            </div>
            <div className="hero-caption">
              <span>01 / 03</span>
              <span>THE EVERYDAY EDITION</span>
            </div>
          </div>
          <span className="hero-index">PANTHERA — 001</span>
        </section>

        <section className="service-strip" aria-label="Keunggulan Panthera">
          <div><span className="service-symbol">✳</span> Bahan pilihan</div>
          <span className="service-divider" />
          <div><span className="service-symbol">↗</span> Desain berkarakter</div>
          <span className="service-divider" />
          <div><span className="service-symbol">◎</span> Dibuat untuk sehari-hari</div>
        </section>

        <section className="catalog-section" id="catalog">
          <div className="catalog-heading">
            <div>
              <span className="eyebrow">PILIHAN PANTHERA</span>
              <h2>Temukan <em>andalanmu.</em></h2>
            </div>
            <p>
              Potongan esensial, detail yang dipikirkan matang, dan ruang untuk
              jadi diri sendiri.
            </p>
          </div>

          <div className="catalog-toolbar">
            <div className="category-filters" aria-label="Filter kategori">
              {categories.map((category) => (
                <button
                  className={activeCategory === category ? 'filter-chip active' : 'filter-chip'}
                  key={category}
                  type="button"
                  aria-pressed={activeCategory === category}
                  onClick={() => setActiveCategory(category)}
                >
                  {category}
                </button>
              ))}
            </div>
            <label className="search-field">
              <svg viewBox="0 0 20 20" aria-hidden="true">
                <circle cx="8.7" cy="8.7" r="5.7" />
                <path d="m13 13 4 4" />
              </svg>
              <input
                type="search"
                placeholder="Cari produk"
                value={search}
                onChange={(event) => setSearch(event.target.value)}
              />
            </label>
          </div>

          <div className="product-grid">
            {filteredProducts.map((product, index) => (
              <article className="product-card" key={product.id}>
                <div className={`product-image product-image-${index + 1}`}>
                  <img src={product.image} alt={product.name} />
                  <span className="product-label">{product.label}</span>
                  <button
                    className="add-button"
                    type="button"
                    onClick={() => addToCart(product)}
                  >
                    <span>Tambah ke tas</span><span aria-hidden="true">+</span>
                  </button>
                </div>
                <div className="product-info">
                  <div>
                    <span className="product-category">{product.category}</span>
                    <h3>{product.name}</h3>
                    <p>{product.description}</p>
                  </div>
                  <strong className="product-price">{currency.format(product.price)}</strong>
                </div>
              </article>
            ))}
            {filteredProducts.length === 0 && (
              <p className="no-results">Produk tidak ditemukan. Coba kata kunci lain.</p>
            )}
          </div>
          <p className="catalog-count">
            MENAMPILKAN {filteredProducts.length} DARI {products.length} PRODUK
          </p>
        </section>

        <section className="story-section" id="story">
          <div className="story-mark">
            <img src={pantheraMark} alt="" />
            <span>BUILT TO BE<br />YOUR OWN.</span>
          </div>
          <div className="story-copy">
            <span className="eyebrow">CERITA KAMI</span>
            <h2>Gaya yang terasa <em>seperti kamu.</em></h2>
            <p>
              Panthera percaya pakaian terbaik adalah yang membuatmu merasa
              nyaman menjadi diri sendiri. Kami merancang essentials dengan
              detail yang sederhana, kualitas yang bisa diandalkan, dan
              karakter yang tidak mudah dilupakan.
            </p>
            <a href="#catalog" className="text-link">Temukan koleksinya <ArrowIcon /></a>
          </div>
        </section>
      </main>

      <footer className="site-footer">
        <a className="brand footer-brand" href="#home">
          <img src={pantheraMark} alt="" className="brand-mark" />
          <span>PANTHERA</span>
        </a>
        <span>© 2024 Panthera. Dibuat untuk bergerak bebas.</span>
        <a href="#home" className="back-to-top">Kembali ke atas ↑</a>
      </footer>

      <div className="live-announcement" role="status" aria-live="polite">
        {announcement}
      </div>
    </>
  );
}

export default App;
