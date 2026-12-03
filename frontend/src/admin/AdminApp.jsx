import { useEffect, useState } from 'react';
import './admin.css';

const apiBaseUrl = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api')
  .replace(/\/+$/, '');
const currency = new Intl.NumberFormat('id-ID', {
  style: 'currency',
  currency: 'IDR',
  maximumFractionDigits: 0,
});

function isRecord(value) {
  return value !== null && typeof value === 'object' && !Array.isArray(value);
}

function parseReport(payload) {
  const report = isRecord(payload) && 'data' in payload ? payload.data : payload;
  const validNumber = (value) => typeof value === 'number' && Number.isFinite(value);

  if (
    !isRecord(report) ||
    !validNumber(report.total_income) ||
    !validNumber(report.total_receivable) ||
    !Number.isInteger(report.total_orders) ||
    !Array.isArray(report.best_selling_products) ||
    !report.best_selling_products.every(
      (product) =>
        isRecord(product) &&
        typeof product.name === 'string' &&
        validNumber(product.quantity) &&
        validNumber(product.revenue),
    )
  ) {
    throw new Error('Format data laporan dari API tidak sesuai kontrak.');
  }

  return report;
}

async function fetchMonthlyReport(month, signal) {
  const response = await fetch(
    `${apiBaseUrl}/reports?month=${encodeURIComponent(month)}`,
    {
      headers: { Accept: 'application/json' },
      signal,
    },
  );

  if (!response.ok) {
    throw new Error(`Laporan gagal dimuat (HTTP ${response.status}).`);
  }

  return parseReport(await response.json());
}

function StaffLogin() {
  const [notice, setNotice] = useState('');

  function handleSubmit(event) {
    event.preventDefault();
    setNotice('Tampilan login siap; koneksi autentikasi Laravel belum tersedia.');
  }

  return (
    <main className="staff-login-page">
      <a className="staff-login-back" href="/">← Kembali ke toko</a>
      <section className="staff-login-card">
        <div className="staff-brand-mark">P</div>
        <span className="staff-eyebrow">PANTHERA OPERATIONS</span>
        <h1>Selamat datang.</h1>
        <p>Masuk ke ruang kerja tim Panthera.</p>
        <form className="staff-form" onSubmit={handleSubmit}>
          <label>
            Email
            <input type="email" name="email" autoComplete="username" required />
          </label>
          <label>
            Kata sandi
            <input type="password" name="password" autoComplete="current-password" required />
          </label>
          <button className="staff-primary-button" type="submit">Masuk</button>
        </form>
        {notice && <p className="staff-notice" role="status">{notice}</p>}
        <a className="staff-preview-link" href="/staff/dashboard">
          Lihat preview dashboard
        </a>
      </section>
    </main>
  );
}

function StaffLayout({ children, pageTitle }) {
  const path = window.location.pathname;
  const links = [
    { href: '/staff/dashboard', label: 'Ringkasan', icon: '⌂' },
    { href: '/staff/orders', label: 'Pesanan', icon: '▤' },
    { href: '/staff/design-history', label: 'Riwayat desain', icon: '◷' },
    { href: '/staff/reports', label: 'Laporan', icon: '▥' },
  ];

  return (
    <div className="staff-shell">
      <aside className="staff-sidebar">
        <a className="staff-logo" href="/staff/dashboard">
          <span className="staff-brand-mark">P</span>
          <span>PANTHERA<small>OPERATIONS</small></span>
        </a>
        <div className="staff-nav-label">WORKSPACE</div>
        <nav className="staff-nav" aria-label="Navigasi dashboard">
          {links.map((link) => (
            <a
              className={path === link.href ? 'staff-nav-link active' : 'staff-nav-link'}
              href={link.href}
              key={link.href}
              aria-current={path === link.href ? 'page' : undefined}
            >
              <span aria-hidden="true">{link.icon}</span>
              {link.label}
            </a>
          ))}
        </nav>
        <div className="staff-sidebar-bottom">
          <span className="staff-preview-badge">UI PREVIEW</span>
          <a href="/">← Kembali ke toko</a>
        </div>
      </aside>
      <div className="staff-main">
        <header className="staff-topbar">
          <div>
            <span className="staff-breadcrumb">Workspace / {pageTitle}</span>
            <h1>{pageTitle}</h1>
          </div>
          <span className="staff-user-chip"><span>NS</span> Tim Panthera</span>
        </header>
        <main className="staff-content">{children}</main>
      </div>
    </div>
  );
}

