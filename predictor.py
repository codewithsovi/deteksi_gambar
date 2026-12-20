import joblib
import numpy as np
import streamlit as st
import torch
from PIL import Image, UnidentifiedImageError
from transformers import CLIPProcessor, CLIPVisionModel

# Konfigurasi model
CLIP_MODEL_NAME = "openai/clip-vit-large-patch14"
SVM_MODEL_PATH = "models/svm_model_clip.joblib"
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"


@st.cache_resource(show_spinner="Memuat model deteksi...")
def load_models():
    """Memuat CLIP ViT-L/14 image encoder dan model SVM terlatih."""
    processor = CLIPProcessor.from_pretrained(CLIP_MODEL_NAME)
    vision_model = CLIPVisionModel.from_pretrained(CLIP_MODEL_NAME)
    vision_model.to(DEVICE)
    vision_model.eval()

    svm_model = joblib.load(SVM_MODEL_PATH)
    return processor, vision_model, svm_model


def extract_clip_feature(image: Image.Image, processor, vision_model) -> np.ndarray:
    """
    Ekstraksi fitur dari next-to-last layer CLIP ViT-L/14 (token CLS, 1024 dimensi)
    diikuti normalisasi L2.
    """
    image = image.convert("RGB")
    inputs = processor(images=image, return_tensors="pt")
    pixel_values = inputs["pixel_values"].to(DEVICE)

    with torch.no_grad():
        outputs = vision_model(pixel_values=pixel_values, output_hidden_states=True)
        # Ambil lapisan kedua dari terakhir (next-to-last layer), token [CLS]
        next_to_last_layer = outputs.hidden_states[-2]
        cls_feature = next_to_last_layer[:, 0, :]

        # Normalisasi L2
        norm = torch.norm(cls_feature, p=2, dim=-1, keepdim=True)
        normalized_feature = cls_feature / norm

    return normalized_feature.cpu().numpy()


def predict_image(uploaded_file) -> dict:
    """
    Memvalidasi berkas gambar, mengekstrak fitur CLIP, dan memprediksi dengan SVM.
    Mengembalikan dictionary berisi label, confidence (0-100), dan skor keputusan.
    """
    try:
        image = Image.open(uploaded_file)
        image.load()  # Pastikan berkas benar-benar utuh / tidak rusak
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ValueError("Berkas tidak dapat diproses") from exc

    processor, vision_model, svm_model = load_models()
    features = extract_clip_feature(image, processor, vision_model)

    # Skor keputusan terhadap hyperplane (ambang batas = 0)
    decision_score = float(svm_model.decision_function(features)[0])

    # Label biner sesuai skenario skripsi: >= 0 AI, < 0 Asli
    if decision_score >= 0:
        label = "Gambar buatan AI"
        is_ai = True
    else:
        label = "Gambar asli"
        is_ai = False

    # Tingkat keyakinan (%) dari Platt scaling (predict_proba)
    if hasattr(svm_model, "predict_proba"):
        probs = svm_model.predict_proba(features)[0]
        # Ambil probabilitas sesuai kelas yang diprediksi
        confidence = float(probs[1] if is_ai else probs[0]) * 100
    else:
        # Cadangan jika model belum mengaktifkan probability=True
        confidence = float(1 / (1 + np.exp(-abs(decision_score)))) * 100

    return {
        "image": image.convert("RGB"),
        "label": label,
        "is_ai": is_ai,
        "confidence": round(confidence, 1),
        "decision_score": decision_score,
    }