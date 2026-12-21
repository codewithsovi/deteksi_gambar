import os
import streamlit as st
from predictor import predict_image

st.set_page_config(
    page_title="Deteksi Gambar Buatan AI",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def load_css(path: str = "styles.css"):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


load_css()

if "page" not in st.session_state:
    st.session_state.page = "beranda"

if "uploader_key" not in st.session_state:
    st.session_state.uploader_key = 0


def go_to(page_name: str):
    st.session_state.page = page_name
    st.rerun()


def render_navbar():
    col_logo, _, col_beranda, col_deteksi, col_cara = st.columns([2.2, 4.6, 1.0, 1.0, 1.2])

    with col_logo:
        logo_png = "assets/logo.png"
        logo_jpeg = "assets/logo.jpeg"
        if os.path.exists(logo_png):
            st.image(logo_png, width=180)
        elif os.path.exists(logo_jpeg):
            st.image(logo_jpeg, width=180)
        else:
            st.markdown(
                '<div class="nav-logo-placeholder"><span>Deteksi</span> Citra</div>',
                unsafe_allow_html=True,
            )

    with col_beranda:
        if st.button("Beranda", key="nav_beranda", type="secondary"):
            go_to("beranda")

    with col_deteksi:
        if st.button("Deteksi", key="nav_deteksi", type="secondary"):
            go_to("deteksi")

    # with col_cara:
    #     st.markdown(
    #         '<div style="text-align:right; padding-top:0.55rem;">'
    #         '<a href="#cara-kerja" style="text-decoration:none; color:#4B5563; font-weight:500; font-size:0.95rem;">Cara Kerja</a>'
    #         '</div>',
    #         unsafe_allow_html=True,
    #     )

    st.markdown('<hr class="nav-divider">', unsafe_allow_html=True)


def render_beranda():
    col_left, _, col_right = st.columns([5.8, 0.8, 3.4])

    with col_left:
        st.markdown(
            """
            <h1 class="hero-title">Deteksi Gambar Buatan AI dalam Hitungan Detik</h1>
            <p class="hero-desc">
                Unggah gambar untuk memeriksa apakah gambar tersebut merupakan foto asli
                atau buatan AI. Gambar diproses secara sementara dan tidak disimpan di server.
            </p>
            """,
            unsafe_allow_html=True,
        )

        if st.button("Deteksi Sekarang →", key="cta_deteksi", type="primary"):
            go_to("deteksi")

        st.markdown(
            """
            <div class="hero-badge-row">
                <div>✓ Gratis</div>
                <div>✓ Cepat</div>
                <div>✓ Privasi Terjaga</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        """
        <div class="dark-strip">
            <div>CLIP ViT-L/14 <span>· Ekstraksi Fitur Citra</span></div>
            <div>Linear SVM <span>· Klasifikasi Biner</span></div>
            <div>Tanpa Simpan Data <span>· In-Memory Processing</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div id="cara-kerja"></div>', unsafe_allow_html=True)
    col_info, _, col_steps = st.columns([4.2, 0.8, 5.0])

    with col_info:
        st.markdown(
            """
            <h2 class="section-heading">Cara Menggunakan Detektor Gambar AI</h2>
            <p class="section-sub">
                Alat ini membantu memverifikasi gambar sebagai langkah awal mencegah
                penyebaran hoaks dan manipulasi visual, termasuk gambar yang telah
                melalui kompresi media sosial.
            </p>
            """,
            unsafe_allow_html=True,
        )

    with col_steps:
        st.markdown(
            """
            <div class="step-card">
                <div class="step-num">1</div>
                <div>
                    <div class="step-title">Unggah Gambar Anda</div>
                    <div class="step-desc">Klik tombol Deteksi Sekarang lalu pilih atau seret gambar berformat JPG, JPEG, atau PNG.</div>
                </div>
            </div>
            <div class="step-card">
                <div class="step-num">2</div>
                <div>
                    <div class="step-title">Analisis Fitur dengan CLIP & SVM</div>
                    <div class="step-desc">Sistem mengekstrak representasi fitur visual menggunakan CLIP ViT-L/14 lalu mengklasifikasikannya dengan model Linear SVM.</div>
                </div>
            </div>
            <div class="step-card">
                <div class="step-num">3</div>
                <div>
                    <div class="step-title">Dapatkan Hasil yang Jelas</div>
                    <div class="step-desc">Hasil estimasi keaslian gambar (Asli atau Buatan AI) langsung ditampilkan beserta persentase tingkat keyakinan model.</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_deteksi():
    # Header 2 kolom sesuai wireframe
    col_title, _, col_sub = st.columns([5.0, 1.0, 4.0])
    with col_title:
        st.markdown(
            '<h1 class="hero-title" style="margin-top:0.5rem;">Deteksi Gambar<br>Buatan AI</h1>',
            unsafe_allow_html=True,
        )
    with col_sub:
        st.markdown(
            """
            <p style="text-align:right; color:#4B5563; font-size:0.98rem; line-height:1.6; padding-top:1.2rem;">
                Unggah gambar untuk mengetahui apakah gambar tersebut asli atau buatan AI.
            </p>
            """,
            unsafe_allow_html=True,
        )

    # Box upload dipindah ke halaman ini
    uploaded_file = st.file_uploader(
        "Seret dan lepas gambar di sini, atau klik tombol di bawah",
        key=f"uploader_{st.session_state.uploader_key}",
    )
    st.markdown(
        '<div class="upload-card-hint">Mendukung format JPG, JPEG, dan PNG. Maksimal ukuran 200 MB</div>',
        unsafe_allow_html=True,
    )

    if uploaded_file is None:
        return

    allowed_ext = {".jpg", ".jpeg", ".png"}
    file_ext = os.path.splitext(uploaded_file.name)[1].lower()
    if file_ext not in allowed_ext:
        st.markdown(
            f"""
            <div class="error-box">
                <div class="error-box-title">Format berkas tidak didukung ({file_ext or 'tidak dikenal'})</div>
                <div class="error-box-desc">
                    Mohon unggah gambar berformat JPG, JPEG, atau PNG.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    st.markdown("<div style='height: 1.8rem;'></div>", unsafe_allow_html=True)

    try:
        with st.spinner("Menganalisis gambar..."):
            result = predict_image(uploaded_file)
    except Exception:
        st.markdown(
            """
            <div class="error-box">
                <div class="error-box-title">Berkas tidak dapat diproses</div>
                <div class="error-box-desc">
                    Pastikan gambar berformat JPG, JPEG, atau PNG dan tidak rusak, lalu unggah kembali.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    # Hasil 2 kolom sesuai wireframe
    col_img, _, col_res = st.columns([4.7, 0.6, 4.7])

    with col_img:
        head_name, head_close = st.columns([8.5, 1.5])
        with head_name:
            st.markdown(f"**{uploaded_file.name}**")
        with head_close:
            if st.button("×", key="reset_upload", help="Hapus gambar"):
                st.session_state.uploader_key += 1
                st.rerun()

        st.image(result["image"], width="stretch")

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


def render_footer():
    st.markdown(
        '<div class="app-footer">© 2026 Sovi · Deteksi Citra</div>',
        unsafe_allow_html=True,
    )


# --- Alur Utama ---
render_navbar()

if st.session_state.page == "beranda":
    render_beranda()
else:
    render_deteksi()

render_footer()