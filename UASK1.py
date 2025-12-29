import streamlit as st
import cv2
import numpy as np
from PIL import Image
import io
import matplotlib.pyplot as plt
import pandas as pd
from datetime import datetime
from scipy import ndimage

# Konfigurasi halaman dengan tema Blue Sky
st.set_page_config(
    page_title="Deteksi Kerusakan Jalan",
    page_icon="🛣️",
    layout="wide"
)

# Custom CSS untuk tema Blue Sky dengan slider PERBAIKAN
blue_sky_css = """
<style>
    /* Background utama - Gradasi biru langit */
    .stApp {
        background: linear-gradient(135deg, #e6f2ff 0%, #cce6ff 25%, #b3d9ff 50%, #99ccff 75%, #80bfff 100%);
        color: #003366;
    }
    
    /* Sidebar - Biru langit cerah */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #4da6ff 0%, #3399ff 100%) !important;
    }
    
    [data-testid="stSidebar"] .st-emotion-cache-16idsys {
        color: #FFFFFF !important;
    }
    
    /* Text colors - Biru tua untuk kontras */
    h1, h2, h3, h4, h5, h6, p, label, span, div, .stMarkdown, .stText {
        color: #003366 !important;
    }
    
    /* Widget styling - Biru langit */
    .stButton > button {
        background: linear-gradient(135deg, #4da6ff 0%, #0073e6 100%);
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: bold;
        box-shadow: 0 4px 6px rgba(0, 115, 230, 0.2);
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #3399ff 0%, #0059b3 100%);
        box-shadow: 0 6px 8px rgba(0, 115, 230, 0.3);
    }
    
    /* SLIDER - PERBAIKAN VISIBILITAS */
    .stSlider {
        color: #000000 !important;
    }
    
    /* Track slider - latar belakang track */
    .stSlider > div > div > div {
        background: rgba(0, 0, 0, 0.3) !important;
        height: 8px !important;
        border-radius: 4px !important;
    }
    
    /* Fill slider - bagian yang terisi */
    .stSlider > div > div > div > div {
        background: #000000 !important;  /* HITAM */
        border: 1px solid #333333 !important;
        height: 8px !important;
        border-radius: 4px !important;
    }
    
    /* Thumb slider - bulatan */
    .stSlider > div > div > div > div > div {
        background: #000000 !important;  /* HITAM */
        border: 2px solid #FFFFFF !important;
        box-shadow: 0 0 5px rgba(0, 0, 0, 0.5) !important;
        width: 20px !important;
        height: 20px !important;
    }
    
    /* Value label slider */
    .stSlider > div > div > div > span {
        color: #000000 !important;
        font-weight: bold !important;
    }
    
    /* Slider di dalam sidebar - PERBAIKAN VISIBILITAS */
    [data-testid="stSidebar"] .stSlider {
        color: #FFFFFF !important;
    }
    
    [data-testid="stSidebar"] .stSlider > div > div > div {
        background: rgba(255, 255, 255, 0.2) !important;
        height: 8px !important;
        border-radius: 4px !important;
    }
    
    [data-testid="stSidebar"] .stSlider > div > div > div > div {
        background: #003366 !important;  /* BIRU TUA untuk kontras */
        border: 1px solid #FFFFFF !important;
        border-radius: 4px !important;
        height: 8px !important;
    }
    
    [data-testid="stSidebar"] .stSlider > div > div > div > div > div {
        background: #FFFFFF !important;  /* PUTIH untuk kontras */
        border: 3px solid #000000 !important;  /* HITAM untuk border */
        box-shadow: 0 0 5px rgba(0, 0, 0, 0.8) !important;
        width: 20px !important;
        height: 20px !important;
    }
    
    [data-testid="stSidebar"] .stSlider > div > div > div > span {
        color: #FFFFFF !important;  /* Teks putih untuk kontras di sidebar */
        font-weight: bold !important;
        background: rgba(0, 0, 0, 0.6) !important;
        padding: 2px 8px !important;
        border-radius: 10px !important;
        border: 1px solid rgba(255, 255, 255, 0.3) !important;
    }
    
    /* Label slider di sidebar - PERBAIKAN VISIBILITAS */
    [data-testid="stSidebar"] .stSlider label {
        color: #FFFFFF !important;
        font-weight: bold !important;
        text-shadow: 1px 1px 2px rgba(0, 0, 0, 0.7) !important;
    }
    
    /* Selectbox, Radio buttons */
    .stSelectbox, .stRadio {
        color: #003366;
    }
    
    .stSelectbox > div > div {
        background: white;
        border: 2px solid #4da6ff;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background: linear-gradient(90deg, #4da6ff 0%, #80bfff 100%) !important;
        color: #FFFFFF !important;
        border-radius: 8px 8px 0 0 !important;
        border: none !important;
    }
    
    .streamlit-expanderContent {
        background: rgba(255, 255, 255, 0.9) !important;
        border: 2px solid #4da6ff;
        border-top: none;
        border-radius: 0 0 8px 8px;
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: rgba(255, 255, 255, 0.8);
        border-radius: 8px 8px 0px 0px;
        padding-left: 16px;
        padding-right: 16px;
        border: 1px solid #4da6ff;
        margin-bottom: -1px;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #4da6ff 0%, #0073e6 100%) !important;
        color: white !important;
    }
    
    /* Metric cards */
    [data-testid="stMetricValue"] {
        color: #003366 !important;
    }
    
    [data-testid="stMetricLabel"] {
        color: #0066cc !important;
    }
    
    [data-testid="stMetricDelta"] {
        color: #009933 !important;
    }
    
    /* Dataframe */
    .stDataFrame {
        background: rgba(255, 255, 255, 0.9);
        color: #003366;
        border: 2px solid #4da6ff;
    }
    
    /* Success, Info, Warning, Error boxes */
    .stAlert {
        background: rgba(255, 255, 255, 0.95);
        border: 2px solid #4da6ff;
        border-radius: 10px;
    }
    
    /* Text input */
    .stTextInput > div > div > input {
        background: white;
        color: #003366;
        border: 2px solid #4da6ff;
    }
    
    /* Number input */
    .stNumberInput > div > div > input {
        background: white;
        color: #003366;
        border: 2px solid #4da6ff;
    }
    
    /* File uploader */
    .stFileUploader > div > div {
        background: white;
        border: 2px dashed #4da6ff;
    }
    
    .stFileUploader > div > div > small {
        color: #0066cc !important;
    }
    
    /* Checkbox */
    .stCheckbox > label {
        color: #003366 !important;
    }
    
    /* Checkbox di sidebar */
    [data-testid="stSidebar"] .stCheckbox > label {
        color: #FFFFFF !important;
        font-weight: bold !important;
    }
    
    /* Checkbox mark */
    .stCheckbox > div > div {
        border: 2px solid #4da6ff !important;
    }
    
    /* Checkbox di sidebar - mark */
    [data-testid="stSidebar"] .stCheckbox > div > div {
        border: 2px solid #FFFFFF !important;
        background: rgba(255, 255, 255, 0.1) !important;
    }
    
    /* Progress bar */
    .stProgress > div > div > div {
        background: linear-gradient(90deg, #4da6ff 0%, #0073e6 100%);
    }
    
    /* Selectbox di sidebar */
    [data-testid="stSidebar"] .stSelectbox label {
        color: #FFFFFF !important;
        font-weight: bold !important;
    }
    
    [data-testid="stSidebar"] .stSelectbox > div > div {
        background: rgba(255, 255, 255, 0.9) !important;
        border: 2px solid #FFFFFF !important;
        color: #000000 !important;
    }
    
    /* Plotly charts */
    .js-plotly-plot .plotly, .js-plotly-plot .plotly div {
        background: rgba(255, 255, 255, 0.9) !important;
    }
    
    /* Matplotlib figure background */
    .stPlotlyChart, .stPyplot {
        background: rgba(255, 255, 255, 0.9) !important;
        border-radius: 10px;
        padding: 10px;
    }
    
    /* Caption text */
    .stCaption {
        color: #0066cc !important;
    }
    
    /* Divider */
    hr {
        border-color: #4da6ff !important;
        border-width: 2px;
    }
    
    /* Custom scrollbar */
    ::-webkit-scrollbar {
        width: 10px;
    }
    
    ::-webkit-scrollbar-track {
        background: #e6f2ff;
        border-radius: 5px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #4da6ff;
        border-radius: 5px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #0073e6;
    }
    
    /* Card styling untuk parameter */
    .custom-card {
        background: rgba(255, 255, 255, 0.95);
        border: 2px solid #4da6ff;
        border-radius: 10px;
        padding: 15px;
        margin-bottom: 10px;
        box-shadow: 0 4px 6px rgba(77, 166, 255, 0.2);
    }
    
    /* Header dengan efek gradien */
    .blue-gradient-header {
        background: linear-gradient(90deg, #4da6ff 0%, #80bfff 100%);
        color: white !important;
        padding: 10px 20px;
        border-radius: 8px;
        margin-bottom: 20px;
        text-align: center;
    }
    
    /* Styling khusus untuk label parameter di sidebar */
    .sidebar-param-label {
        color: #FFFFFF !important;
        font-weight: bold !important;
        margin-bottom: 5px !important;
        display: block !important;
    }
    
    /* Styling untuk nilai slider di sidebar */
    .sidebar-slider-value {
        color: #FFFFFF !important;
        font-weight: bold !important;
        background: rgba(0, 0, 0, 0.3) !important;
        padding: 2px 8px !important;
        border-radius: 10px !important;
        border: 1px solid rgba(255, 255, 255, 0.3) !important;
    }
    
    /* Preset button styling */
    .preset-button {
        background: linear-gradient(135deg, #66b3ff 0%, #3399ff 100%);
        color: white;
        border: none;
        border-radius: 6px;
        font-weight: bold;
        padding: 8px 12px;
        font-size: 14px;
        box-shadow: 0 2px 4px rgba(0, 115, 230, 0.2);
        width: 100%;
    }
    
    .preset-button:hover {
        background: linear-gradient(135deg, #3399ff 0%, #0066cc 100%);
        box-shadow: 0 4px 6px rgba(0, 115, 230, 0.3);
    }
</style>
"""

st.markdown(blue_sky_css, unsafe_allow_html=True)

# Konfigurasi matplotlib untuk tema Blue Sky
plt.rcParams.update({
    'figure.facecolor': 'white',
    'axes.facecolor': 'white',
    'axes.edgecolor': '#003366',
    'axes.labelcolor': '#003366',
    'text.color': '#003366',
    'xtick.color': '#003366',
    'ytick.color': '#003366',
    'grid.color': '#cce6ff',
    'legend.facecolor': 'white',
    'legend.edgecolor': '#4da6ff',
    'grid.alpha': 0.3
})

# Inisialisasi session state
if 'uploaded_image' not in st.session_state:
    st.session_state.uploaded_image = None
if 'processed_results' not in st.session_state:
    st.session_state.processed_results = None
if 'current_params' not in st.session_state:
    st.session_state.current_params = {}
if 'last_uploaded' not in st.session_state:
    st.session_state.last_uploaded = None
if 'active_preset' not in st.session_state:
    st.session_state.active_preset = "Optimal (Default)"

# Fungsi untuk konversi warna BGR ke RGB
def convert_color_for_matplotlib(color_bgr):
    """Konversi warna dari BGR (OpenCV) ke RGB (Matplotlib)"""
    if len(color_bgr) == 3:
        return (color_bgr[2]/255, color_bgr[1]/255, color_bgr[0]/255)
    return color_bgr

