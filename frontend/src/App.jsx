import pantheraMark from './assets/panthera-mark.svg';

function App() {
  return (
    <main className="setup-screen">
      <div className="setup-card">
        <div className="brand">
          <img src={pantheraMark} alt="Panthera" className="brand-mark" />
          <span>PANTHERA</span>
        </div>

        <div className="status">
          <span className="status-dot" />
          FRONTEND WORKSPACE
        </div>

        <h1>Panthera React is ready.</h1>
        <p className="intro">
          Fondasi React + Vite sudah aktif dan berjalan terpisah dari aplikasi
          Laravel. Halaman produk, autentikasi, dashboard, dan pesanan akan
          dikembangkan pada tahap berikutnya.
        </p>

        <div className="details">
          <div>
            <span className="detail-label">Framework</span>
            <strong>React</strong>
          </div>
          <div>
            <span className="detail-label">Build tool</span>
            <strong>Vite</strong>
          </div>
          <div>
            <span className="detail-label">Development port</span>
            <strong>5173</strong>
          </div>
        </div>

        <p className="note">
          Ilustrasi produk sementara tersedia di <code>src/assets</code>.
          Ganti dengan aset resmi dari arsip Panthera-React sebelum rilis.
        </p>
      </div>
    </main>
  );
}

export default App;
