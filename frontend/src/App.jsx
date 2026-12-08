import { useEffect, useState } from 'react';
import pantheraMark from './assets/logo-panthera.png';
import heroImage from './assets/nongkrong-front.webp';

const currency = new Intl.NumberFormat('id-ID', {
  style: 'currency',
  currency: 'IDR',
  minimumFractionDigits: 0,
  maximumFractionDigits: 2,
});

function App() {
  const [catalog, setCatalog] = useState({ status: 'loading' });
  const [attempt, setAttempt] = useState(0);
  const [search, setSearch] = useState('');

  useEffect(() => {
    const controller = new AbortController();

    async function loadProducts() {
      try {
        const response = await fetch('/api/products', {
          headers: { Accept: 'application/json' },
          signal: controller.signal,
        });

        if (!response.ok) {
          throw new Error(`Katalog merespons dengan HTTP ${response.status}`);
        }

        const payload = await response.json();
        if (payload?.status !== 'success' || !Array.isArray(payload.data)) {
          throw new Error('Format respons katalog tidak valid');
        }

        if (!controller.signal.aborted) {
          setCatalog({ status: 'ready', products: payload.data });
        }
      } catch {
        if (!controller.signal.aborted) {
          setCatalog({ status: 'error' });
        }
      }
    }

    loadProducts();
    return () => controller.abort();
  }, [attempt]);

  const products = catalog.products ?? [];
  const query = search.trim().toLowerCase();
  const filteredProducts = products.filter(({ name, material }) =>
    `${name} ${material ?? ''}`.toLowerCase().includes(query),
  );

  function retry() {
    setCatalog({ status: 'loading' });
    setAttempt((previous) => previous + 1);
  }

  return (
    <>
      <header className="site-header" id="home">
        <a className="brand" href="#home" aria-label="Panthera, kembali ke beranda">
          <img src={pantheraMark} alt="" />
          <span>PANTHERA</span>
        </a>
        <nav aria-label="Navigasi utama">
          <a href="#catalog">Katalog</a>
        </nav>
      </header>

      <main>
        <section className="hero" aria-labelledby="hero-title">
          <div className="hero-copy">
            <h1 id="hero-title">Pakaian <em>custom</em> Panthera.</h1>
            <p>Lihat koleksi, bahan, dan harga dasar produk Panthera.</p>
            <a className="primary-button" href="#catalog">Jelajahi katalog</a>
          </div>
          <figure className="hero-art">
            <img src={heroImage} alt="Contoh kaos dengan desain Nongkrong Panthera" width="500" />
          </figure>
        </section>

        <section className="catalog-section" id="catalog" aria-labelledby="catalog-title">
          <div className="catalog-heading">
            <h2 id="catalog-title">Katalog produk</h2>
            {catalog.status === 'ready' && products.length > 0 && (
              <label className="search-field">
                Cari produk
                <input
                  type="search"
                  placeholder="Nama atau bahan"
                  value={search}
                  onChange={(event) => setSearch(event.target.value)}
                />
              </label>
            )}
          </div>

          {catalog.status === 'loading' && <p role="status">Memuat katalog…</p>}
          {catalog.status === 'error' && (
            <div className="catalog-error">
              <p role="alert">Katalog gagal dimuat.</p>
              <button type="button" className="primary-button" onClick={retry}>Coba lagi</button>
            </div>
          )}

          {catalog.status === 'ready' && (
            <>
              <p className="catalog-count" role="status">
                {products.length === 0
                  ? 'Belum ada produk di katalog.'
                  : `Menampilkan ${filteredProducts.length} dari ${products.length} produk.`}
              </p>
              {products.length > 0 && filteredProducts.length === 0 && (
                <p>Produk tidak ditemukan. Coba kata kunci lain.</p>
              )}

              <div className="product-grid">
                {filteredProducts.map((product) => (
                  <article className="product-card" key={product.id}>
                    <h3>{product.name}</h3>
                    <p>{product.material || 'Bahan belum dicantumkan'}</p>
                    <strong>{currency.format(product.base_price)}</strong>
                  </article>
                ))}
              </div>
            </>
          )}
        </section>
      </main>
    </>
  );
}

export default App;
