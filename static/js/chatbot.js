/**
 * Chatbot sederhana berbasis keyword matching.
 */
(function() {
  'use strict';

  const chatbotToggle = document.getElementById('chatbotToggle');
  const chatbotPanel = document.getElementById('chatbotPanel');
  const chatbotClose = document.getElementById('chatbotClose');
  const chatbotForm = document.getElementById('chatbotForm');
  const chatbotInput = document.getElementById('chatbotInput');
  const chatbotBody = document.getElementById('chatbotBody');

  // Safety check — kalau elemen tidak ada, berhenti diam-diam
  if (!chatbotToggle || !chatbotPanel) {
    console.warn('[Chatbot] Elemen chatbot tidak ditemukan di halaman ini.');
    return;
  }

  // Toggle panel
  chatbotToggle.addEventListener('click', function() {
    chatbotPanel.classList.toggle('open');
    if (chatbotPanel.classList.contains('open') && chatbotInput) {
      setTimeout(() => chatbotInput.focus(), 100);
    }
  });

  if (chatbotClose) {
    chatbotClose.addEventListener('click', function() {
      chatbotPanel.classList.remove('open');
    });
  }

  // Basis pengetahuan
  const KNOWLEDGE = [
    {
      keywords: ['cara beli', 'cara membeli', 'cara order', 'cara checkout', 'belanja'],
      reply: 'Cara membeli: (1) Buka menu "Produk", (2) Klik ikon keranjang pada produk, (3) Buka menu "Kasir", (4) Pilih metode pembayaran, (5) Klik "Proses Pembayaran".'
    },
    {
      keywords: ['promo', 'diskon', 'kode', 'voucher'],
      reply: 'Promo tersedia: WELCOME10 (10%), HEMAT20 (20%), MAHASISWA (15%), NEWUSER (Rp 50.000). Masukkan kode di halaman Kasir sebelum checkout.'
    },
    {
      keywords: ['bayar', 'pembayaran', 'metode'],
      reply: 'Kami menerima: Tunai, QRIS, Transfer Bank, Debit, Kredit, OVO, GoPay, DANA, ShopeePay. Cicilan tersedia 3x, 6x, 12x, 24x.'
    },
    {
      keywords: ['cicilan', 'installment'],
      reply: 'Cicilan tersedia 3, 6, 12, dan 24 bulan. Total otomatis dibagi rata per bulan saat checkout.'
    },
    {
      keywords: ['flash sale', 'flash', 'diskon besar'],
      reply: 'Flash Sale adalah promo waktu terbatas dengan badge merah. Produk flash sale memiliki countdown timer dan harga otomatis berkurang. Cek halaman Produk!'
    },
    {
      keywords: ['toko', 'informasi', 'alamat', 'kontak'],
      reply: 'ElectroPOS - Jl. Elektronik No. 1, Jakarta. Telp: 021-1234567. Buka 09.00 - 21.00 setiap hari.'
    },
    {
      keywords: ['checkout', 'bantuan'],
      reply: 'Untuk bantuan checkout: pastikan keranjang tidak kosong, isi nama customer (opsional), pilih pembayaran, klik Proses Pembayaran. Struk akan muncul otomatis.'
    },
    {
      keywords: ['ppn', 'pajak'],
      reply: 'PPN sebesar 11% dihitung dari subtotal setelah diskon produk dan diskon promo.'
    },
    {
      keywords: ['halo', 'hai', 'hi', 'hello', 'pagi', 'siang', 'malam'],
      reply: 'Halo! Ada yang bisa saya bantu? Coba tanya tentang cara membeli, promo, pembayaran, atau flash sale.'
    },
    {
      keywords: ['terima kasih', 'makasih', 'thanks', 'thx'],
      reply: 'Sama-sama! Semoga harimu menyenangkan 😊'
    }
  ];

  function getReply(text) {
    const t = text.toLowerCase();
    for (const entry of KNOWLEDGE) {
      if (entry.keywords.some(k => t.includes(k))) return entry.reply;
    }
    return 'Maaf, saya belum paham. Coba tanya: cara membeli, promo, pembayaran, flash sale, atau info toko.';
  }

  function addMessage(text, type) {
    const div = document.createElement('div');
    div.className = 'chat-msg ' + type;
    div.textContent = text;
    chatbotBody.appendChild(div);
    chatbotBody.scrollTop = chatbotBody.scrollHeight;
  }

  if (chatbotForm) {
    chatbotForm.addEventListener('submit', function(e) {
      e.preventDefault();
      const text = chatbotInput.value.trim();
      if (!text) return;
      addMessage(text, 'user');
      chatbotInput.value = '';
      setTimeout(function() {
        addMessage(getReply(text), 'bot');
      }, 400);
    });
  }

  console.log('[Chatbot] Berhasil dimuat ✅');
})();