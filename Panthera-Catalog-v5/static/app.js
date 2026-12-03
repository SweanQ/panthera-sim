const main = document.querySelector('#main');
let session, users = [], renderVersion = 0;
const stages = ['Menunggu DP','Desain','Antrean sablon','Proses sablon','Finishing','Siap diambil','Selesai'];
const esc = value => String(value ?? '').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const rupiah = n => new Intl.NumberFormat('id-ID',{style:'currency',currency:'IDR',maximumFractionDigits:0}).format(n);
const date = value => new Intl.DateTimeFormat('id-ID',{dateStyle:'medium',timeZone:'Asia/Jakarta'}).format(new Date(value.length===10?value+'T12:00:00+07:00':value));
const today = () => new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Jakarta',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
const isAdmin = () => session?.user?.role === 'admin';
const badge = o => `<span class="badge ${o.locked?'lock':o.stage===6?'done':''}">${esc(o.status)}</span>`;
const empty = (title,text,action='') => `<div class="empty"><h2>${title}</h2><p class="muted">${text}</p>${action}</div>`;
const input = (label,name,type='text',extra='') => `<label>${label}<input name="${name}" type="${type}" ${extra}></label>`;
const err = '<p class="error-text" role="alert"></p>';
async function api(path,body) {
  const r = await fetch('/api/'+path,body===undefined?{}:{method:'POST',headers:{'Content-Type':'application/json','X-Panthera':'1','X-CSRF-Token':session?.csrf||''},body:JSON.stringify(body)});
  const result = await r.json();
  if(!r.ok) throw new Error(result.error || 'Permintaan gagal. Coba lagi.');
  return result;
}
function form(id,fn) {
  document.getElementById(id).addEventListener('submit',async e=>{
    e.preventDefault(); const f=e.currentTarget; const button=f.querySelector('button[type=submit]');
    if(button.disabled) return;
    const message=f.querySelector('.error-text'); message.textContent=''; button.disabled=true; button.setAttribute('aria-busy','true');
    try { await fn(Object.fromEntries(new FormData(f)),f); }
    catch(error) { message.textContent=error.message; }
    finally { button.disabled=false; button.removeAttribute('aria-busy'); }
  });
}
async function boot() {
  try {
    session=await api('session');
    document.querySelector('#identity').innerHTML=session.user?`<span>${esc(session.user.name)}<br><small>${session.user.role==='admin'?'Admin':'Pegawai'}</small></span><button id="logout">Keluar</button>`:'';
    document.querySelector('#nav').innerHTML=session.user?`<a href="#orders">Pesanan</a><a href="#production">Produksi</a>${isAdmin()?'<a href="#requests">Permintaan pelanggan</a><a href="#cash">Kas masuk</a><a href="#users">Tim</a>':''}<a href="/pesan">Halaman pelanggan</a>`:'';
    document.body.classList.toggle('auth-mode', !session.user);
    if(!session.user) return auth();
    document.querySelector('#logout').onclick=async()=>{try{await api('logout',{}); await boot();}catch(e){showError(e);}};
    users=await api('users'); await render();
  } catch(e) { showError(e); }
}
function showError(e) {
  main.innerHTML=`<div class="notice error" role="alert">${esc(e.message)}</div><button id="retry">Coba lagi</button>`;
  document.querySelector('#retry').onclick=boot;
}
function auth() {
  const setup=session.setup;
  main.innerHTML=`<div class="auth-shell"><aside class="auth-brand"><div class="auth-brand-top"><span class="brand-mark" aria-hidden="true"></span><strong>panthera<span>.</span></strong></div><div class="auth-editorial"><p class="eyebrow">PANTHERA / WORKSPACE</p><h2>From order<br>to <em>production.</em></h2><p>Kelola pesanan, desain, pembayaran, dan produksi dalam satu ruang kerja.</p></div><div class="auth-brand-bottom"><span>01 / STAFF PORTAL</span><span>INTERNAL USE</span></div></aside><section class="auth"><div class="auth-topline"><a href="/pesan">← Website pelanggan</a><span>STAFF ACCESS</span></div><div class="auth-content"><p class="eyebrow">${setup?'ACCOUNT SETUP':'WELCOME BACK'}</p><h1>${setup?'Siapkan akun admin.':'Masuk ke workspace.'}</h1><p class="muted">${setup?'Buat akun admin pertama untuk memulai.':'Masukkan akun staf untuk melanjutkan pekerjaan.'}</p><form id="auth">${setup?input('Nama admin','name','text','required maxlength="80" autocomplete="name"'):''}${input('Username','username','text','required maxlength="50" autocomplete="username" placeholder="Username kamu"')}<label for="auth-password">Password${setup?' (minimal 10 karakter)':''}</label><div class="password-wrap"><input id="auth-password" name="password" type="password" required ${setup?'minlength="10"':''} maxlength="200" autocomplete="${setup?'new-password':'current-password'}" placeholder="Masukkan password"><button type="button" id="toggle-password" aria-pressed="false">Lihat</button></div>${err}<button type="submit" class="primary auth-submit">${setup?'Buat akun admin':'Masuk ke Panthera'} <span aria-hidden="true">↗</span></button></form><p class="auth-customer">Akses khusus admin dan pegawai Panthera.</p></div><div class="auth-bottom">PANTHERA <span>ORDER & PRODUCTION SYSTEM</span></div></section></div>`;
  const password=document.querySelector('#auth-password'),toggle=document.querySelector('#toggle-password');
  toggle.onclick=()=>{const visible=password.type==='password';password.type=visible?'text':'password';toggle.textContent=visible?'Sembunyikan':'Lihat';toggle.setAttribute('aria-pressed',String(visible));};
  form('auth',async data=>{await api(setup?'setup':'login',data);await boot();});
}
// Animate completed workspace views, never the loading placeholder or form inputs.
let workspaceMotion;
function enterWorkspace(){
  if(workspaceMotion) workspaceMotion.cancel();
  if(window.matchMedia('(prefers-reduced-motion: reduce)').matches || typeof main.animate!=='function')return;
  workspaceMotion=main.animate([{opacity:.72,transform:'translateY(7px)'},{opacity:1,transform:'translateY(0)'}],{duration:220,easing:'cubic-bezier(.2,.7,.2,1)'});
}
async function render() {
  if(!session?.user) return;
  const version=++renderVersion;
  if(workspaceMotion)workspaceMotion.cancel();
  const [route='orders',raw='']=(location.hash.slice(1)||'orders').split('?');
  const params=new URLSearchParams(raw);
  document.querySelectorAll('nav a').forEach(a=>a.setAttribute('aria-current',a.hash==='#'+route?'page':'false'));
  main.innerHTML='<p role="status">Memuat data…</p>';
  try {
    if(route==='new' && isAdmin()) return newOrder();
    if(route==='requests' && isAdmin()) {const rows=await api('requests');if(version===renderVersion) requests(rows,params.get('id'));return;}
    if(route==='order') {const o=await api('orders/'+encodeURIComponent(params.get('id')));if(version===renderVersion) detail(o);return;}
    if(route==='cash' && isAdmin()) {const data=await api('cash?'+params);if(version===renderVersion) cash(data);return;}
    if(route==='users' && isAdmin()) {users=await api('users');if(version===renderVersion) team();return;}
    const orders=await api('orders'); if(version===renderVersion) list(orders,route==='production',params);
  } catch(e) { if(version===renderVersion) showError(e); }
  finally { if(version===renderVersion && session?.user)enterWorkspace(); }
}
function list(orders,production,params) {
  const q=params.get('q')||'', status=params.get('status')||'';
  let rows=orders.filter(o=>(!production||o.stage<6)&&(!q||`${o.code} ${o.customer} ${o.product}`.toLowerCase().includes(q.toLowerCase()))&&(!status||String(o.stage)===status));
  if(production) rows.sort((a,b)=>a.deadline.localeCompare(b.deadline));
  const active=orders.filter(o=>o.stage<6), locked=active.filter(o=>o.locked);
  main.innerHTML=`<div class="heading"><div><h1>${production?'Antrean produksi':'Pesanan sablon'}</h1><p class="muted">${production?'Urutkan pekerjaan berdasarkan target selesai.':'Dari pesanan masuk sampai siap diambil.'}</p></div>${isAdmin()&&!production?'<a class="button primary" href="#new">Tambah pesanan</a>':''}</div>
  <div class="stats"><div><strong>${active.length}</strong><span>Pesanan aktif</span></div><div><strong>${locked.length}</strong><span>Menunggu DP 50%</span></div><div><strong>${orders.filter(o=>o.stage>=2&&o.stage<=4).length}</strong><span>Dalam produksi</span></div><div><strong>${orders.filter(o=>o.stage===5).length}</strong><span>Siap diambil</span></div></div>
  <form id="filter" class="toolbar">${input('Cari pesanan','q','search',`value="${esc(q)}" placeholder="Nomor, pelanggan, produk"`)}<label>Tahap<select name="status"><option value="">Semua tahap</option>${stages.map((s,i)=>`<option value="${i}" ${status===String(i)?'selected':''}>${s}</option>`).join('')}</select></label><button type="submit">Terapkan</button></form>
  ${rows.length?`<div class="table-wrap"><table><thead><tr><th>Pesanan / pelanggan</th><th>Produk</th><th>Target</th><th>Pembayaran</th><th>Tahap / revisi</th><th>Pegawai</th></tr></thead><tbody>${rows.map(o=>`<tr><td><a href="#order?id=${o.id}"><strong>${o.code}</strong></a><span>${esc(o.customer)}</span></td><td><strong>${esc(o.product)}</strong><small>${o.qty} pcs</small></td><td class="number">${date(o.deadline)}${o.deadline<today()&&o.stage<5?'<small class="error-text">Lewat target</small>':''}</td><td><strong class="number">${rupiah(o.paid)}</strong><small>dari ${rupiah(o.total)}</small>${o.locked?'<span class="badge lock">Terkunci</span>':''}</td><td>${badge(o)}<small>${o.revision_count}/3 revisi</small></td><td>${esc(o.assignee||'Belum ditugaskan')}</td></tr>`).join('')}</tbody></table></div>`:empty(orders.length?'Tidak ada hasil':'Belum ada pesanan',orders.length?'Ubah pencarian atau filter tahap.':'Pesanan yang dicatat akan muncul di sini.')}`;
  document.querySelector('#filter').onsubmit=e=>{e.preventDefault();location.hash=(production?'production':'orders')+'?'+new URLSearchParams(new FormData(e.currentTarget));};
}
function newOrder() {
  main.innerHTML=`<div class="heading"><div><h1>Pesanan baru</h1><p class="muted">Pembayaran dicatat setelah pesanan disimpan.</p></div></div><form id="order-form" class="panel"><div class="grid">${input('Nama pelanggan (wajib)','customer','text','required maxlength="100"')}${input('Nomor telepon','phone','tel','maxlength="50"')}${input('Produk (wajib)','product','text','required maxlength="150" placeholder="Kaos cotton combed 24s"')}${input('Target selesai (wajib)','deadline','date','required')}${input('Jumlah pcs (wajib)','qty','number','required min="1" max="100000" step="1" value="1"')}${input('Harga per pcs / Rp (wajib)','price','number','required min="1" max="1000000000" step="1"')}<label class="full">Spesifikasi<textarea name="specification" maxlength="2000" placeholder="Warna, ukuran, jenis sablon, dan catatan desain"></textarea></label><label>Pegawai penanggung jawab<select name="assigned"><option value="">Belum ditugaskan</option>${users.filter(u=>u.role==='pegawai').map(u=>`<option value="${u.id}">${esc(u.name)}</option>`).join('')}</select><small>Buat akun pegawai melalui menu Tim.</small></label><div id="estimate" class="notice" role="status">Isi harga untuk menghitung total dan DP minimal.</div></div>${err}<button class="primary" type="submit">Simpan pesanan</button></form>`;
  const f=document.querySelector('#order-form');
  f.addEventListener('input',()=>{const total=Number(f.elements.qty.value)*Number(f.elements.price.value);document.querySelector('#estimate').textContent=`Total ${rupiah(total)}. DP minimal ${rupiah(Math.ceil(total/2))}.`;});
  form('order-form',async d=>{const o=await api('orders',{...d,qty:Number(d.qty),price:Number(d.price),assigned:d.assigned?Number(d.assigned):null});location.hash='order?id='+o.id;});
}
function detail(o) {
  const canEdit=isAdmin()||o.assigned===session.user.user_id;
  main.innerHTML=`<div class="heading"><div><h1 class="spaced">${o.code} / ${esc(o.customer)}</h1><p class="muted">${esc(o.product)} / ${o.qty} pcs / Target ${date(o.deadline)}</p></div><a class="button" href="/api/orders/${o.id}/invoice">Unduh invoice PDF</a></div>
  <ol class="flow" aria-label="Tahap pesanan">${stages.map((s,i)=>`<li class="${i===o.stage?'current':i<o.stage?'past':''}" ${i===o.stage?'aria-current="step"':''}>${s}</li>`).join('')}</ol>
  ${o.locked?`<p class="notice">Desain dan produksi terkunci. Kekurangan DP: <strong>${rupiah(o.minimum_dp-o.paid)}</strong> agar mencapai minimal 50%.</p>`:''}
  <div class="split"><div><section class="panel"><h2>Rincian pesanan</h2><dl><dt>Pelanggan</dt><dd>${esc(o.customer)}</dd><dt>Telepon</dt><dd>${esc(o.phone||'Belum dicatat')}</dd><dt>Penanggung jawab</dt><dd>${esc(o.assignee||'Belum ditugaskan')}</dd><dt>Nilai pesanan</dt><dd class="number">${rupiah(o.total)}</dd><dt>Sudah dibayar</dt><dd class="number">${rupiah(o.paid)}</dd><dt>Sisa tagihan</dt><dd class="number"><strong>${rupiah(o.remaining)}</strong></dd></dl><h3 class="spaced">Spesifikasi</h3><p class="preline">${esc(o.specification||'Belum ada catatan tambahan.')}</p></section>
  <section class="panel"><h2>Desain / ${o.revision_count} dari 3 revisi</h2><p class="muted">${o.approved?'Desain sudah disetujui pelanggan.':o.revision_count>=3?'Batas revisi tercapai. Lanjutkan dengan persetujuan desain.':'Catat satu permintaan perubahan untuk setiap revisi.'}</p>
  ${canEdit&&o.stage===1&&!o.approved&&o.revision_count<3?`<form id="revision"><label>Catatan revisi (wajib)<textarea name="note" required maxlength="2000"></textarea></label>${err}<button type="submit">Catat revisi ${o.revision_count+1}</button></form>`:''}
  ${isAdmin()&&o.stage===1&&!o.approved?`<form id="approve" class="spaced"><label><input type="checkbox" class="check" required> Pelanggan sudah menyetujui desain akhir.</label>${err}<button type="submit">Setujui desain</button></form>`:''}
  <ul class="history spaced">${o.revisions.map(r=>`<li><strong>Revisi ${o.revisions.length-o.revisions.indexOf(r)}</strong><div class="preline">${esc(r.note)}</div><small>${esc(r.actor_name)} / ${date(r.created)}</small></li>`).join('')}</ul></section>
  <section class="panel"><h2>Jejak aktivitas</h2><ul class="history">${o.events.map(r=>`<li>${esc(r.note)}<small>${esc(r.actor_name)} / ${date(r.created)} ${esc(r.created.slice(11,16))} WIB</small></li>`).join('')}</ul></section></div>
  <div>${isAdmin()&&o.stage<6?`<section class="panel"><h2>Penugasan pegawai</h2><form id="assign"><label>Penanggung jawab<select name="assigned" required><option value="">Pilih pegawai</option>${users.filter(u=>u.role==='pegawai').map(u=>`<option value="${u.id}" ${o.assigned===u.id?'selected':''}>${esc(u.name)}</option>`).join('')}</select></label>${err}<button type="submit">Simpan penugasan</button></form></section>`:''}${canEdit&&o.stage>=1&&o.stage<6?`<section class="panel"><h2>Perbarui produksi</h2><p>Berikutnya: <strong>${stages[o.stage+1]}</strong></p>${!o.approved?'<p class="notice">Menunggu persetujuan desain oleh admin.</p>':o.stage===5&&o.remaining>0?'<p class="notice">Lunasi tagihan sebelum menyelesaikan pesanan.</p>':`<form id="progress"><label>Catatan pekerjaan<textarea name="note" maxlength="500" placeholder="Tambahkan keterangan progres"></textarea></label>${err}<button type="submit" class="primary">Lanjut ke ${stages[o.stage+1].toLowerCase()}</button></form>`}</section>`:''}
  ${isAdmin()&&o.remaining>0?`<section class="panel"><h2>Catat pembayaran</h2><p class="muted">DP minimal ${rupiah(o.minimum_dp)}. Catat hanya dana yang sudah diterima.</p><form id="payment">${input('Nominal diterima / Rp (wajib)','amount','number',`required min="1" max="${o.remaining}" step="1"`)}<label class="spaced">Metode<select name="method"><option>Transfer</option><option>Tunai</option><option>QRIS</option></select></label><label class="spaced">Referensi / catatan<input name="note" maxlength="300"></label>${err}<button type="submit" class="primary">Simpan pembayaran</button></form></section>`:''}
  <section class="panel"><h2>Pembayaran masuk</h2>${o.payments.length?`<ul class="history">${o.payments.map(p=>`<li><strong>${rupiah(p.amount)}</strong> / ${esc(p.method)}<small>${date(p.created)} / ${esc(p.actor_name)}</small>${p.note?`<div>${esc(p.note)}</div>`:''}</li>`).join('')}</ul>`:'<p class="muted">Belum ada pembayaran.</p>'}</section></div></div>`;
  const refresh=async()=>detail(await api('orders/'+o.id));
  if(document.querySelector('#payment')) {const request_key=crypto.randomUUID();form('payment',async d=>{await api(`orders/${o.id}/payments`,{...d,amount:Number(d.amount),request_key});await refresh();});}
  if(document.querySelector('#assign')) form('assign',async d=>{await api(`orders/${o.id}/assign`,{assigned:Number(d.assigned)});await refresh();});
  if(document.querySelector('#revision')) form('revision',async d=>{await api(`orders/${o.id}/revisions`,d);await refresh();});
  if(document.querySelector('#approve')) form('approve',async()=>{await api(`orders/${o.id}/approve`,{});await refresh();});
  if(document.querySelector('#progress')) form('progress',async d=>{await api(`orders/${o.id}/progress`,{...d,stage:o.stage+1});await refresh();});
}
function cash(data) {
  const params=new URLSearchParams({start:data.start,end:data.end});
  main.innerHTML=`<div class="heading"><div><h1>Kas masuk</h1><p class="muted">Berdasarkan tanggal dana diterima, dalam WIB.</p></div><a class="button" href="/api/cash.csv?${params}">Ekspor CSV</a></div><form id="dates" class="toolbar">${input('Dari tanggal','start','date',`required value="${data.start}"`)}${input('Sampai tanggal','end','date',`required value="${data.end}"`)}<button type="submit">Tampilkan</button></form><div class="stats"><div><strong>${rupiah(data.total)}</strong><span>Total kas masuk</span></div>${['Transfer','Tunai','QRIS'].map(m=>`<div><strong>${rupiah(data.rows.filter(r=>r.method===m).reduce((a,b)=>a+b.amount,0))}</strong><span>${m}</span></div>`).join('')}</div>${data.rows.length?`<div class="table-wrap"><table><thead><tr><th>Tanggal</th><th>Pesanan</th><th>Pelanggan</th><th>Metode</th><th>Nominal</th><th>Pencatat</th></tr></thead><tbody>${data.rows.map(r=>`<tr><td>${date(r.created)}</td><td><a href="#order?id=${r.order_id}">PNR-${String(r.order_id).padStart(5,'0')}</a></td><td>${esc(r.customer)}</td><td>${esc(r.method)}</td><td class="number">${rupiah(r.amount)}</td><td>${esc(r.actor_name)}</td></tr>`).join('')}</tbody></table></div>`:empty('Belum ada kas masuk','Tidak ada pembayaran pada rentang tanggal ini.')}`;
  document.querySelector('#dates').onsubmit=e=>{e.preventDefault();location.hash='cash?'+new URLSearchParams(new FormData(e.currentTarget));};
}
function requests(rows,selected) {
  const r=rows.find(r=>String(r.id)===selected);
  if(r&&!r.order_id){
    main.innerHTML=`<div class="heading"><div><h1 class="spaced">REQ-${String(r.id).padStart(5,'0')} / ${esc(r.customer)}</h1><p class="muted">${esc(r.phone)} / Dikirim ${date(r.created)}</p></div></div><div class="split"><section class="panel"><h2>${esc(r.product)}</h2><dl><dt>Jumlah</dt><dd>${r.qty} pcs</dd><dt>Target pelanggan</dt><dd>${date(r.deadline)}</dd></dl><h3 class="spaced">Spesifikasi pelanggan</h3><p class="preline">${esc(r.specification)}</p></section><form id="accept-request" class="panel"><h2>Konfirmasi harga & jadwal</h2><p class="muted">Pastikan detail sudah disepakati dengan pelanggan sebelum membuat tagihan.</p>${input('Harga per pcs / Rp (wajib)','price','number','required min="1" max="1000000000" step="1"')}<div class="spaced">${input('Target selesai disepakati','deadline','date',`required value="${r.deadline}"`)}</div><label class="spaced">Pegawai penanggung jawab<select name="assigned"><option value="">Belum ditugaskan</option>${users.filter(u=>u.role==='pegawai').map(u=>`<option value="${u.id}">${esc(u.name)}</option>`).join('')}</select></label><p id="quote-total" class="notice spaced">Isi harga untuk menghitung tagihan dan DP.</p>${err}<button type="submit" class="primary">Konfirmasi & buat pesanan</button></form></div>`;
    const f=document.querySelector('#accept-request');f.elements.price.oninput=()=>{const total=Number(f.elements.price.value)*r.qty;document.querySelector('#quote-total').textContent=`Total ${rupiah(total)}. DP minimal ${rupiah(Math.ceil(total/2))}.`;};
    form('accept-request',async d=>{const o=await api(`requests/${r.id}/accept`,{...d,price:Number(d.price),assigned:d.assigned?Number(d.assigned):null});location.hash='order?id='+o.id;});return;
  }
  main.innerHTML=`<div class="heading"><div><h1>Permintaan pelanggan</h1><p class="muted">${rows.filter(r=>!r.order_id).length} permintaan menunggu konfirmasi harga dan jadwal.</p></div></div>${rows.length?`<div class="table-wrap"><table><thead><tr><th>Permintaan / pelanggan</th><th>Produk</th><th>Jumlah</th><th>Target</th><th>Status</th><th>Tindakan</th></tr></thead><tbody>${rows.map(r=>`<tr><td><strong>REQ-${String(r.id).padStart(5,'0')}</strong>${esc(r.customer)}<small>${esc(r.phone)}</small></td><td>${esc(r.product)}</td><td>${r.qty} pcs</td><td>${date(r.deadline)}</td><td><span class="badge ${r.order_id?'done':'lock'}">${r.order_id?'Dikonfirmasi':'Menunggu harga'}</span></td><td><a class="button" href="${r.order_id?'#order?id='+r.order_id:'#requests?id='+r.id}">${r.order_id?'Lihat pesanan':'Tinjau permintaan'}</a></td></tr>`).join('')}</tbody></table></div>`:empty('Belum ada permintaan','Permintaan dari halaman pelanggan akan muncul di sini.')}`;
}
function team() {
  main.innerHTML=`<div class="heading"><div><h1>Tim Panthera</h1><p class="muted">Admin mengelola pesanan dan kas. Pegawai memperbarui pekerjaan yang ditugaskan.</p></div></div><div class="split"><div class="table-wrap"><table><thead><tr><th>Nama</th><th>Username</th><th>Peran</th></tr></thead><tbody>${users.map(u=>`<tr><td>${esc(u.name)}</td><td>${esc(u.username)}</td><td>${u.role==='admin'?'Admin':'Pegawai'}</td></tr>`).join('')}</tbody></table></div><form id="user-form" class="panel"><h2>Tambah anggota</h2>${input('Nama (wajib)','name','text','required maxlength="80"')}${input('Username (wajib)','username','text','required minlength="3" maxlength="50" autocomplete="off"')}${input('Password (minimal 10 karakter)','password','password','required minlength="10" maxlength="200" autocomplete="new-password"')}<label class="spaced">Peran<select name="role"><option value="pegawai">Pegawai</option><option value="admin">Admin</option></select></label>${err}<button type="submit" class="primary">Buat akun</button></form></div>`;
  form('user-form',async d=>{users=await api('users',d);team();});
}
window.addEventListener('hashchange',render);
boot();
