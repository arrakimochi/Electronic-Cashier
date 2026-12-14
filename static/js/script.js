/**
 * Script utama: theme, clock, sidebar, cart, flash sale countdown, exit
 */

// ============ THEME ============
const themeToggle = document.getElementById('themeToggle');
const html = document.documentElement;

function updateThemeIcon() {
  const isDark = html.getAttribute('data-bs-theme') === 'dark';
  if (themeToggle) {
    themeToggle.innerHTML = isDark
      ? '<i class="fas fa-sun"></i>'
      : '<i class="fas fa-moon"></i>';
  }
}

if (themeToggle) {
  themeToggle.addEventListener('click', () => {
    const current = html.getAttribute('data-bs-theme');
    const next = current === 'dark' ? 'light' : 'dark';
    html.setAttribute('data-bs-theme', next);
    localStorage.setItem('theme', next);
    updateThemeIcon();
  });
  updateThemeIcon();
}

// ============ CLOCK ============
function updateClock() {
  const el = document.getElementById('clock');
  if (!el) return;
  const now = new Date();
  const opts = { weekday: 'short', day: '2-digit', month: 'short', year: 'numeric' };
  el.textContent = now.toLocaleString('id-ID', opts) + ' ' +
                   now.toLocaleTimeString('id-ID');
}
setInterval(updateClock, 1000);
updateClock();

// ============ SIDEBAR TOGGLE ============
const toggleSidebar = document.getElementById('toggleSidebar');
const sidebar = document.getElementById('sidebar');

if (toggleSidebar && sidebar) {
  toggleSidebar.addEventListener('click', () => {
    if (window.innerWidth <= 576) {
      sidebar.classList.toggle('mobile-open');
    } else {
      sidebar.classList.toggle('collapsed');
    }
  });
}

// ============ TOAST (SweetAlert2) ============
function showToast(icon, title) {
  Swal.fire({
    toast: true, position: 'top-end', icon,
    title, showConfirmButton: false,
    timer: 2000, timerProgressBar: true
  });
}

// ============ ADD TO CART ============
document.querySelectorAll('.add-cart').forEach(btn => {
  btn.addEventListener('click', function() {
    const id = this.dataset.id;
    fetch(`/cart/add/${id}`, { method: 'POST' })
      .then(r => r.json())
      .then(res => {
        if (res.success) {
          showToast('success', res.message);
        } else {
          showToast('error', res.message);
        }
      })
      .catch(() => showToast('error', 'Gagal menambah ke keranjang'));
  });
});

// ============ DELETE PRODUCT ============
document.querySelectorAll('.btn-del').forEach(btn => {
  btn.addEventListener('click', function() {
    const id = this.dataset.id;
    Swal.fire({
      icon: 'warning',
      title: 'Hapus produk ini?',
      text: 'Tindakan ini tidak dapat dibatalkan.',
      showCancelButton: true,
      confirmButtonText: 'Ya, Hapus',
      cancelButtonText: 'Batal',
      confirmButtonColor: '#DC2626'
    }).then(r => {
      if (r.isConfirmed) {
        const form = document.createElement('form');
        form.method = 'POST';
        form.action = `/products/delete/${id}`;
        document.body.appendChild(form);
        form.submit();
      }
    });
  });
});

// ============ EXIT ============
const exitBtn = document.getElementById('exitBtn');
if (exitBtn) {
  exitBtn.addEventListener('click', () => {
    Swal.fire({
      icon: 'question',
      title: 'Apakah Anda yakin ingin keluar?',
      showCancelButton: true,
      confirmButtonText: 'Ya',
      cancelButtonText: 'Batal',
      confirmButtonColor: '#DC2626'
    }).then(r => {
      if (r.isConfirmed) {
        // Tutup window jika memungkinkan, fallback ke logout
        try { window.close(); } catch(e) {}
        window.location.href = '/logout';
      }
    });
  });
}

// ============ FLASH SALE COUNTDOWN ============
function initFlashTimers() {
  document.querySelectorAll('[data-flash-end]').forEach(el => {
    const end = new Date(el.dataset.flashEnd).getTime();
    function tick() {
      const diff = end - Date.now();
      if (diff <= 0) { el.textContent = 'Berakhir'; return; }
      const d = Math.floor(diff / 86400000);
      const h = Math.floor((diff % 86400000) / 3600000);
      const m = Math.floor((diff % 3600000) / 60000);
      const s = Math.floor((diff % 60000) / 1000);
      el.textContent = `⏰ ${d > 0 ? d + 'h ' : ''}${h}j ${m}m ${s}d`;
      requestAnimationFrame(() => setTimeout(tick, 1000));
    }
    tick();
  });
}
initFlashTimers();