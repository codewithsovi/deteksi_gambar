import base64
import os
import streamlit as st
from predictor import predict_image

# Konfigurasi halaman
st.set_page_config(
    page_title="TitikCitra — Deteksi Gambar Buatan AI",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Muat CSS kustom
def load_css(path: str = "styles.css"):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()

# Inisialisasi state navigasi
if "page" not in st.session_state:
    st.session_state.page = "beranda"
if "scroll_to_about" not in st.session_state:
    st.session_state.scroll_to_about = False
if "uploader_key" not in st.session_state:
    st.session_state.uploader_key = 0


def go_to(page_name: str, scroll_about: bool = False):
    st.session_state.page = page_name
    st.session_state.scroll_to_about = scroll_about


def image_to_base64(path: str) -> str | None:
    if os.path.exists(path):
        with open(path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode("utf-8")
    return None


def render_navbar():
    col_logo, col_beranda, col_tentang, _ = st.columns([2.2, 1.1, 1.4, 5.3])

    with col_logo:
        logo_path = "assets/logo.jpeg"
        if os.path.exists(logo_path):
            st.image(logo_path, width=150)
        else:
            st.markdown(
                '<div class="nav-logo-placeholder">TitikCitra</div>',
                unsafe_allow_html=True,
            )

    with col_beranda:
        if st.button("Beranda", key="nav_beranda", type="secondary"):
            go_to("beranda", scroll_about=False)
            st.rerun()

    with col_tentang:
        if st.button("Tentang model", key="nav_tentang", type="secondary"):
            go_to("beranda", scroll_about=True)
            st.rerun()


def tampil_beranda():
    # --- Hero Section ---
    hero_bg_b64 = image_to_base64("assets/hero_bg.jpeg")
    hero_bg_style = (
        f"background-image: linear-gradient(90deg, rgba(255,255,255,0.88) 0%, rgba(255,255,255,0.35) 100%), url('data:image/jpeg;base64,{hero_bg_b64}');"
        if hero_bg_b64
        else ""
    )

    st.markdown(
        f"""
        <div class="hero-box" style="{hero_bg_style}">
            <h1 class="hero-title">TitikCitra</h1>
            <p class="hero-subtitle">Cek keaslian gambar dengan cepat dan aman.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_cta, _ = st.columns([2, 8])
    with col_cta:
        if st.button("Deteksi Sekarang", key="cta_hero", type="primary", use_container_width=True):
            go_to("deteksi")
            st.rerun()

    # Anchor scroll untuk menu "Tentang model"
    st.markdown('<div id="tentang-model" style="margin-top: 5rem;"></div>', unsafe_allow_html=True)

    if st.session_state.scroll_to_about:
        st.markdown(
            """
            <script>
                const el = window.parent.document.getElementById('tentang-model');
                if (el) { el.scrollIntoView({ behavior: 'smooth' }); }
            </script>
            """,
            unsafe_allow_html=True,
        )
        st.session_state.scroll_to_about = False

    # --- Section Tentang Model ---
    col_left, _, col_right = st.columns([4.6, 0.8, 4.6])

    with col_left:
        st.markdown(
            """
            <div class="about-section">
                <h2 class="about-title">Mengapa<br>menggunakan<br>alat ini?</h2>
                <p class="about-desc">
                    Gambar buatan AI kini semakin realistis dan sulit dibedakan oleh mata manusia.
                    Alat ini membantu memverifikasi apakah sebuah gambar merupakan foto asli atau
                    buatan AI sebagai langkah awal mencegah penyebaran hoaks dan penipuan visual.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Deteksi Sekarang", key="cta_about", type="primary"):
            go_to("deteksi")
            st.rerun()

    with col_right:
        st.markdown("<div style='height: 7rem;'></div>", unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(
                '<div class="feature-card">Gratis<span>Tanpa biaya & tanpa daftar akun</span></div>',
                unsafe_allow_html=True,
            )
        with c2:
            st.markdown(
                '<div class="feature-card">Cepat<span>Hasil muncul dalam hitungan detik</span></div>',
                unsafe_allow_html=True,
            )
        with c3:
            st.markdown(
                '<div class="feature-card">Aman<span>Gambar tidak disimpan di server</span></div>',
                unsafe_allow_html=True,
            )


def tampil_deteksi():
    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

    # Header halaman deteksi
    col_title, col_hint = st.columns([6, 4])
    with col_title:
        st.markdown(
            '<h1 class="detect-title">Deteksi Gambar<br>Buatan AI</h1>',
            unsafe_allow_html=True,
        )
    with col_hint:
        st.markdown(
            '<p class="detect-hint">Unggah gambar untuk<br>mengetahui apakah gambar<br>tersebut asli atau buatan AI</p>',
            unsafe_allow_html=True,
        )

    uploaded_file = st.file_uploader(
        "Unggah gambar disini",
        type=["jpg", "jpeg", "png"],
        key=f"uploader_{st.session_state.uploader_key}",
        help="Batas 200 MB (JPEG, JPG, PNG)",
    )

    if uploaded_file is None:
        return

    # Jalankan prediksi
    try:
        with st.spinner("Menganalisis gambar..."):
            result = predict_image(uploaded_file)
    except Exception:
        st.markdown(
            """
            <div class="error-box">
                <div class="error-box-title">Berkas tidak dapat diproses</div>
                <div class="error-box-desc">
                    Pastikan gambar berformat (JPEG, JPG, PNG) dan tidak rusak, lalu unggah kembali.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    # Tampilan Hasil Prediksi (2 kolom)
    col_img, _, col_res = st.columns([4.6, 0.8, 4.6])

    with col_img:
        head_name, head_close = st.columns([8.5, 1.5])
        with head_name:
            st.markdown(f"**{uploaded_file.name}**")
        with head_close:
            if st.button("×", key="reset_upload", help="Hapus gambar"):
                st.session_state.uploader_key += 1
                st.rerun()

        st.image(result["image"], use_container_width=True)

    with col_res:
        is_ai = result["is_ai"]
        conf_str = f"{result['confidence']:.1f}".replace(".", ",")
        label_cls = "result-label-ai" if is_ai else "result-label-real"
        conf_cls = "confidence-text-ai" if is_ai else "confidence-text-real"
        bar_cls = "progress-fill-ai" if is_ai else "progress-fill-real"

        st.markdown(
            f"""
            <div class="result-heading">Hasil Prediksi</div>
            <div class="result-sub">Kemungkinan</div>
            <div class="{label_cls}">{result['label']}</div>
            <div class="{conf_cls}">Tingkat keyakinan : {conf_str}%</div>
            <div class="progress-track">
                <div class="{bar_cls}" style="width: {result['confidence']}%;"></div>
            </div>
            <div class="result-disclaimer">
                Hasil merupakan estimasi model dan bukan bukti mutlak keaslian gambar.
            </div>
            """,
            unsafe_allow_html=True,
        )


# --- Alur Utama ---
render_navbar()
if st.session_state.page == "beranda":
    tampil_beranda()
else:
    tampil_deteksi()