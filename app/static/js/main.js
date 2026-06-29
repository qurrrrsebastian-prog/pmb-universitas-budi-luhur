/* ============================================
   PMB UBL - main.js
   Toast, SweetAlert konfirmasi, validasi real-time,
   image preview, loading spinner, sidebar collapse.
   ============================================ */

// ---------- Toast Notification (auto-hide 5 detik) ----------
function showToast(message, category) {
  const map = {
    success: { bg: 'text-bg-success', icon: 'bi-check-circle' },
    danger:  { bg: 'text-bg-danger',  icon: 'bi-x-circle' },
    warning: { bg: 'text-bg-warning', icon: 'bi-exclamation-triangle' },
    info:    { bg: 'text-bg-info',    icon: 'bi-info-circle' }
  };
  const cfg = map[category] || map.info;
  const container = document.getElementById('toastContainer');
  if (!container) return;

  const el = document.createElement('div');
  el.className = `toast align-items-center ${cfg.bg} border-0`;
  el.setAttribute('role', 'alert');
  el.innerHTML = `
    <div class="d-flex">
      <div class="toast-body"><i class="bi ${cfg.icon} me-2"></i>${message}</div>
      <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
    </div>`;
  container.appendChild(el);
  const toast = new bootstrap.Toast(el, { delay: 5000 });
  toast.show();
  el.addEventListener('hidden.bs.toast', () => el.remove());
}

document.addEventListener('DOMContentLoaded', function () {

  // ---------- SweetAlert konfirmasi untuk form/aksi penting ----------
  document.querySelectorAll('[data-confirm]').forEach(function (elem) {
    elem.addEventListener('click', function (e) {
      e.preventDefault();
      const msg = elem.getAttribute('data-confirm');
      const isForm = elem.closest('form');
      Swal.fire({
        title: 'Konfirmasi',
        text: msg,
        icon: 'question',
        showCancelButton: true,
        confirmButtonColor: '#003366',
        cancelButtonColor: '#aaa',
        confirmButtonText: 'Ya, Lanjutkan',
        cancelButtonText: 'Batal'
      }).then((result) => {
        if (result.isConfirmed) {
          if (elem.tagName === 'A') {
            window.location.href = elem.getAttribute('href');
          } else if (isForm) {
            isForm.submit();
          }
        }
      });
    });
  });

  // ---------- Image preview sebelum upload ----------
  document.querySelectorAll('input[type=file]').forEach(function (input) {
    input.addEventListener('change', function () {
      const file = this.files[0];
      const preview = document.getElementById('previewImg');
      if (file && preview && file.type.startsWith('image/')) {
        const reader = new FileReader();
        reader.onload = e => { preview.src = e.target.result; preview.style.display = 'block'; };
        reader.readAsDataURL(file);
      } else if (preview) {
        preview.style.display = 'none';
      }
      // Validasi ukuran 2MB di client
      if (file && file.size > 2 * 1024 * 1024) {
        showToast('Ukuran file melebihi 2 MB!', 'danger');
        this.value = '';
        if (preview) preview.style.display = 'none';
      }
    });
  });

  // ---------- Validasi real-time Bootstrap ----------
  document.querySelectorAll('form.needs-validation').forEach(function (form) {
    form.addEventListener('submit', function (e) {
      if (!form.checkValidity()) {
        e.preventDefault();
        e.stopPropagation();
      } else {
        // Tampilkan loading spinner pada tombol submit
        const btn = form.querySelector('button[type=submit]:focus, button[type=submit]');
      }
      form.classList.add('was-validated');
    });
    // Real-time feedback per field
    form.querySelectorAll('input, select, textarea').forEach(function (field) {
      field.addEventListener('input', function () {
        if (field.checkValidity()) {
          field.classList.remove('is-invalid');
          field.classList.add('is-valid');
        } else {
          field.classList.remove('is-valid');
        }
      });
    });
  });

  // ---------- Loading spinner saat submit form upload ----------
  document.querySelectorAll('form[data-loading]').forEach(function (form) {
    form.addEventListener('submit', function () {
      const btn = form.querySelector('button[type=submit]');
      if (btn) {
        btn.disabled = true;
        btn.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span> Memproses...';
      }
    });
  });

  // ---------- Sidebar collapse untuk mobile ----------
  const sidebarToggle = document.getElementById('sidebarToggle');
  if (sidebarToggle) {
    sidebarToggle.addEventListener('click', function () {
      document.getElementById('adminSidebar').classList.toggle('show');
    });
  }
});