# Fungsi untuk memproses gambar dengan parameter dinamis
def process_image_with_params(image, params):
    """Fungsi utama untuk memproses gambar deteksi kerusakan jalan dengan parameter dinamis"""
    
    # Konversi ke array numpy
    img_array = np.array(image)
    original_height, original_width = img_array.shape[:2]
    
    # Resize jika diperlukan
    if params['resize_enabled']:
        max_dim = params['resize_value']
        scale = min(max_dim / original_width, max_dim / original_height)
        new_width = int(original_width * scale)
        new_height = int(original_height * scale)
        img_array = cv2.resize(img_array, (new_width, new_height))
    
    # 1. PREPROCESSING - Grayscale Conversion
    gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
    
    # 1b. Optional: Gaussian Blur untuk noise reduction
    if params['gaussian_blur'] > 0:
        kernel_size = params['gaussian_blur'] * 2 + 1
        gray = cv2.GaussianBlur(gray, (kernel_size, kernel_size), 0)
    
    # 1c. Optional: Contrast Enhancement
    if params['contrast_alpha'] != 1.0 or params['contrast_beta'] != 0:
        gray = cv2.convertScaleAbs(gray, alpha=params['contrast_alpha'], beta=params['contrast_beta'])
    
    # 2. ADAPTIVE THRESHOLDING
    block_size = params['block_size']
    if block_size % 2 == 0:
        block_size += 1
    
    thresh = cv2.adaptiveThreshold(
        gray, 
        255, 
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C if params['adaptive_method'] == 'Gaussian' else cv2.ADAPTIVE_THRESH_MEAN_C, 
        cv2.THRESH_BINARY_INV if params['threshold_invert'] else cv2.THRESH_BINARY,
        block_size, 
        params['c_value']
    )
    
    # 3. MORPHOLOGY PROCESSING
    # Operasi Closing
    kernel_close = np.ones((params['morph_close_size'], params['morph_close_size']), np.uint8)
    closed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel_close, iterations=params['morph_close_iter'])
    
    # Operasi Opening
    kernel_open = np.ones((params['morph_open_size'], params['morph_open_size']), np.uint8)
    morphed = cv2.morphologyEx(closed, cv2.MORPH_OPEN, kernel_open, iterations=params['morph_open_iter'])
    
    # Optional: Dilasi untuk mempertegas retakan
    if params['dilation_size'] > 0:
        kernel_dilate = np.ones((params['dilation_size'], params['dilation_size']), np.uint8)
        morphed = cv2.dilate(morphed, kernel_dilate, iterations=1)
    
    # 4. EDGE DETECTION (CANNY)
    # Gunakan median untuk auto threshold jika diaktifkan
    if params['canny_auto']:
        median_intensity = np.median(gray)
        lower = int(max(0, (1.0 - params['canny_sigma']) * median_intensity))
        upper = int(min(255, (1.0 + params['canny_sigma']) * median_intensity))
    else:
        lower = params['canny_low']
        upper = params['canny_high']
    
    edges = cv2.Canny(gray, lower, upper, apertureSize=params['canny_aperture'])
    
    # Optional: Edge enhancement
    if params['edge_enhance'] > 0:
        kernel_edge = np.ones((3, 3), np.uint8)
        edges = cv2.dilate(edges, kernel_edge, iterations=params['edge_enhance'])
    
    # 5. MASK FUSION (Threshold + Edge)
    fusion_method = params['fusion_method']
    
    if fusion_method == 'OR':
        fused_mask = cv2.bitwise_or(morphed, edges)
    elif fusion_method == 'AND':
        fused_mask = cv2.bitwise_and(morphed, edges)
    else:  # 'ADD'
        fused_mask = cv2.addWeighted(morphed, params['fusion_weight_thresh'], 
                                     edges, params['fusion_weight_edge'], 0)
    
    # Threshold hasil fusion jika diperlukan
    if fusion_method == 'ADD' or params['fusion_threshold'] > 0:
        _, fused_mask = cv2.threshold(fused_mask, params['fusion_threshold'], 255, cv2.THRESH_BINARY)
    
    # 6. POST-PROCESSING
    # Remove small objects (noise)
    if params['min_object_size'] > 0:
        labeled_array, num_features = ndimage.label(fused_mask)
        sizes = ndimage.sum(fused_mask, labeled_array, range(1, num_features + 1))
        mask_size = sizes < params['min_object_size']
        remove_pixel = mask_size[labeled_array - 1]
        fused_mask[remove_pixel] = 0
    
    # Fill holes
    if params['fill_holes']:
        contours, _ = cv2.findContours(fused_mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
        for cnt in contours:
            cv2.drawContours(fused_mask, [cnt], 0, 255, -1)
    
    # 7. CRACK AREA CALCULATION
    total_pixels = fused_mask.shape[0] * fused_mask.shape[1]
    crack_pixels = np.sum(fused_mask > 0)
    
    # PERBAIKAN: Pastikan crack_pixels tidak lebih dari total_pixels
    crack_pixels = min(crack_pixels, total_pixels)
    
    # Hitung persentase dengan handling division by zero
    if total_pixels > 0:
        crack_area_percentage = (crack_pixels / total_pixels) * 100
    else:
        crack_area_percentage = 0
    
    # Adjust dengan scale factor jika di-resize
    if params['resize_enabled']:
        scale_factor = (original_width * original_height) / (new_width * new_height)
        crack_pixels_original = crack_pixels * scale_factor
        total_pixels_original = original_width * original_height
        if total_pixels_original > 0:
            crack_area_percentage_original = (crack_pixels_original / total_pixels_original) * 100
        else:
            crack_area_percentage_original = 0
    else:
        crack_area_percentage_original = crack_area_percentage
        total_pixels_original = total_pixels
    
    # 8. SEVERITY CLASSIFICATION dengan threshold yang bisa disesuaikan
    # PERBAIKAN PENTING: Validasi threshold - UBAH RANGE MENJADI 0-100%
    threshold_ringan = max(0.01, params.get('threshold_ringan', 1.0))  # Minimal 0.01%
    threshold_sedang = max(threshold_ringan + 0.01, params.get('threshold_sedang', 10.0))  # Harus > ringan, default 10%
    
    # Logika klasifikasi yang benar
    if crack_area_percentage_original < threshold_ringan:
        severity = "Ringan"
        color_bgr = (0, 255, 0)  # Hijau (BGR format)
        severity_level = 1
    elif crack_area_percentage_original < threshold_sedang:
        severity = "Sedang"
        color_bgr = (0, 165, 255)  # Oranye (BGR format)
        severity_level = 2
    else:
        severity = "Berat"
        color_bgr = (0, 0, 255)  # Merah (BGR format)
        severity_level = 3
    
    # Konversi warna untuk matplotlib
    color_rgb = convert_color_for_matplotlib(color_bgr)
    
    # 9. VISUALIZATION & MAPPING
    # Kontur overlay
    contours, hierarchy = cv2.findContours(fused_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # Buat overlay dengan warna berbeda berdasarkan ukuran kontur
    overlay = img_array.copy()
    for contour in contours:
        area = cv2.contourArea(contour)
        if area > params['min_contour_area']:
            # Warna berdasarkan area
            if area > params['large_contour_threshold']:
                contour_color = (255, 0, 0)  # Biru untuk kontur besar
            else:
                contour_color = (0, 255, 0)  # Hijau untuk kontur kecil
            cv2.drawContours(overlay, [contour], -1, contour_color, params['contour_thickness'])
    
    # Tambahkan bounding box untuk kontur besar
    if params['show_bounding_box']:
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > params['large_contour_threshold']:
                x, y, w, h = cv2.boundingRect(contour)
                cv2.rectangle(overlay, (x, y), (x + w, y + h), (255, 255, 0), 2)
    
    # Buat visualisasi dengan heatmap
    heatmap = cv2.applyColorMap(fused_mask, params['colormap'])
    heatmap_overlay = cv2.addWeighted(img_array, 1 - params['heatmap_alpha'], 
                                      heatmap, params['heatmap_alpha'], 0)
    
    # Tambahkan text informasi pada gambar
    if params['show_text_overlay']:
        font = cv2.FONT_HERSHEY_SIMPLEX
        cv2.putText(overlay, f"Severity: {severity}", (10, 30), font, 0.7, color_bgr, 2)
        cv2.putText(overlay, f"Area: {crack_area_percentage_original:.2f}%", (10, 60), font, 0.7, color_bgr, 2)
        cv2.putText(heatmap_overlay, f"Severity: {severity}", (10, 30), font, 0.7, color_bgr, 2)
    
    return {
        'original': img_array,
        'gray': gray,
        'thresh': thresh,
        'morphed': morphed,
        'edges': edges,
        'fused_mask': fused_mask,
        'overlay': overlay,
        'heatmap': heatmap_overlay,
        'contours': contours,
        'crack_area_percentage': crack_area_percentage_original,
        'severity': severity,
        'severity_level': severity_level,
        'severity_color': color_rgb,
        'severity_color_bgr': color_bgr,
        'crack_pixels': crack_pixels_original if params['resize_enabled'] else crack_pixels,
        'total_pixels': original_width * original_height,
        'params_used': params,
        'threshold_ringan_used': threshold_ringan,
        'threshold_sedang_used': threshold_sedang
    }

# Fungsi untuk membuat diagram analisis dengan tema Blue Sky
def create_analysis_diagrams(results, params):
    """Membuat diagram analisis untuk hasil deteksi"""
    
    # Konfigurasi warna untuk tema Blue Sky
    bg_color = 'white'
    text_color = '#003366'
    grid_color = '#cce6ff'
    accent_color = '#4da6ff'
    
    # Buat figure dengan 2 baris dan 3 kolom (total 6 diagram)
    fig = plt.figure(figsize=(15, 10), facecolor=bg_color)
    
    # 1. PIE CHART - Distribusi Area Kerusakan
    ax1 = plt.subplot(2, 3, 1)
    labels = ['Area Kerusakan', 'Area Baik']
    sizes = [results['crack_area_percentage'], max(0.1, 100 - results['crack_area_percentage'])]
    colors = ['#FF6B6B', '#51CF66']
    explode = (0.1, 0)
    
    wedges, texts, autotexts = ax1.pie(sizes, explode=explode, labels=labels, colors=colors,
           autopct='%1.2f%%', shadow=True, startangle=90)
    
    # Atur warna teks
    for text in texts:
        text.set_color(text_color)
    for autotext in autotexts:
        autotext.set_color(text_color)
        autotext.set_weight('bold')
    
    ax1.set_title('Distribusi Area Jalan', color=text_color, fontweight='bold')
    ax1.set_aspect('equal')
    
    # 2. BAR CHART - Severity Indicator
    ax2 = plt.subplot(2, 3, 2)
    current_value = results['crack_area_percentage']
    
    # PERBAIKAN: Gunakan threshold yang valid dari params
    threshold_ringan = max(0.01, params.get('threshold_ringan', 1.0))
    threshold_sedang = max(threshold_ringan + 0.01, params.get('threshold_sedang', 10.0))
    
    # PERBAIKAN: Buat background gradient dengan range 0-100%
    x = np.linspace(0, 100, 100)
    ax2.fill_between(x, -0.25, 0.25, where=(x < threshold_ringan), 
                     color='#e6f7ff', alpha=0.7, label='Ringan')
    ax2.fill_between(x, -0.25, 0.25, where=((x >= threshold_ringan) & (x < threshold_sedang)), 
                     color='#cceeff', alpha=0.7, label='Sedang')
    ax2.fill_between(x, -0.25, 0.25, where=(x >= threshold_sedang), 
                     color='#b3e6ff', alpha=0.7, label='Berat')
    
    # Bar untuk nilai saat ini
    ax2.barh(0, current_value, color=accent_color, height=0.3, alpha=0.9, edgecolor='#003366')
    ax2.set_xlim(0, 100)
    ax2.set_ylim(-0.5, 0.5)
    
    # Tambahkan garis threshold
    ax2.axvline(x=threshold_ringan, 
               color='#4da6ff', linestyle='--', alpha=0.8, linewidth=2, 
               label=f'Ringan ({threshold_ringan:.2f}%)')
    ax2.axvline(x=threshold_sedang, 
               color='#0073e6', linestyle='--', alpha=0.8, linewidth=2,
               label=f'Sedang ({threshold_sedang:.2f}%)')
    
    ax2.set_xlabel('Area Kerusakan (%)', color=text_color)
    ax2.set_title('Posisi dalam Skala Keparahan', color=text_color, fontweight='bold')
    ax2.legend(facecolor=bg_color, edgecolor=accent_color, labelcolor=text_color)
    ax2.tick_params(colors=text_color)
    ax2.set_facecolor(bg_color)
    
    # Frame styling
    for spine in ax2.spines.values():
        spine.set_color(accent_color)
        spine.set_linewidth(2)
    
    # Tambahkan label nilai
    label_color = text_color
    if current_value < 99:
        ax2.text(current_value + 1, 0, f'{current_value:.2f}%', 
                va='center', color=label_color, fontweight='bold', fontsize=11)
    else:
        ax2.text(current_value - 1, 0, f'{current_value:.2f}%', 
                va='center', ha='right', color=label_color, fontweight='bold', fontsize=11)
    
    # 3. PARAMETER IMPACT CHART
    ax3 = plt.subplot(2, 3, 3)
    important_params = {
        'Block Size': params['block_size'] / 51,
        'C Value': (params['c_value'] + 10) / 30,
        'Min Object': params['min_object_size'] / 500,
    }
    
    # Tambahkan parameter Canny berdasarkan mode
    if params['canny_auto']:
        important_params['Canny Sigma'] = params['canny_sigma']
    else:
        important_params['Canny Low'] = params['canny_low'] / 100
    
    param_names = list(important_params.keys())
    param_values = list(important_params.values())
    
    # Gradient color based on values
    colors_bars = plt.cm.Blues(param_values)
    bars = ax3.barh(param_names, param_values, color=colors_bars, alpha=0.9, edgecolor=accent_color)
    ax3.set_xlim(0, 1)
    ax3.set_title('Parameter Setting (Normalized)', color=text_color, fontweight='bold')
    ax3.tick_params(colors=text_color)
    ax3.set_facecolor(bg_color)
    
    # Tambahkan nilai pada bar
    for bar, value in zip(bars, param_values):
        width = bar.get_width()
        ax3.text(width + 0.01, bar.get_y() + bar.get_height()/2, 
                f'{value:.2f}', va='center', color=text_color, fontweight='bold')
    
    # Frame styling
    for spine in ax3.spines.values():
        spine.set_color(accent_color)
        spine.set_linewidth(2)
    
    # 4. CONTOUR SIZE DISTRIBUTION
    ax4 = plt.subplot(2, 3, 4)
    if results['contours'] and len(results['contours']) > 0:
        contour_areas = [cv2.contourArea(c) for c in results['contours']]
        if contour_areas:
            ax4.hist(contour_areas, bins=min(20, len(contour_areas)), 
                    edgecolor=accent_color, alpha=0.7, color='#4da6ff')
            ax4.set_xlabel('Contour Area (pixels)', color=text_color)
            ax4.set_ylabel('Frequency', color=text_color)
            ax4.set_title(f'Distribusi Ukuran Kontur (n={len(contour_areas)})', color=text_color, fontweight='bold')
            
            # Tambahkan statistik
            mean_area = np.mean(contour_areas)
            max_area = np.max(contour_areas)
            ax4.axvline(x=mean_area, color='#0073e6', linestyle='--', 
                       alpha=0.8, linewidth=2, label=f'Mean: {mean_area:.1f}')
            ax4.axvline(x=max_area, color='#003366', linestyle='--', 
                       alpha=0.8, linewidth=2, label=f'Max: {max_area:.1f}')
            ax4.legend(facecolor=bg_color, edgecolor=accent_color, labelcolor=text_color)
            ax4.tick_params(colors=text_color)
            ax4.set_facecolor(bg_color)
            
            # Grid
            ax4.grid(True, alpha=0.2, color=grid_color)
    else:
        ax4.text(0.5, 0.5, 'No contours found', 
                horizontalalignment='center', verticalalignment='center',
                transform=ax4.transAxes, color=text_color, fontsize=12)
        ax4.set_title('Distribusi Ukuran Kontur', color=text_color, fontweight='bold')
        ax4.set_facecolor(bg_color)
    
    # Frame styling
    for spine in ax4.spines.values():
        spine.set_color(accent_color)
        spine.set_linewidth(2)
    
    # 5. SEVERITY COMPARISON CHART
    ax5 = plt.subplot(2, 3, 5)
    
    # PERBAIKAN: Gunakan threshold yang valid dengan range 0-100%
    threshold_ringan = max(0.01, params.get('threshold_ringan', 1.0))
    threshold_sedang = max(threshold_ringan + 0.01, params.get('threshold_sedang', 10.0))
    
    severity_data = {
        'Ringan': {'max': threshold_ringan, 'color': '#99ccff'},
        'Sedang': {'max': threshold_sedang - threshold_ringan, 'color': '#4da6ff'},
        'Berat': {'max': max(0.1, 100 - threshold_sedang), 'color': '#0073e6'}
    }
    
    categories = list(severity_data.keys())
    ranges = [severity_data[cat]['max'] for cat in categories]
    colors = [severity_data[cat]['color'] for cat in categories]
    
    bars = ax5.bar(categories, ranges, color=colors, alpha=0.9, edgecolor=accent_color, linewidth=2)
    ax5.set_ylabel('Area Range (%)', color=text_color)
    ax5.set_title('Rentang Kategori Keparahan', color=text_color, fontweight='bold')
    ax5.tick_params(colors=text_color)
    ax5.set_facecolor(bg_color)
    
    # Tambahkan nilai pada bar
    for bar, value in zip(bars, ranges):
        height = bar.get_height()
        ax5.text(bar.get_x() + bar.get_width()/2., height,
                f'{value:.1f}%', ha='center', va='bottom', 
                color=text_color, fontweight='bold')
    
    # Tandai posisi saat ini
    current_cat = results['severity']
    if current_cat in categories:
        cat_idx = categories.index(current_cat)
        ax5.plot(cat_idx, results['crack_area_percentage'], 'wo', markersize=12,
                markeredgecolor='#003366', markeredgewidth=2,
                label=f'Saat ini: {results["crack_area_percentage"]:.2f}%')
        ax5.legend(facecolor=bg_color, edgecolor=accent_color, labelcolor=text_color)
    else:
        # Jika kategori tidak ditemukan, tampilkan di tengah
        ax5.text(1, results['crack_area_percentage'], f'{results["crack_area_percentage"]:.2f}%', 
                ha='center', color=text_color, fontweight='bold')
    
    # Frame styling
    for spine in ax5.spines.values():
        spine.set_color(accent_color)
        spine.set_linewidth(2)
    
    # 6. PROCESSING METRICS
    ax6 = plt.subplot(2, 3, 6)
    metrics = {
        'Total Pixels': results['total_pixels'],
        'Crack Pixels': results['crack_pixels'],
        'Contour Count': len(results['contours']),
        'Avg Contour Size': np.mean([cv2.contourArea(c) for c in results['contours']]) if results['contours'] else 0
    }
    
    metric_names = list(metrics.keys())
    metric_values = list(metrics.values())
    
    # Normalize values untuk visualisasi
    max_val = max(metric_values) if metric_values else 1
    normalized_values = [v/max_val for v in metric_values]
    
    # Color map untuk bars
    colors_metrics = plt.cm.Blues(normalized_values)
    bars = ax6.barh(metric_names, normalized_values, color=colors_metrics, alpha=0.9, edgecolor=accent_color)
    ax6.set_xlim(0, 1)
    ax6.set_title('Processing Metrics (Normalized)', color=text_color, fontweight='bold')
    ax6.tick_params(colors=text_color)
    ax6.set_facecolor(bg_color)
    
    # Tambahkan nilai asli
    for bar, value, norm_value in zip(bars, metric_values, normalized_values):
        width = bar.get_width()
        display_value = f'{value:,.0f}' if value > 100 else f'{value:.1f}'
        ax6.text(width + 0.01, bar.get_y() + bar.get_height()/2, 
                display_value, va='center', color=text_color, fontweight='bold')
    
    # Frame styling
    for spine in ax6.spines.values():
        spine.set_color(accent_color)
        spine.set_linewidth(2)
    
    plt.tight_layout()
    return fig

# Menu Home dengan tema Blue Sky - VERSI YANG DIPERBAIKI
def show_home():
    st.markdown('<div class="blue-gradient-header"><h1>🛣️ Deteksi Kerusakan Jalan</h1></div>', unsafe_allow_html=True)
    
    # Hero section dengan gradient
    hero_html = """
    <div style="
        background: linear-gradient(135deg, #4da6ff 0%, #0073e6 100%);
        padding: 30px;
        border-radius: 15px;
        color: white;
        margin-bottom: 30px;
        text-align: center;
        box-shadow: 0 8px 16px rgba(77, 166, 255, 0.3);
    ">
        <h1 style="color: white; margin-bottom: 10px;">Sistem Deteksi Kerusakan Jalan Cerdas</h1>
        <p style="font-size: 18px; opacity: 0.9; margin-bottom: 0;">
            Menggunakan teknologi <strong>Computer Vision</strong> dan <strong>Image Processing</strong> untuk mendeteksi 
            kerusakan jalan secara otomatis dengan akurasi tinggi
        </p>
    </div>
    """
    st.markdown(hero_html, unsafe_allow_html=True)
    
    # 3 Kolom fitur utama
    st.subheader("🎯 Fitur Utama")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        feature_html = """
        <div class="custom-card" style="height: 100%;">
            <div style="text-align: center; margin-bottom: 15px;">
                <span style="font-size: 40px;">🔍</span>
            </div>
            <h4 style="color: #0073e6; text-align: center;">Deteksi Multi-Jenis</h4>
            <ul style="color: #003366;">
                <li>Retakan halus & besar</li>
                <li>Lubang kecil & besar</li>
                <li>Kerusakan permukaan</li>
                <li>Berbagai tekstur jalan</li>
            </ul>
        </div>
        """
        st.markdown(feature_html, unsafe_allow_html=True)
    
    with col2:
        feature_html = """
        <div class="custom-card" style="height: 100%;">
            <div style="text-align: center; margin-bottom: 15px;">
                <span style="font-size: 40px;">📊</span>
            </div>
            <h4 style="color: #0073e6; text-align: center;">Analisis Lengkap</h4>
            <ul style="color: #003366;">
                <li>Klasifikasi tingkat keparahan</li>
                <li>6 jenis diagram analisis</li>
                <li>Parameter lengkap setiap pipeline</li>
                <li>Batch processing</li>
            </ul>
        </div>
        """
        st.markdown(feature_html, unsafe_allow_html=True)
    
    with col3:
        feature_html = """
        <div class="custom-card" style="height: 100%;">
            <div style="text-align: center; margin-bottom: 15px;">
                <span style="font-size: 40px;">⚙️</span>
            </div>
            <h4 style="color: #0073e6; text-align: center;">Kontrol Penuh</h4>
            <ul style="color: #003366;">
                <li>Preset untuk target spesifik</li>
                <li>Slider parameter lengkap</li>
                <li>Visualisasi setiap tahap</li>
                <li>Ekspor hasil lengkap</li>
            </ul>
        </div>
        """
        st.markdown(feature_html, unsafe_allow_html=True)
    
    # Diagram analisis dengan preview visual
    st.subheader("📈 Diagram Analisis yang Dihasilkan")
    
    diagram_cols = st.columns(3)
    
    diagram_data = [
        {
            "title": "Pie Chart Distribusi",
            "desc": "Area kerusakan vs area baik",
            "color": "#4da6ff",
            "icon": "📊"
        },
        {
            "title": "Skala Keparahan",
            "desc": "Posisi dalam kategori Ringan-Sedang-Berat",
            "color": "#3399ff",
            "icon": "📈"
        },
        {
            "title": "Parameter Impact",
            "desc": "Visualisasi parameter yang digunakan",
            "color": "#0073e6",
            "icon": "🎛️"
        },
        {
            "title": "Distribusi Kontur",
            "desc": "Histogram ukuran kontur yang terdeteksi",
            "color": "#4da6ff",
            "icon": "📏"
        },
        {
            "title": "Rentang Kategori",
            "desc": "Perbandingan rentang severity",
            "color": "#3399ff",
            "icon": "📋"
        },
        {
            "title": "Processing Metrics",
            "desc": "Metrik pemrosesan gambar",
            "color": "#0073e6",
            "icon": "⚡"
        }
    ]
    
    for i, diagram in enumerate(diagram_data):
        col = diagram_cols[i % 3]
        with col:
            diagram_html = f"""
            <div class="custom-card" style="margin-bottom: 15px; border-left: 5px solid {diagram['color']};">
                <div style="display: flex; align-items: center; margin-bottom: 10px;">
                    <span style="font-size: 24px; margin-right: 10px;">{diagram['icon']}</span>
                    <h4 style="color: #003366; margin: 0;">{diagram['title']}</h4>
                </div>
                <p style="color: #0066cc; margin: 0; font-size: 14px;">{diagram['desc']}</p>
            </div>
            """
            st.markdown(diagram_html, unsafe_allow_html=True)
    
    # Panduan Cepat dengan layout yang lebih menarik
    st.subheader("🚀 Panduan Cepat")
    
    guide_cols = st.columns(2)
    
    with guide_cols[0]:
        guide_html = """
        <div class="custom-card">
            <h4 style="color: #0073e6;">📥 Upload Gambar</h4>
            <ol style="color: #003366;">
                <li>Klik menu <strong>Detection</strong> di sidebar</li>
                <li>Upload gambar jalan (JPG, PNG, BMP)</li>
                <li>Gambar akan diproses secara otomatis</li>
                <li>Hasil langsung ditampilkan real-time</li>
            </ol>
        </div>
        """
        st.markdown(guide_html, unsafe_allow_html=True)
    
    with guide_cols[1]:
        guide_html = """
        <div class="custom-card">
            <h4 style="color: #0073e6;">⚙️ Optimasi Parameter</h4>
            <ol style="color: #003366;">
                <li>Gunakan <strong>Quick Presets</strong> di sidebar</li>
                <li>Atur parameter spesifik di setiap expander</li>
                <li>Perhatikan hasil di setiap tahap pipeline</li>
                <li>Download hasil untuk laporan</li>
            </ol>
        </div>
        """
        st.markdown(guide_html, unsafe_allow_html=True)
    
    # Preset yang tersedia
    st.subheader("🎯 Preset yang Tersedia")
    
    preset_data = [
        {
            "name": "Retakan Halus",
            "desc": "Optimal untuk retakan kecil dan halus",
            "icon": "🕸️",
            "tip": "Gunakan untuk jalan aspal dengan retakan mikro"
        },
        {
            "name": "Lubang Kecil",
            "desc": "Deteksi lubang dengan area kecil",
            "icon": "🕳️",
            "tip": "Cocok untuk pothole dengan diameter < 30cm"
        },
        {
            "name": "Lubang Besar",
            "desc": "Fokus pada kerusakan area besar",
            "icon": "🚧",
            "tip": "Untuk kerusakan struktural yang signifikan"
        },
        {
            "name": "Kerusakan Permukaan",
            "desc": "Deteksi kerusakan tekstur permukaan",
            "icon": "🏚️",
            "tip": "Untuk aus permukaan dan weathering"
        }
    ]
    
    preset_cols = st.columns(4)
    
    for i, preset in enumerate(preset_data):
        with preset_cols[i]:
            preset_html = f"""
            <div class="custom-card" style="text-align: center; height: 100%;">
                <div style="font-size: 30px; margin-bottom: 10px;">{preset['icon']}</div>
                <h5 style="color: #0073e6; margin-bottom: 5px;">{preset['name']}</h5>
                <p style="color: #003366; font-size: 12px; margin-bottom: 8px;">{preset['desc']}</p>
                <div style="
                    background: rgba(77, 166, 255, 0.1);
                    padding: 5px;
                    border-radius: 5px;
                    border-left: 3px solid #4da6ff;
                ">
                    <p style="color: #0066cc; font-size: 11px; margin: 0;">💡 {preset['tip']}</p>
                </div>
            </div>
            """
            st.markdown(preset_html, unsafe_allow_html=True)
    
    # Call to Action
    st.markdown("---")
    
    cta_html = """
    <div style="
        background: linear-gradient(135deg, #e6f2ff 0%, #cce6ff 100%);
        padding: 20px;
        border-radius: 10px;
        border: 2px solid #4da6ff;
        text-align: center;
        margin-top: 30px;
    ">
        <h3 style="color: #003366; margin-bottom: 10px;">🚀 Siap Memulai Deteksi?</h3>
        <p style="color: #0066cc; margin-bottom: 20px;">
            Pilih menu <strong>"Detection"</strong> di sidebar untuk mulai menganalisis gambar jalan
        </p>
        <div style="
            display: inline-block;
            background: linear-gradient(135deg, #4da6ff 0%, #0073e6 100%);
            color: white;
            padding: 10px 25px;
            border-radius: 8px;
            font-weight: bold;
            margin: 10px;
        ">
            🔍 Mulai Deteksi
        </div>
    </div>
    """
    st.markdown(cta_html, unsafe_allow_html=True)
    
    # Informasi Teknis
    with st.expander("ℹ️ Informasi Teknis", expanded=False):
        tech_info = """
        <div class="custom-card">
            <h4 style="color: #0073e6;">Teknologi yang Digunakan</h4>
            
            <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 15px; margin-top: 15px;">
                <div style="
                    background: rgba(77, 166, 255, 0.1);
                    padding: 10px;
                    border-radius: 8px;
                    border-left: 4px solid #4da6ff;
                ">
                    <strong style="color: #003366;">Computer Vision</strong>
                    <p style="color: #0066cc; margin: 5px 0 0 0; font-size: 13px;">
                        OpenCV untuk processing gambar dan deteksi objek
                    </p>
                </div>
                
                <div style="
                    background: rgba(77, 166, 255, 0.1);
                    padding: 10px;
                    border-radius: 8px;
                    border-left: 4px solid #3399ff;
                ">
                    <strong style="color: #003366;">Image Processing</strong>
                    <p style="color: #0066cc; margin: 5px 0 0 0; font-size: 13px;">
                        Adaptive thresholding, morphology, edge detection
                    </p>
                </div>
                
                <div style="
                    background: rgba(77, 166, 255, 0.1);
                    padding: 10px;
                    border-radius: 8px;
                    border-left: 4px solid #0073e6;
                ">
                    <strong style="color: #003366;">Data Visualization</strong>
                    <p style="color: #0066cc; margin: 5px 0 0 0; font-size: 13px;">
                        Matplotlib & Plotly untuk diagram dan grafik
                    </p>
                </div>
                
                <div style="
                    background: rgba(77, 166, 255, 0.1);
                    padding: 10px;
                    border-radius: 8px;
                    border-left: 4px solid #4da6ff;
                ">
                    <strong style="color: #003366;">Web Interface</strong>
                    <p style="color: #0066cc; margin: 5px 0 0 0; font-size: 13px;">
                        Streamlit untuk antarmuka interaktif
                    </p>
                </div>
            </div>
            
            <div style="margin-top: 20px; padding-top: 15px; border-top: 1px solid #cce6ff;">
                <p style="color: #003366; margin: 0;">
                    <strong>Spesifikasi Rekomendasi:</strong><br>
                    • CPU: 2+ cores<br>
                    • RAM: 4GB+<br>
                    • Browser: Chrome/Firefox terbaru<br>
                    • Koneksi: Stabil untuk upload gambar
                </p>
            </div>
        </div>
        """
        st.markdown(tech_info, unsafe_allow_html=True)

# Fungsi untuk membuat sidebar parameter dengan tema Blue Sky
def create_sidebar_params():
    """Membuat sidebar dengan parameter slider untuk setiap pipeline"""
    
    st.sidebar.markdown('<div class="blue-gradient-header" style="padding:10px;"><h3 style="margin:0;">⚙️ Parameter Pipeline</h3></div>', unsafe_allow_html=True)
    
    # Default parameters OPTIMAL untuk deteksi jalan
    default_params = {
        # Preprocessing - Disesuaikan untuk gambar jalan
        'resize_enabled': True,
        'resize_value': 1024,  # Optimal untuk detail retakan
        'gaussian_blur': 2,    # Sedikit lebih tinggi untuk noise reduction
        'contrast_alpha': 1.3, # Meningkatkan kontras untuk retakan
        'contrast_beta': 15,   # Sedikit brightness
        
        # Adaptive Thresholding - Disesuaikan
        'adaptive_method': 'Gaussian',
        'block_size': 21,      # Lebih besar untuk area jalan yang luas
        'c_value': 3,          # Sesuai untuk tekstur jalan
        'threshold_invert': True,  # Untuk retakan gelap di jalan terang
        
        # Morphology Processing - Disesuaikan
        'morph_close_size': 4,  # Menghubungkan retakan yang terputus
        'morph_close_iter': 2,  # Iterasi untuk retakan panjang
        'morph_open_size': 2,   # Menghilangkan noise kecil
        'morph_open_iter': 1,
        'dilation_size': 2,     # Mempertegas retakan halus
        
        # Edge Detection - Disesuaikan untuk retakan
        'canny_auto': True,
        'canny_sigma': 0.25,    # Lebih sensitif untuk retakan halus
        'canny_low': 25,
        'canny_high': 90,
        'canny_aperture': 3,
        'edge_enhance': 2,      # Meningkatkan edge retakan
        
        # Mask Fusion - Disesuaikan
        'fusion_method': 'OR',   # Gabungkan threshold dan edge
        'fusion_weight_thresh': 0.6,
        'fusion_weight_edge': 0.4,
        'fusion_threshold': 100,
        
        # Post-processing - Disesuaikan
        'min_object_size': 50,   # Filter noise kecil
        'fill_holes': True,      # Isi lubang kecil
        
        # Classification - Disesuaikan untuk jalan
        'threshold_ringan': 1.0,    # < 1% area = ringan
        'threshold_sedang': 10.0,   # < 10% area = sedang
        
        # Visualization - Disesuaikan
        'min_contour_area': 30,     # Minimal area kontur yang ditampilkan
        'large_contour_threshold': 500,  # Kontur besar untuk lubang
        'contour_thickness': 2,
        'show_bounding_box': True,  # Tampilkan bbox untuk lubang besar
        'colormap': cv2.COLORMAP_JET,
        'colormap_name': 'JET',
        'heatmap_alpha': 0.4,       # Sedikit lebih transparan
        'show_text_overlay': True
    }
    
    # Initialize session state jika belum ada
    if 'current_params' not in st.session_state or not st.session_state.current_params:
        st.session_state.current_params = default_params.copy()
    
    # TAMBAHKAN PRESET QUICK SETTINGS
    st.sidebar.markdown('<div class="sidebar-param-label">⚡ Quick Presets</div>', unsafe_allow_html=True)
    
    preset_cols = st.sidebar.columns(2)
    
    with preset_cols[0]:
        if st.button("🔄 Reset", use_container_width=True, key="preset_reset"):
            st.session_state.current_params = default_params.copy()
            st.session_state.active_preset = "Optimal (Default)"
            st.rerun()
    
    with preset_cols[1]:
        if st.button("📊 Optimal", use_container_width=True, key="preset_optimal"):
            # Parameter optimal untuk deteksi jalan umum
            optimal_params = default_params.copy()
            st.session_state.current_params = optimal_params
            st.session_state.active_preset = "Optimal (Default)"
            st.rerun()
    
    # TAMBAHKAN TARGET PRESETS
    st.sidebar.markdown('<div class="sidebar-param-label">🎯 Target Kerusakan</div>', unsafe_allow_html=True)
    
    preset_options = ["Pilih Preset", "Retakan Halus", "Lubang Kecil", "Lubang Besar", "Kerusakan Permukaan"]
    
    selected_preset = st.sidebar.selectbox(
        "",
        preset_options,
        index=0,
        key="preset_select"
    )
    
    # Terapkan preset jika dipilih
    if selected_preset != "Pilih Preset" and selected_preset != st.session_state.active_preset:
        presets = {
            "Retakan Halus": {
                'gaussian_blur': 1,
                'contrast_alpha': 1.5,
                'block_size': 17,
                'c_value': 2,
                'canny_sigma': 0.2,
                'edge_enhance': 3,
                'min_object_size': 20,
                'min_contour_area': 10,
                'fusion_threshold': 80,
                'large_contour_threshold': 200
            },
            "Lubang Kecil": {
                'gaussian_blur': 3,
                'contrast_alpha': 1.2,
                'block_size': 25,
                'c_value': 5,
                'canny_sigma': 0.3,
                'min_object_size': 100,
                'min_contour_area': 50,
                'fill_holes': True,
                'large_contour_threshold': 300,
                'show_bounding_box': True
            },
            "Lubang Besar": {
                'gaussian_blur': 4,
                'contrast_alpha': 1.1,
                'block_size': 31,
                'c_value': 7,
                'min_object_size': 500,
                'min_contour_area': 100,
                'show_bounding_box': True,
                'large_contour_threshold': 1000,
                'fill_holes': True
            },
            "Kerusakan Permukaan": {
                'gaussian_blur': 2,
                'contrast_alpha': 1.4,
                'block_size': 35,
                'c_value': 4,
                'canny_sigma': 0.25,
                'min_object_size': 30,
                'min_contour_area': 20,
                'fusion_method': 'AND',
                'edge_enhance': 1
            }
        }
        
        if selected_preset in presets:
            # Update parameter sesuai preset
            for key, value in presets[selected_preset].items():
                if key in st.session_state.current_params:
                    st.session_state.current_params[key] = value
            st.session_state.active_preset = selected_preset
            st.sidebar.success(f"✅ Preset '{selected_preset}' diterapkan!")
    
    # Tampilkan preset aktif
    if st.session_state.active_preset != "Optimal (Default)":
        st.sidebar.markdown(f'<div class="sidebar-slider-value">🎯 Preset Aktif: {st.session_state.active_preset}</div>', unsafe_allow_html=True)
    
    st.sidebar.markdown("---")
    
    # Ekspander untuk setiap tahap pipeline
    with st.sidebar.expander("📐 1. PREPROCESSING", expanded=False):
        st.markdown('<div class="sidebar-param-label">Enable Resize</div>', unsafe_allow_html=True)
        st.session_state.current_params['resize_enabled'] = st.checkbox(
            "", 
            value=st.session_state.current_params['resize_enabled'],
            help="Resize gambar untuk mempercepat pemrosesan",
            key="resize_checkbox"
        )
        
        st.markdown('<div class="sidebar-param-label">Max Dimension</div>', unsafe_allow_html=True)
        st.session_state.current_params['resize_value'] = st.slider(
            "", 
            256, 2048, st.session_state.current_params['resize_value'],
            help="Ukuran maksimum dimensi gambar (lebar/tinggi)",
            key="resize_slider"
        )
        
        st.markdown('<div class="sidebar-param-label">Gaussian Blur</div>', unsafe_allow_html=True)
        st.session_state.current_params['gaussian_blur'] = st.slider(
            "", 
            0, 5, st.session_state.current_params['gaussian_blur'],
            help="Kernel size untuk Gaussian blur (0 = disabled)",
            key="blur_slider"
        )
        
        col_alpha, col_beta = st.columns(2)
        with col_alpha:
            st.markdown('<div class="sidebar-param-label">Contrast</div>', unsafe_allow_html=True)
            st.session_state.current_params['contrast_alpha'] = st.slider(
                "", 0.5, 3.0, st.session_state.current_params['contrast_alpha'], 0.1,
                help="Gain/contrast multiplier",
                key="alpha_slider"
            )
        with col_beta:
            st.markdown('<div class="sidebar-param-label">Brightness</div>', unsafe_allow_html=True)
            st.session_state.current_params['contrast_beta'] = st.slider(
                "", -50, 50, st.session_state.current_params['contrast_beta'],
                help="Brightness offset",
                key="beta_slider"
            )
    
    with st.sidebar.expander("🎯 2. ADAPTIVE THRESHOLDING", expanded=False):
        st.markdown('<div class="sidebar-param-label">Adaptive Method</div>', unsafe_allow_html=True)
        st.session_state.current_params['adaptive_method'] = st.selectbox(
            "", 
            ["Gaussian", "Mean"], 
            index=0 if st.session_state.current_params['adaptive_method'] == 'Gaussian' else 1,
            help="Metode perhitungan threshold",
            key="method_select"
        )
        
        st.markdown('<div class="sidebar-param-label">Block Size</div>', unsafe_allow_html=True)
        st.session_state.current_params['block_size'] = st.slider(
            "", 3, 51, st.session_state.current_params['block_size'], step=2,
            help="Ukuran area neighbourhood untuk threshold calculation",
            key="block_slider"
        )
        
        st.markdown('<div class="sidebar-param-label">C Value</div>', unsafe_allow_html=True)
        st.session_state.current_params['c_value'] = st.slider(
            "", -10, 20, st.session_state.current_params['c_value'],
            help="Konstanta yang dikurangi dari mean",
            key="cvalue_slider"
        )
        
        st.markdown('<div class="sidebar-param-label">Invert Threshold</div>', unsafe_allow_html=True)
        st.session_state.current_params['threshold_invert'] = st.checkbox(
            "", 
            value=st.session_state.current_params['threshold_invert'],
            help="Untuk deteksi objek gelap di background terang",
            key="invert_checkbox"
        )
    
    with st.sidebar.expander("🔄 3. MORPHOLOGY PROCESSING", expanded=False):
        col_close, col_open = st.columns(2)
        with col_close:
            st.markdown('<div class="sidebar-param-label" style="color:#FFFFFF; font-size:14px;">Closing</div>', unsafe_allow_html=True)
            st.markdown('<div class="sidebar-param-label">Size</div>', unsafe_allow_html=True)
            st.session_state.current_params['morph_close_size'] = st.slider(
                "", 1, 15, st.session_state.current_params['morph_close_size'],
                help="Ukernel kernel untuk operasi closing",
                key="close_size_slider"
            )
            st.markdown('<div class="sidebar-param-label">Iterations</div>', unsafe_allow_html=True)
            st.session_state.current_params['morph_close_iter'] = st.slider(
                "", 1, 5, st.session_state.current_params['morph_close_iter'],
                help="Jumlah iterasi closing",
                key="close_iter_slider"
            )
        
        with col_open:
            st.markdown('<div class="sidebar-param-label" style="color:#FFFFFF; font-size:14px;">Opening</div>', unsafe_allow_html=True)
            st.markdown('<div class="sidebar-param-label">Size</div>', unsafe_allow_html=True)
            st.session_state.current_params['morph_open_size'] = st.slider(
                "", 1, 15, st.session_state.current_params['morph_open_size'],
                help="Ukuran kernel untuk operasi opening",
                key="open_size_slider"
            )
            st.markdown('<div class="sidebar-param-label">Iterations</div>', unsafe_allow_html=True)
            st.session_state.current_params['morph_open_iter'] = st.slider(
                "", 1, 5, st.session_state.current_params['morph_open_iter'],
                help="Jumlah iterasi opening",
                key="open_iter_slider"
            )
        
        st.markdown('<div class="sidebar-param-label">Dilation Size</div>', unsafe_allow_html=True)
        st.session_state.current_params['dilation_size'] = st.slider(
            "", 0, 5, st.session_state.current_params['dilation_size'],
            help="Ukuran kernel untuk dilation (0 = disabled)",
            key="dilation_slider"
        )
    
    with st.sidebar.expander("🔍 4. EDGE DETECTION (CANNY)", expanded=False):
        st.markdown('<div class="sidebar-param-label">Auto Threshold</div>', unsafe_allow_html=True)
        st.session_state.current_params['canny_auto'] = st.checkbox(
            "", 
            value=st.session_state.current_params['canny_auto'],
            help="Gunakan median auto threshold",
            key="canny_auto_checkbox"
        )
        
        if st.session_state.current_params['canny_auto']:
            st.markdown('<div class="sidebar-param-label">Sigma Multiplier</div>', unsafe_allow_html=True)
            st.session_state.current_params['canny_sigma'] = st.slider(
                "", 0.1, 1.0, st.session_state.current_params['canny_sigma'], 0.05,
                help="Sigma untuk auto threshold calculation",
                key="sigma_slider"
            )
        else:
            col_canny_low, col_canny_high = st.columns(2)
            with col_canny_low:
                st.markdown('<div class="sidebar-param-label">Low Threshold</div>', unsafe_allow_html=True)
                st.session_state.current_params['canny_low'] = st.slider(
                    "", 0, 100, st.session_state.current_params['canny_low'],
                    help="Canny low threshold",
                    key="low_slider"
                )
            with col_canny_high:
                st.markdown('<div class="sidebar-param-label">High Threshold</div>', unsafe_allow_html=True)
                st.session_state.current_params['canny_high'] = st.slider(
                    "", 50, 300, st.session_state.current_params['canny_high'],
                    help="Canny high threshold",
                    key="high_slider"
                )
        
        st.markdown('<div class="sidebar-param-label">Aperture Size</div>', unsafe_allow_html=True)
        st.session_state.current_params['canny_aperture'] = st.select_slider(
            "", 
            options=[3, 5, 7], 
            value=st.session_state.current_params['canny_aperture'],
            help="Ukuran aperture Sobel operator",
            key="aperture_slider"
        )
        
        st.markdown('<div class="sidebar-param-label">Edge Enhancement</div>', unsafe_allow_html=True)
        st.session_state.current_params['edge_enhance'] = st.slider(
            "", 0, 3, st.session_state.current_params['edge_enhance'],
            help="Dilasi untuk mempertegas edge",
            key="enhance_slider"
        )
    
    with st.sidebar.expander("🧩 5. MASK FUSION", expanded=False):
        st.markdown('<div class="sidebar-param-label">Fusion Method</div>', unsafe_allow_html=True)
        st.session_state.current_params['fusion_method'] = st.selectbox(
            "", 
            ["OR", "AND", "ADD"], 
            index=["OR", "AND", "ADD"].index(st.session_state.current_params['fusion_method']),
            help="Metode penggabungan threshold dan edge",
            key="fusion_select"
        )
        
        if st.session_state.current_params['fusion_method'] == 'ADD':
            col_w1, col_w2 = st.columns(2)
            with col_w1:
                st.markdown('<div class="sidebar-param-label">Weight - Threshold</div>', unsafe_allow_html=True)
                st.session_state.current_params['fusion_weight_thresh'] = st.slider(
                    "", 0.0, 1.0, st.session_state.current_params['fusion_weight_thresh'], 0.1,
                    help="Weight untuk threshold mask",
                    key="weight1_slider"
                )
            with col_w2:
                st.markdown('<div class="sidebar-param-label">Weight - Edge</div>', unsafe_allow_html=True)
                st.session_state.current_params['fusion_weight_edge'] = st.slider(
                    "", 0.0, 1.0, st.session_state.current_params['fusion_weight_edge'], 0.1,
                    help="Weight untuk edge mask",
                    key="weight2_slider"
                )
        
        st.markdown('<div class="sidebar-param-label">Fusion Threshold</div>', unsafe_allow_html=True)
        st.session_state.current_params['fusion_threshold'] = st.slider(
            "", 0, 255, st.session_state.current_params['fusion_threshold'],
            help="Threshold biner setelah fusion",
            key="fusion_threshold_slider"
        )
    
    with st.sidebar.expander("🧹 6. POST-PROCESSING", expanded=False):
        st.markdown('<div class="sidebar-param-label">Min Object Size</div>', unsafe_allow_html=True)
        st.session_state.current_params['min_object_size'] = st.slider(
            "", 0, 500, st.session_state.current_params['min_object_size'], 10,
            help="Remove objects smaller than this size",
            key="minobj_slider"
        )
        
        st.markdown('<div class="sidebar-param-label">Fill Holes</div>', unsafe_allow_html=True)
        st.session_state.current_params['fill_holes'] = st.checkbox(
            "", 
            value=st.session_state.current_params['fill_holes'],
            help="Isi lubang di dalam objek terdeteksi",
            key="fill_checkbox"
        )
    
    with st.sidebar.expander("📊 7. CLASSIFICATION", expanded=False):
        col_ringan, col_sedang = st.columns(2)
        
        with col_ringan:
            # PERBAIKAN: Slider dengan range 0-100%
            current_ringan = st.session_state.current_params.get('threshold_ringan', 1.0)
            st.markdown('<div class="sidebar-param-label">Ringan Threshold (%)</div>', unsafe_allow_html=True)
            ringan_value = st.slider(
                "", 
                0.1,    # MINIMAL 0.1%
                100.0,  # MAKSIMAL 100%
                current_ringan, 
                0.1,
                help="Maksimum area untuk kategori Ringan (0.1-100%)",
                key="ringan_slider"
            )
            st.session_state.current_params['threshold_ringan'] = ringan_value
        
        with col_sedang:
            # PERBAIKAN: Slider dengan range 0-100%
            current_sedang = st.session_state.current_params.get('threshold_sedang', 10.0)
            # Hitung minimal untuk slider sedang
            min_sedang = max(ringan_value + 0.1, current_sedang)
            
            st.markdown('<div class="sidebar-param-label">Sedang Threshold (%)</div>', unsafe_allow_html=True)
            sedang_value = st.slider(
                "", 
                float(ringan_value + 0.1),  # MINIMAL > ringan_value
                100.0,  # MAKSIMAL 100%
                min_sedang, 
                0.1,
                help="Maksimum area untuk kategori Sedang (0-100%, harus > Ringan threshold)",
                key="sedang_slider"
            )
            st.session_state.current_params['threshold_sedang'] = sedang_value
        
        # PERBAIKAN: Tampilkan informasi threshold yang aktif
        st.markdown(f'<div class="sidebar-slider-value">Ringan &lt; {ringan_value:.2f}% | Sedang &lt; {sedang_value:.2f}% | Berat ≥ {sedang_value:.2f}%</div>', unsafe_allow_html=True)
        
        # PERBAIKAN: Validasi jika threshold tidak valid
        if sedang_value <= ringan_value:
            st.error(f"⚠️ Threshold Sedang ({sedang_value:.2f}%) harus LEBIH BESAR dari Threshold Ringan ({ringan_value:.2f}%)!")
    
    with st.sidebar.expander("🎨 8. VISUALIZATION", expanded=False):
        st.markdown('<div class="sidebar-param-label">Min Contour Area</div>', unsafe_allow_html=True)
        st.session_state.current_params['min_contour_area'] = st.slider(
            "", 0, 1000, st.session_state.current_params['min_contour_area'], 10,
            help="Minimum area untuk menampilkan kontur",
            key="minarea_slider"
        )
        
        st.markdown('<div class="sidebar-param-label">Large Contour Threshold</div>', unsafe_allow_html=True)
        st.session_state.current_params['large_contour_threshold'] = st.slider(
            "", 100, 5000, st.session_state.current_params['large_contour_threshold'], 100,
            help="Threshold untuk kontur besar (warna biru)",
            key="large_slider"
        )
        
        st.markdown('<div class="sidebar-param-label">Contour Thickness</div>', unsafe_allow_html=True)
        st.session_state.current_params['contour_thickness'] = st.slider(
            "", 1, 5, st.session_state.current_params['contour_thickness'],
            help="Ketebalan garis kontur",
            key="thickness_slider"
        )
        
        st.markdown('<div class="sidebar-param-label">Show Bounding Box</div>', unsafe_allow_html=True)
        st.session_state.current_params['show_bounding_box'] = st.checkbox(
            "", 
            value=st.session_state.current_params['show_bounding_box'],
            help="Tampilkan bounding box untuk kontur besar",
            key="bbox_checkbox"
        )
        
        colormap_options = {
            "JET": cv2.COLORMAP_JET,
            "HOT": cv2.COLORMAP_HOT,
            "COOL": cv2.COLORMAP_COOL,
            "SPRING": cv2.COLORMAP_SPRING,
            "SUMMER": cv2.COLORMAP_SUMMER,
            "AUTUMN": cv2.COLORMAP_AUTUMN,
            "WINTER": cv2.COLORMAP_WINTER,
            "RAINBOW": cv2.COLORMAP_RAINBOW
        }
        
        st.markdown('<div class="sidebar-param-label">Colormap</div>', unsafe_allow_html=True)
        st.session_state.current_params['colormap_name'] = st.selectbox(
            "", 
            list(colormap_options.keys()),
            index=list(colormap_options.keys()).index(st.session_state.current_params['colormap_name'])
            if st.session_state.current_params['colormap_name'] in colormap_options else 0,
            key="colormap_select"
        )
        st.session_state.current_params['colormap'] = colormap_options[st.session_state.current_params['colormap_name']]
        
        st.markdown('<div class="sidebar-param-label">Heatmap Transparency</div>', unsafe_allow_html=True)
        st.session_state.current_params['heatmap_alpha'] = st.slider(
            "", 0.0, 1.0, st.session_state.current_params['heatmap_alpha'], 0.05,
            help="Transparansi heatmap overlay",
            key="alpha_slider2"
        )
        
        st.markdown('<div class="sidebar-param-label">Show Text Overlay</div>', unsafe_allow_html=True)
        st.session_state.current_params['show_text_overlay'] = st.checkbox(
            "", 
            value=st.session_state.current_params['show_text_overlay'],
            help="Tampilkan teks informasi pada gambar",
            key="text_checkbox"
        )
    
    # Info parameter dengan tema Blue Sky
    st.sidebar.markdown("---")
    param_count = len(st.session_state.current_params)
    info_html = f"""
    <div class="custom-card" style="text-align:center; background:rgba(255,255,255,0.9);">
        <p style="color:#003366; margin:0;"><strong>Total Parameter:</strong> {param_count} slider</p>
        <p style="color:#003366; margin:0; font-size:12px;"><strong>Preset Aktif:</strong> {st.session_state.active_preset}</p>
    </div>
    """
    st.sidebar.markdown(info_html, unsafe_allow_html=True)
    st.sidebar.caption("Perubahan slider langsung update hasil")

# Menu Deteksi dengan parameter lengkap
def show_detection():
    st.markdown('<div class="blue-gradient-header"><h1>🔍 Deteksi Kerusakan Jalan</h1></div>', unsafe_allow_html=True)
    
    # Panggil fungsi untuk membuat sidebar parameters
    create_sidebar_params()
    
    # Tab untuk upload dan batch processing
    tab1, tab2 = st.tabs(["📷 Single Image Analysis", "📚 Batch Processing"])
    
    with tab1:
        # Upload gambar dengan styling Blue Sky
        uploaded_file = st.file_uploader(
            "Unggah gambar jalan untuk dianalisis",
            type=['jpg', 'jpeg', 'png', 'bmp', 'tiff'],
            key="single_upload"
        )
        
        if uploaded_file is not None:
            # Baca gambar dan simpan di session state
            if (st.session_state.last_uploaded != uploaded_file.name):
                st.session_state.uploaded_image = Image.open(uploaded_file)
                st.session_state.last_uploaded = uploaded_file.name
                st.session_state.processed_results = None
            
            # Tampilkan gambar asli
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("🖼️ Gambar Asli")
                st.image(st.session_state.uploaded_image, use_container_width=True)
                
                # Info gambar dengan styling Blue Sky
                img_info = f"""
                <div class="custom-card">
                    <p><strong>File:</strong> {uploaded_file.name}</p>
                    <p><strong>Size:</strong> {st.session_state.uploaded_image.size[0]} × {st.session_state.uploaded_image.size[1]} pixels</p>
                    <p><strong>Mode:</strong> {st.session_state.uploaded_image.mode}</p>
                    <p><strong>Format:</strong> {uploaded_file.type}</p>
                </div>
                """
                st.markdown(img_info, unsafe_allow_html=True)
            
            # PROSES GAMBAR SECARA OTOMATIS
            with st.spinner("Memproses gambar..."):
                results = process_image_with_params(st.session_state.uploaded_image, st.session_state.current_params)
                st.session_state.processed_results = results
            
            # Tampilkan hasil
            with col2:
                st.subheader("📊 Hasil Deteksi")
                
                # PERBAIKAN: Tambah debug info dalam expander
                with st.expander("🔍 Detail Klasifikasi", expanded=False):
                    # Tampilkan nilai threshold yang digunakan
                    threshold_ringan = max(0.01, st.session_state.current_params.get('threshold_ringan', 1.0))
                    threshold_sedang = max(threshold_ringan + 0.01, st.session_state.current_params.get('threshold_sedang', 10.0))
                    
                    st.write("**Parameter Klasifikasi:**")
                    st.write(f"- Threshold Ringan: **< {threshold_ringan:.3f}%**")
                    st.write(f"- Threshold Sedang: **< {threshold_sedang:.3f}%**")
                    st.write(f"- Threshold Berat: **≥ {threshold_sedang:.3f}%**")
                    
                    st.write("**Hasil Perhitungan:**")
                    st.write(f"- Area Kerusakan: **{results['crack_area_percentage']:.6f}%**")
                    st.write(f"- Piksel Kerusakan: {results['crack_pixels']:,}")
                    st.write(f"- Total Piksel: {results['total_pixels']:,}")
                    
                    # Tampilkan logika klasifikasi
                    st.write("**Logika Klasifikasi:**")
                    if results['crack_area_percentage'] < threshold_ringan:
                        st.markdown('<div class="custom-card" style="background:#e6ffe6; border-color:#00cc00;">✅ **{:.4f}% < {:.3f}%** → **RINGAN**</div>'.format(
                            results['crack_area_percentage'], threshold_ringan), unsafe_allow_html=True)
                    elif results['crack_area_percentage'] < threshold_sedang:
                        st.markdown('<div class="custom-card" style="background:#fff0e6; border-color:#ff9900;">⚠️ **{:.3f}% ≤ {:.4f}% < {:.3f}%** → **SEDANG**</div>'.format(
                            threshold_ringan, results['crack_area_percentage'], threshold_sedang), unsafe_allow_html=True)
                    else:
                        st.markdown('<div class="custom-card" style="background:#ffe6e6; border-color:#ff3333;">❌ **{:.4f}% ≥ {:.3f}%** → **BERAT**</div>'.format(
                            results['crack_area_percentage'], threshold_sedang), unsafe_allow_html=True)
                
                # Indikator severity dengan warna
                severity_color_bgr = results['severity_color_bgr']
                severity_hex = '#%02x%02x%02x' % (severity_color_bgr[2], severity_color_bgr[1], severity_color_bgr[0])
                
                # PERBAIKAN: Tampilkan threshold dalam box severity
                threshold_ringan = max(0.01, st.session_state.current_params.get('threshold_ringan', 1.0))
                threshold_sedang = max(threshold_ringan + 0.01, st.session_state.current_params.get('threshold_sedang', 10.0))
                
                severity_html = f"""
                <div style="background:{severity_hex}; 
                            padding:15px; 
                            border-radius:10px;
                            text-align:center;
                            margin-bottom:20px;
                            color:white;
                            border: 2px solid #4da6ff;
                            box-shadow: 0 4px 6px rgba(77, 166, 255, 0.3)">
                    <h3 style="margin:0; color:white;">{results['severity']}</h3>
                    <p style="margin:5px 0 0 0; font-size:24px; color:white;">{results['crack_area_percentage']:.2f}%</p>
                    <p style="margin:5px 0 0 0; font-size:14px; opacity:0.8; color:white;">
                        Threshold: {threshold_ringan:.1f}% | {threshold_sedang:.1f}%
                    </p>
                </div>
                """
                st.markdown(severity_html, unsafe_allow_html=True)
                
                # Tampilkan overlay
                st.image(results['overlay'], use_container_width=True,
                        caption=f"Deteksi Kerusakan - {len(results['contours'])} kontur ditemukan")
            
            # Metrics dalam 4 kolom
            st.subheader("📈 Hasil Analisis Lengkap")
            
            col_m1, col_m2, col_m3, col_m4 = st.columns(4)
            
            with col_m1:
                # PERBAIKAN: Tampilkan delta dengan threshold yang benar
                threshold_sedang_val = max(0.01, st.session_state.current_params.get('threshold_sedang', 10.0))
                delta_text = f"Threshold: {threshold_sedang_val:.1f}%"
                st.metric("Area Kerusakan", 
                         f"{results['crack_area_percentage']:.3f}%",
                         delta=delta_text)
            
            with col_m2:
                st.metric("Tingkat Keparahan", 
                         results['severity'],
                         delta_color="inverse" if results['severity_level'] > 1 else "normal")
            
            with col_m3:
                st.metric("Piksel Kerusakan", 
                         f"{results['crack_pixels']:,.0f}")
            
            with col_m4:
                severity_hex = '#%02x%02x%02x' % (results['severity_color_bgr'][2], 
                                                 results['severity_color_bgr'][1], 
                                                 results['severity_color_bgr'][0])
                level_html = f"""
                <div class="custom-card" style="background:{severity_hex}; text-align:center; color:white;">
                    <strong>Severity Level: {results['severity_level']}/3</strong>
                </div>
                """
                st.markdown(level_html, unsafe_allow_html=True)
            
            # DIAGRAM ANALISIS - TAMBAHAN BARU
            st.subheader("📊 Diagram Analisis Hasil")
            
            # Buat diagram analisis
            diagram_fig = create_analysis_diagrams(results, st.session_state.current_params)
            st.pyplot(diagram_fig)
            
            # Visualisasi pipeline dengan parameter
            st.subheader("🔄 Pipeline dengan Parameter Saat Ini")
            
            # Tampilkan parameter penting dalam card
            param_cols = st.columns(4)
            
            param_cards = [
                ("📐 Preprocessing", [
                    f"Resize: {'✓' if st.session_state.current_params['resize_enabled'] else '✗'}",
                    f"Blur: {st.session_state.current_params['gaussian_blur']}",
                    f"Contrast: {st.session_state.current_params['contrast_alpha']}"
                ]),
                ("🎯 Thresholding", [
                    f"Block: {st.session_state.current_params['block_size']}",
                    f"C: {st.session_state.current_params['c_value']}",
                    f"Method: {st.session_state.current_params['adaptive_method']}"
                ]),
                ("🔍 Edge Detection", [
                    f"Auto: {'✓' if st.session_state.current_params['canny_auto'] else '✗'}",
                    f"Aperture: {st.session_state.current_params['canny_aperture']}",
                    f"Enhance: {st.session_state.current_params['edge_enhance']}"
                ]),
                ("🔄 Morphology", [
                    f"Close: {st.session_state.current_params['morph_close_size']}",
                    f"Open: {st.session_state.current_params['morph_open_size']}",
                    f"Fusion: {st.session_state.current_params['fusion_method']}"
                ])
            ]
            
            for i, (title, items) in enumerate(param_cards):
                with param_cols[i]:
                    card_content = "<br>".join(items)
                    card_html = f"""
                    <div class="custom-card">
                        <h5 style="color:#0073e6; margin-top:0;">{title}</h5>
                        <p style="color:#003366; margin-bottom:0;">{card_content}</p>
                    </div>
                    """
                    st.markdown(card_html, unsafe_allow_html=True)
            
            # TAMBAHKAN VISUALISASI KOMPARASI PRESET
            st.subheader("🔍 Komparasi Hasil")
            
            comparison_cols = st.columns(3)
            
            # Gambar original
            with comparison_cols[0]:
                st.image(results['original'], use_container_width=True, 
                        caption="Gambar Asli")
            
            # Hasil dengan parameter saat ini
            with comparison_cols[1]:
                st.image(results['overlay'], use_container_width=True,
                        caption=f"Parameter Saat Ini\n{results['severity']} ({results['crack_area_percentage']:.2f}%)")
            
            # Info preset aktif
            with comparison_cols[2]:
                preset_html = f"""
                <div class="custom-card" style="height:100%;">
                    <h5 style="color:#0073e6;">🎯 Preset Aktif</h5>
                    <p style="color:#003366; font-size:20px; font-weight:bold; text-align:center;">
                        {st.session_state.active_preset}
                    </p>
                    <hr>
                    <p style="color:#003366;"><strong>Tips:</strong></p>
                    <ul style="color:#003366; font-size:14px;">
                        <li>Gunakan preset di sidebar untuk jenis kerusakan spesifik</li>
                        <li>Retakan Halus: sensitif, detail tinggi</li>
                        <li>Lubang Kecil: filter noise, fill holes</li>
                        <li>Lubang Besar: fokus area besar</li>
                        <li>Kerusakan Permukaan: kombinasi AND</li>
                    </ul>
                </div>
                """
                st.markdown(preset_html, unsafe_allow_html=True)
            
            # Visualisasi setiap tahap
            st.subheader("🔬 Visualisasi Setiap Tahap Pipeline")
            
            # Baris 1: Grayscale, Threshold, Morphology, Edges
            cols_stage1 = st.columns(4)
            
            stage1_images = [
                (results['gray'], f"1. Grayscale (α={st.session_state.current_params['contrast_alpha']}, β={st.session_state.current_params['contrast_beta']})"),
                (results['thresh'], f"2. Threshold (Block={st.session_state.current_params['block_size']}, C={st.session_state.current_params['c_value']})"),
                (results['morphed'], f"3. Morphology (Close={st.session_state.current_params['morph_close_size']}, Open={st.session_state.current_params['morph_open_size']})"),
                (results['edges'], f"4. Edges (Auto: {'✓' if st.session_state.current_params['canny_auto'] else '✗'})")
            ]
            
            for i, (img, caption) in enumerate(stage1_images):
                with cols_stage1[i]:
                    st.image(img, use_container_width=True, caption=caption)
            
            # Baris 2: Fusion, Final Mask, Overlay, Heatmap
            cols_stage2 = st.columns(4)
            
            fusion_text = f"5. Fusion ({st.session_state.current_params['fusion_method']}"
            if st.session_state.current_params['fusion_method'] == 'ADD':
                fusion_text += f", Wt={st.session_state.current_params['fusion_weight_thresh']}, We={st.session_state.current_params['fusion_weight_edge']}"
            fusion_text += ")"
            
            stage2_images = [
                (results['fused_mask'], fusion_text),
                (results['fused_mask'], f"6. Post-process (Min size: {st.session_state.current_params['min_object_size']})"),
                (results['overlay'], f"7. Contours ({len(results['contours'])} found)"),
                (results['heatmap'], f"8. Heatmap ({st.session_state.current_params['colormap_name']})")
            ]
            
            for i, (img, caption) in enumerate(stage2_images):
                with cols_stage2[i]:
                    st.image(img, use_container_width=True, caption=caption)
            
            # Download section dengan styling Blue Sky
            st.subheader("💾 Download Hasil Analisis")
            
            dl_col1, dl_col2, dl_col3, dl_col4 = st.columns(4)
            
            download_options = [
                ("📥 Overlay PNG", "overlay", results['overlay']),
                ("📥 Heatmap PNG", "heatmap", results['heatmap']),
                ("📥 Diagram PNG", "diagram", diagram_fig),
                ("📥 Report TXT", "report", None)
            ]
            
            for i, (label, file_type, data) in enumerate(download_options):
                col = [dl_col1, dl_col2, dl_col3, dl_col4][i]
                with col:
                    if file_type == "diagram":
                        buf = io.BytesIO()
                        data.savefig(buf, format='PNG', dpi=300, bbox_inches='tight')
                        file_data = buf.getvalue()
                        file_name = f"diagram_{results['severity']}_{datetime.now().strftime('%H%M%S')}.png"
                        mime_type = "image/png"
                    elif file_type == "report":
                        param_report = create_report_text(uploaded_file.name, results)
                        file_data = param_report.encode('utf-8')
                        file_name = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
                        mime_type = "text/plain"
                    else:
                        img_data = Image.fromarray(data)
                        buf = io.BytesIO()
                        img_data.save(buf, format='PNG')
                        file_data = buf.getvalue()
                        file_name = f"{file_type}_{results['severity']}_{datetime.now().strftime('%H%M%S')}.png"
                        mime_type = "image/png"
                    
                    st.download_button(
                        label=label,
                        data=file_data,
                        file_name=file_name,
                        mime=mime_type,
                        use_container_width=True
                    )
        
        else:
            # Placeholder jika belum ada gambar
            st.info("👈 Upload gambar untuk memulai analisis")
            
            # Contoh preview dengan Blue Sky theme
            col_demo1, col_demo2, col_demo3 = st.columns(3)
            
            demo_content = [
                ("🎯 **Fitur Utama:**", [
                    "• Real-time processing",
                    "• Parameter slider lengkap", 
                    "• 6 jenis diagram analisis",
                    "• Download hasil lengkap"
                ]),
                ("📊 **Diagram Analisis:**", [
                    "1. Distribusi Area",
                    "2. Skala Keparahan", 
                    "3. Parameter Setting",
                    "4. Distribusi Kontur",
                    "5. Rentang Kategori",
                    "6. Processing Metrics"
                ]),
                ("💡 **Tips:**", [
                    "• Start with default params",
                    "• Adjust sliders as needed", 
                    "• Check each pipeline stage",
                    "• Download diagrams for report"
                ])
            ]
            
            for i, (title, items) in enumerate(demo_content):
                col = [col_demo1, col_demo2, col_demo3][i]
                with col:
                    items_html = "<br>".join(items)
                    demo_html = f"""
                    <div class="custom-card" style="height:250px;">
                        <h4 style="color:#0073e6; margin-top:0;">{title}</h4>
                        <p style="color:#003366;">{items_html}</p>
                    </div>
                    """
                    st.markdown(demo_html, unsafe_allow_html=True)
    
    with tab2:
        st.subheader("📚 Batch Processing")
        
        uploaded_files = st.file_uploader(
            "Pilih multiple gambar untuk diproses sekaligus",
            type=['jpg', 'jpeg', 'png', 'bmp'],
            accept_multiple_files=True,
            key="batch_upload"
        )
        
        if uploaded_files and len(uploaded_files) > 0:
            # Tombol untuk memproses batch
            if st.button("🚀 Proses Semua Gambar", type="primary", use_container_width=True):
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                results_list = []
                
                for i, uploaded_file in enumerate(uploaded_files):
                    progress = (i + 1) / len(uploaded_files)
                    progress_bar.progress(progress)
                    status_text.text(f"Processing {i+1}/{len(uploaded_files)}: {uploaded_file.name}")
                    
                    try:
                        image = Image.open(uploaded_file)
                        results = process_image_with_params(image, st.session_state.current_params)
                        
                        results_list.append({
                            'File': uploaded_file.name,
                            'Width': results['original'].shape[1],
                            'Height': results['original'].shape[0],
                            'Area (%)': round(results['crack_area_percentage'], 3),
                            'Severity': results['severity'],
                            'Level': results['severity_level'],
                            'Contours': len(results['contours']),
                            'Pixels': int(results['crack_pixels'])
                        })
                    
                    except Exception as e:
                        st.warning(f"Error processing {uploaded_file.name}: {str(e)}")
                
                progress_bar.empty()
                status_text.text(f"✅ Completed processing {len(results_list)} images")
                
                if results_list:
                    df_results = pd.DataFrame(results_list)
                    
                    st.subheader("📋 Batch Results Summary")
                    st.dataframe(df_results, use_container_width=True)
                    
                    # Batch statistics
                    st.subheader("📊 Batch Statistics")
                    
                    stat_cols = st.columns(4)
                    
                    stats = [
                        ("Avg Damage Area", f"{df_results['Area (%)'].mean():.2f}%"),
                        ("Severe Cases", f"{len(df_results[df_results['Level'] == 3])}"),
                        ("Max Damage", f"{df_results['Area (%)'].max():.2f}%"),
                        ("Total Images", f"{len(df_results)}")
                    ]
                    
                    for i, (label, value) in enumerate(stats):
                        with stat_cols[i]:
                            stat_html = f"""
                            <div class="custom-card" style="text-align:center;">
                                <div style="color:#0066cc; font-size:14px;">{label}</div>
                                <div style="color:#003366; font-size:24px; font-weight:bold;">{value}</div>
                            </div>
                            """
                            st.markdown(stat_html, unsafe_allow_html=True)
                    
                    # Diagram batch analysis
                    st.subheader("📈 Batch Analysis Diagram")
                    
                    fig_batch, (ax_b1, ax_b2) = plt.subplots(1, 2, figsize=(12, 5), facecolor='white')
                    
                    # Severity distribution
                    severity_dist = df_results['Severity'].value_counts().sort_index()
                    colors_batch = {'Ringan': '#99ccff', 'Sedang': '#4da6ff', 'Berat': '#0073e6'}
                    bar_colors = [colors_batch.get(s, '#80bfff') for s in severity_dist.index]
                    
                    ax_b1.bar(severity_dist.index, severity_dist.values, color=bar_colors, edgecolor='#4da6ff')
                    ax_b1.set_title('Severity Distribution', color='#003366', fontweight='bold')
                    ax_b1.set_ylabel('Count', color='#003366')
                    ax_b1.tick_params(colors='#003366')
                    ax_b1.set_facecolor('white')
                    
                    # Area scatter plot
                    for severity in ['Ringan', 'Sedang', 'Berat']:
                        subset = df_results[df_results['Severity'] == severity]
                        color = colors_batch.get(severity, '#80bfff')
                        ax_b2.scatter(subset.index, subset['Area (%)'], 
                                     label=severity, color=color, alpha=0.7, s=50)
                    
                    # PERBAIKAN: Gunakan threshold yang valid dengan range 0-100%
                    threshold_ringan = max(0.01, st.session_state.current_params.get('threshold_ringan', 1.0))
                    threshold_sedang = max(threshold_ringan + 0.01, st.session_state.current_params.get('threshold_sedang', 10.0))
                    
                    ax_b2.axhline(y=threshold_ringan, 
                                 color='#4da6ff', linestyle='--', alpha=0.7, linewidth=1.5, 
                                 label=f'Ringan ({threshold_ringan:.2f}%)')
                    ax_b2.axhline(y=threshold_sedang, 
                                 color='#0073e6', linestyle='--', alpha=0.7, linewidth=1.5,
                                 label=f'Sedang ({threshold_sedang:.2f}%)')
                    ax_b2.set_title('Damage Area by Image', color='#003366', fontweight='bold')
                    ax_b2.set_xlabel('Image Index', color='#003366')
                    ax_b2.set_ylabel('Damage Area (%)', color='#003366')
                    ax_b2.tick_params(colors='#003366')
                    ax_b2.legend(facecolor='white', edgecolor='#4da6ff', labelcolor='#003366')
                    ax_b2.grid(True, alpha=0.2, color='#cce6ff')
                    ax_b2.set_facecolor('white')
                    
                    # Frame styling
                    for ax in [ax_b1, ax_b2]:
                        for spine in ax.spines.values():
                            spine.set_color('#4da6ff')
                            spine.set_linewidth(2)
                    
                    st.pyplot(fig_batch)
                    
                    # Download batch results
                    csv_data = df_results.to_csv(index=False).encode('utf-8')
                    
                    st.download_button(
                        label="📥 Download Batch Results (CSV)",
                        data=csv_data,
                        file_name=f"batch_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv",
                        use_container_width=True
                    )

# Fungsi untuk membuat report text
def create_report_text(filename, results):
    """Membuat text report untuk download"""
    param_report = f"""
PARAMETER REPORT - DETEKSI KERUSAKAN JALAN
===========================================

File: {filename}
Tanggal: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Preset Aktif: {st.session_state.active_preset}

HASIL ANALISIS:
---------------
• Area Kerusakan: {results['crack_area_percentage']:.3f}%
• Tingkat Keparahan: {results['severity']} (Level {results['severity_level']})
• Jumlah Kontur: {len(results['contours'])}
• Piksel Kerusakan: {results['crack_pixels']:,}
• Total Piksel: {results['total_pixels']:,}

PARAMETER YANG DIGUNAKAN:
-------------------------

1. PREPROCESSING
   • Resize: {'Aktif' if st.session_state.current_params['resize_enabled'] else 'Tidak'} (Max: {st.session_state.current_params['resize_value']})
   • Gaussian Blur: {st.session_state.current_params['gaussian_blur']}
   • Contrast (α,β): {st.session_state.current_params['contrast_alpha']}, {st.session_state.current_params['contrast_beta']}

2. ADAPTIVE THRESHOLDING
   • Method: {st.session_state.current_params['adaptive_method']}
   • Block Size: {st.session_state.current_params['block_size']}
   • C Value: {st.session_state.current_params['c_value']}
   • Invert: {'Ya' if st.session_state.current_params['threshold_invert'] else 'Tidak'}

3. MORPHOLOGY PROCESSING
   • Close (size,iter): {st.session_state.current_params['morph_close_size']}, {st.session_state.current_params['morph_close_iter']}
   • Open (size,iter): {st.session_state.current_params['morph_open_size']}, {st.session_state.current_params['morph_open_iter']}
   • Dilation: {st.session_state.current_params['dilation_size']}

4. EDGE DETECTION
   • Auto Threshold: {'Ya' if st.session_state.current_params['canny_auto'] else 'Tidak'}
"""
    
    if st.session_state.current_params['canny_auto']:
        param_report += f"   • Sigma: {st.session_state.current_params['canny_sigma']}\n"
    else:
        param_report += f"   • Canny Low/High: {st.session_state.current_params['canny_low']}/{st.session_state.current_params['canny_high']}\n"
    
    param_report += f"""   • Aperture: {st.session_state.current_params['canny_aperture']}
   • Edge Enhance: {st.session_state.current_params['edge_enhance']}

5. MASK FUSION
   • Method: {st.session_state.current_params['fusion_method']}
"""
    
    if st.session_state.current_params['fusion_method'] == 'ADD':
        param_report += f"""   • Weights: {st.session_state.current_params['fusion_weight_thresh']}/{st.session_state.current_params['fusion_weight_edge']}
"""
    
    param_report += f"""   • Fusion Threshold: {st.session_state.current_params['fusion_threshold']}

6. POST-PROCESSING
   • Min Object Size: {st.session_state.current_params['min_object_size']}
   • Fill Holes: {'Ya' if st.session_state.current_params['fill_holes'] else 'Tidak'}

7. CLASSIFICATION
   • Ringan Threshold: {st.session_state.current_params['threshold_ringan']}%
   • Sedang Threshold: {st.session_state.current_params['threshold_sedang']}%

8. VISUALIZATION
   • Colormap: {st.session_state.current_params['colormap_name']}
   • Heatmap Alpha: {st.session_state.current_params['heatmap_alpha']}
   • Contour Thickness: {st.session_state.current_params['contour_thickness']}
"""
    
    return param_report

# Main app routing
def main():
    # Sidebar navigation dengan styling Blue Sky
    st.sidebar.markdown('<div class="blue-gradient-header" style="padding:15px;"><h2 style="margin:0; color:white;">🛣️ Road Damage Detector</h2></div>', unsafe_allow_html=True)
    
    menu_option = st.sidebar.radio(
        "Menu Navigasi",
        ["🏠 Home", "🔍 Detection"],
        index=1,
        key="nav_menu"
    )
    
    st.sidebar.markdown("---")
    
    # Footer dengan tema Blue Sky
    footer_html = """
    <div class="custom-card" style="text-align:center; background:rgba(255,255,255,0.9);">
        <p style="color:#003366; margin:0; font-size:14px;">
            <strong>v2.0 • Blue Sky Theme</strong><br>
            With Presets & Improved Sliders<br>
            Optimal for Road Detection<br>
            © 2024
        </p>
    </div>
    """
    st.sidebar.markdown(footer_html, unsafe_allow_html=True)
    
    # Show selected page
    if menu_option == "🏠 Home":
        show_home()
    else:
        show_detection()

if __name__ == "__main__":
    main()