function DashboardPage() {
  const metrics = [
    ['Total pesanan', '—', 'Terhubung setelah API pesanan tersedia'],
    ['Dalam produksi', '—', 'Status produksi terbaru'],
    ['Selesai', '—', 'Pesanan yang telah diselesaikan'],
    ['Pendapatan bulan ini', '—', 'Lihat ringkasan pada menu laporan'],
  ];

  return (
    <StaffLayout pageTitle="Ringkasan">
      <div className="staff-welcome">
        <div>
          <span className="staff-eyebrow">PANTHERA WORKSPACE</span>
          <h2>Selamat bekerja.</h2>
          <p>Kelola pesanan, proses desain, dan pantau perkembangan usaha.</p>
        </div>
        <a className="staff-primary-button" href="/staff/orders/new">+ Pesanan baru</a>
      </div>
      <div className="staff-metrics">
        {metrics.map(([label, value, note]) => (
          <article className="staff-metric-card" key={label}>
            <span>{label}</span>
            <strong>{value}</strong>
            <small>{note}</small>
          </article>
        ))}
      </div>
      <section className="staff-panel">
        <div className="staff-panel-heading">
          <div>
            <h2>Aktivitas pesanan</h2>
            <p>Pesanan terbaru akan tampil setelah API pesanan terhubung.</p>
          </div>
          <a href="/staff/orders">Lihat pesanan →</a>
        </div>
        <div className="staff-empty-state">
          <span className="staff-empty-icon">▤</span>
          <strong>Belum ada data pesanan</strong>
          <span>Daftar akan terisi setelah layanan backend tersedia.</span>
        </div>
      </section>
    </StaffLayout>
  );
}

function OrdersPage() {
  return (
    <StaffLayout pageTitle="Pesanan">
      <section className="staff-panel">
        <div className="staff-panel-heading staff-orders-heading">
          <div>
            <h2>Daftar pesanan</h2>
            <p>Pantau pelanggan, pembayaran, dan progres produksi.</p>
          </div>
          <a className="staff-primary-button" href="/staff/orders/new">+ Buat pesanan</a>
        </div>
        <div className="staff-table-tools">
          <label className="staff-search">
            <span aria-hidden="true">⌕</span>
            <input
              aria-label="Cari kode pesanan atau pelanggan"
              placeholder="Aktif setelah API pesanan tersedia"
              disabled
            />
          </label>
          <span className="staff-filter-note">Semua status</span>
        </div>
        <div className="staff-table-wrap">
          <table className="staff-table">
            <thead>
              <tr>
                <th>Kode pesanan</th>
                <th>Pelanggan</th>
                <th>Produk</th>
                <th>Pembayaran</th>
                <th>Status produksi</th>
                <th>Riwayat desain</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td colSpan="6">
                  <div className="staff-empty-state compact">
                    <strong>Belum ada pesanan</strong>
                    <span>Data pesanan akan muncul setelah integrasi API tersedia.</span>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
    </StaffLayout>
  );
}

function CreateOrderPage() {
  const [notice, setNotice] = useState('');

  function handleSubmit(event) {
    event.preventDefault();
    setNotice('Form siap digunakan; penyimpanan pesanan menunggu integrasi API Laravel.');
  }

  return (
    <StaffLayout pageTitle="Pesanan baru">
      <section className="staff-panel staff-form-panel">
        <div className="staff-panel-heading">
          <div>
            <h2>Informasi pesanan</h2>
            <p>Lengkapi detail pelanggan, produk, dan referensi desain.</p>
          </div>
          <a className="staff-text-link" href="/staff/orders">← Kembali ke pesanan</a>
        </div>
        <form className="staff-order-form" onSubmit={handleSubmit}>
          <div className="staff-form-grid">
            <label>Nama pelanggan<input name="customer" required /></label>
            <label>Nomor WhatsApp<input name="whatsapp" type="tel" required /></label>
            <label>Nama produk<input name="product" required /></label>
            <label>Ukuran<input name="size" placeholder="Contoh: L" required /></label>
            <label>Warna<input name="color" required /></label>
            <label>Jumlah<input name="quantity" type="number" min="1" defaultValue="1" required /></label>
            <label>Total harga (Rp)<input name="total" type="number" min="0" required /></label>
            <label>DP dibayarkan (Rp)<input name="deposit" type="number" min="0" required /></label>
            <label className="staff-file-field">Referensi desain<input name="design" type="file" accept="image/*" /></label>
          </div>
          {notice && <p className="staff-notice" role="status">{notice}</p>}
          <div className="staff-form-actions">
            <a className="staff-secondary-button" href="/staff/orders">Batal</a>
            <button className="staff-primary-button" type="submit">Simpan pesanan</button>
          </div>
        </form>
      </section>
    </StaffLayout>
  );
}

