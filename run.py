"""
Entry point aplikasi PMB Universitas Budi Luhur.
Jalankan dengan: python run.py
Lalu buka browser ke http://127.0.0.1:5000
"""
from app import create_app

app = create_app()

if __name__ == "__main__":
    # debug=True agar auto-reload saat development (UAS). Matikan di produksi.
    app.run(host="127.0.0.1", port=5000, debug=True)