function DesignHistoryPage() {
  return (
    <StaffLayout pageTitle="Riwayat desain">
      <section className="staff-panel">
        <div className="staff-panel-heading">
          <div>
            <h2>Riwayat revisi desain</h2>
            <p>Unggahan mockup dan catatan revisi untuk setiap pesanan.</p>
          </div>
          <a className="staff-text-link" href="/staff/orders">Lihat pesanan →</a>
        </div>
        <div className="staff-empty-state">
          <span className="staff-empty-icon">◷</span>
          <strong>Riwayat desain belum tersedia</strong>
          <span>Riwayat akan ditampilkan setelah data pesanan terhubung.</span>
        </div>
      </section>
    </StaffLayout>
  );
}

function ReportsPage() {
  const [month, setMonth] = useState(() => {
    const now = new Date();
    return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}`;
  });
  const [report, setReport] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const controller = new AbortController();
    if (!/^\d{4}-\d{2}$/.test(month)) {
      setLoading(false);
      setError('Pilih bulan dan tahun untuk melihat laporan.');
      setReport(null);
      return () => controller.abort();
    }

    setLoading(true);
    setError('');
    setReport(null);

    fetchMonthlyReport(month, controller.signal)
      .then(setReport)
      .catch((requestError) => {
        if (requestError.name !== 'AbortError') {
          setError(requestError.message);
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      });

    return () => controller.abort();
  }, [month]);

  return (
    <StaffLayout pageTitle="Laporan">
      <div className="staff-report-toolbar">
        <div>
          <h2>Performa usaha</h2>
          <p>Ringkasan pendapatan dan produk berdasarkan periode.</p>
        </div>
        <label className="staff-month-filter">
          Periode
          <input
            type="month"
            value={month}
            onChange={(event) => setMonth(event.target.value)}
          />
        </label>
      </div>

      {error && (
        <div className="staff-error" role="alert">
          <strong>Laporan tidak dapat dimuat</strong>
          <span>{error}</span>
          <small>Pastikan backend berjalan dan menyediakan GET /api/reports?month=YYYY-MM.</small>
        </div>
      )}
      {loading && <p className="staff-loading" role="status">Memuat laporan...</p>}

      {report && (
        <>
          <div className="staff-metrics report-metrics">
            <article className="staff-metric-card">
              <span>Pendapatan bulan ini</span>
              <strong>{currency.format(report.total_income)}</strong>
              <small>Total pembayaran yang diterima</small>
            </article>
            <article className="staff-metric-card">
              <span>Sisa piutang</span>
              <strong>{currency.format(report.total_receivable)}</strong>
              <small>Sisa pelunasan pesanan</small>
            </article>
            <article className="staff-metric-card">
              <span>Jumlah pesanan</span>
              <strong>{report.total_orders}</strong>
              <small>Pesanan pada periode terpilih</small>
            </article>
          </div>
          <section className="staff-panel">
            <div className="staff-panel-heading">
              <div>
                <h2>Produk terlaris</h2>
                <p>Produk dengan jumlah terjual tertinggi pada periode ini.</p>
              </div>
            </div>
            {report.best_selling_products.length > 0 ? (
              <div className="staff-table-wrap">
                <table className="staff-table">
                  <thead>
                    <tr><th>Produk</th><th>Terjual</th><th>Pendapatan</th></tr>
                  </thead>
                  <tbody>
                    {report.best_selling_products.map((product) => (
                      <tr key={product.name}>
                        <td>{product.name}</td>
                        <td>{product.quantity} pcs</td>
                        <td>{currency.format(product.revenue)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <div className="staff-empty-state compact">
                <strong>Belum ada penjualan pada periode ini</strong>
              </div>
            )}
          </section>
        </>
      )}
    </StaffLayout>
  );
}

export default function AdminApp() {
  const path = window.location.pathname.replace(/\/+$/, '') || '/staff';

  if (path === '/staff' || path === '/staff/login') {
    return <StaffLogin />;
  }
  if (path === '/staff/orders/new') {
    return <CreateOrderPage />;
  }
  if (path === '/staff/orders') {
    return <OrdersPage />;
  }
  if (path === '/staff/design-history') {
    return <DesignHistoryPage />;
  }
  if (path === '/staff/reports') {
    return <ReportsPage />;
  }

  return <DashboardPage />;
}
