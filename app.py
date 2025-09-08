import streamlit as st
import os
import json
import datetime
from src.file_processor import process_pdf, process_video
from src.indexer import initialize_database, add_to_index, add_video_to_index
from src.search import search_keyword, search_keyword_in_videos
from PIL import Image, ImageDraw
import time
import traceback

# --- Create necessary directories for the app to function ---
os.makedirs("documents", exist_ok=True)
os.makedirs("videos", exist_ok=True)
os.makedirs("output", exist_ok=True)

# --- Configuration ---
st.set_page_config(
    page_title="VisionVerse - Intelligent Document & Lecture Search",
    page_icon="🔮",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --- Configuration ---
st.set_page_config(
    page_title="🔍 VisionVerse - Intelligent Document & Lecture Search",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom CSS for Beautiful UI ---
def load_custom_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap');
    
    /* Main App Styling */
    .main {
        font-family: 'Poppins', sans-serif;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: #2c3e50;
    }
    
    .stApp {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
    }
    
    /* Header Styling */
    .main-header {
        text-align: center;
        padding: 2rem 0;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 20px;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        color: white;
    }
    
    .main-title {
        font-size: 3.5rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    
    .main-subtitle {
        font-size: 1.2rem;
        font-weight: 300;
        opacity: 0.9;
        margin-bottom: 1rem;
    }
    
    /* Enhanced Sidebar Styling */
    .css-1d391kg, .css-1lcbmhc, [data-testid="stSidebar"] {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%) !important;
        border-radius: 0 !important;
        padding: 2rem 1rem !important;
        min-height: 100vh !important;
        width: 350px !important;
    }
    
    .sidebar-section {
        background: rgba(255,255,255,0.95);
        border-radius: 20px;
        padding: 2rem;
        margin: 1.5rem 0;
        box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255,255,255,0.3);
    }
    
    .sidebar-header {
        text-align: center;
        color: #2c3e50;
        font-weight: 700;
        font-size: 1.5rem;
        margin-bottom: 1.5rem;
        padding: 1rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 15px;
        color: white;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.3);
    }
    
    /* File Uploader Enhancement */
    .stFileUploader {
        border: 3px dashed #667eea !important;
        border-radius: 20px !important;
        padding: 2rem !important;
        background: linear-gradient(135deg, #f8f9ff 0%, #e8f2ff 100%) !important;
        margin: 1rem 0 !important;
    }
    
    .stFileUploader label {
        font-size: 1.1rem !important;
        font-weight: 600 !important;
        color: #2c3e50 !important;
    }
    
    /* Tab Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
        background: transparent;
        border-radius: 15px;
        padding: 0.5rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 15px;
        color: white;
        font-weight: 600;
        padding: 1rem 2rem;
        border: none;
        box-shadow: 0 5px 15px rgba(0,0,0,0.2);
        transition: all 0.3s ease;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(0,0,0,0.3);
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
        transform: scale(1.05);
    }
    
    /* Search Box Styling */
    .search-container {
        background: white;
        border-radius: 25px;
        padding: 2rem;
        margin: 2rem 0;
        box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        border: 1px solid #e0e6ed;
    }
    
    .search-header {
        text-align: center;
        color: #2c3e50;
        font-weight: 600;
        margin-bottom: 1rem;
        font-size: 1.5rem;
    }
    
    /* Result Card Styling */
    .result-card {
        background: white;
        border-radius: 20px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 8px 25px rgba(0,0,0,0.1);
        border: 1px solid #e0e6ed;
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    
    .result-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    }
    
    .result-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 40px rgba(0,0,0,0.2);
    }
    
    .result-header {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        margin-bottom: 1rem;
    }
    
    .result-title {
        font-weight: 600;
        color: #2c3e50;
        font-size: 1.2rem;
    }
    
    /* Enhanced Button Styling */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 25px !important;
        padding: 1rem 2rem !important;
        font-weight: 600 !important;
        font-family: 'Poppins', sans-serif !important;
        font-size: 1rem !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 5px 15px rgba(0,0,0,0.2) !important;
        width: 100% !important;
        margin: 0.5rem 0 !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(0,0,0,0.3) !important;
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%) !important;
    }
    
    /* File Status List */
    .file-status-list {
        background: rgba(255,255,255,0.9);
        border-radius: 15px;
        padding: 1rem;
        margin: 1rem 0;
        max-height: 200px;
        overflow-y: auto;
    }
    
    .file-status-item {
        padding: 0.5rem;
        margin: 0.3rem 0;
        border-radius: 10px;
        background: rgba(102, 126, 234, 0.1);
        border-left: 4px solid #667eea;
        font-weight: 500;
    }
    
    /* Progress Bar Styling */
    .stProgress .st-bo {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        border-radius: 10px;
    }
    
    /* Timestamp Button Styling */
    .timestamp-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
        gap: 1rem;
        margin: 1rem 0;
    }
    
    .timestamp-btn {
        background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%);
        border: none;
        border-radius: 15px;
        padding: 0.75rem;
        font-weight: 600;
        color: #2c3e50;
        cursor: pointer;
        transition: all 0.3s ease;
        font-family: 'Poppins', sans-serif;
    }
    
    .timestamp-btn:hover {
        transform: scale(1.05);
        box-shadow: 0 5px 15px rgba(0,0,0,0.2);
    }
    
    /* Stats Cards */
    .stats-container {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: 1rem;
        margin: 2rem 0;
    }
    
    .stats-card {
        background: white;
        border-radius: 15px;
        padding: 1.5rem;
        text-align: center;
        box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        transition: all 0.3s ease;
    }
    
    .stats-card:hover {
        transform: translateY(-5px);
    }
    
    .stats-number {
        font-size: 2.5rem;
        font-weight: 700;
        color: #667eea;
        display: block;
    }
    
    .stats-label {
        font-weight: 500;
        color: #6c757d;
        margin-top: 0.5rem;
    }
    
    /* Highlight Styling */
    .highlight {
        background: linear-gradient(135deg, #ffeaa7 0%, #fab1a0 50%, #fd79a8 100%);
        padding: 0.2rem 0.4rem;
        border-radius: 8px;
        font-weight: 600;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0% { transform: scale(1); }
        50% { transform: scale(1.05); }
        100% { transform: scale(1); }
    }
    
    /* Success/Info Messages */
    .stAlert {
        border-radius: 15px;
        border: none;
        box-shadow: 0 5px 15px rgba(0,0,0,0.1);
    }
    
    /* Loading Animation */
    .loading-container {
        text-align: center;
        padding: 2rem;
    }
    
    .loading-emoji {
        font-size: 3rem;
        animation: spin 2s linear infinite;
    }
    
    @keyframes spin {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }
    
    /* Footer */
    .footer {
        text-align: center;
        padding: 2rem;
        margin-top: 3rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 20px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.2);
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Transcript styling */
    .transcript-content {
        background: #f8f9fa;
        border-radius: 15px;
        padding: 20px;
        margin: 10px 0;
        border-left: 4px solid #667eea;
        max-height: 300px;
        overflow-y: auto;
        font-family: 'Courier New', monospace;
        line-height: 1.8;
        white-space: pre-wrap;
        word-wrap: break-word;
    }
    
    /* Mobile Responsive */
    @media (max-width: 768px) {
        .sidebar-section {
            padding: 1rem;
            margin: 1rem 0;
        }
        
        .main-title {
            font-size: 2.5rem;
        }
        
        .css-1d391kg {
            width: 300px !important;
        }
    }
    </style>
    """, unsafe_allow_html=True)

# Initialize Session State
if 'indexed_pdfs' not in st.session_state:
    st.session_state.indexed_pdfs = set()
if 'indexed_videos' not in st.session_state:
    st.session_state.indexed_videos = set()
if 'search_history' not in st.session_state:
    st.session_state.search_history = []
if 'total_searches' not in st.session_state:
    st.session_state.total_searches = 0

# Load custom CSS
load_custom_css()

# Static directories
DOCUMENTS_DIR = "documents"
VIDEOS_DIR = "videos"
OUTPUT_DIR = "output/extracted_images"

# Ensure directories exist
for dir_path in [DOCUMENTS_DIR, VIDEOS_DIR, OUTPUT_DIR]:
    if not os.path.exists(dir_path):
        os.makedirs(dir_path)

# Beautiful Header
st.markdown("""
<div class="main-header">
    <div class="main-title">🌟 VisionVerse</div>
    <div class="main-subtitle">✨ Where Documents Meet Intelligence ✨</div>
    <div style="font-size: 1rem; opacity: 0.8;">🔍 Advanced PDF OCR • 🎤 Video Transcription • 🤖 AI-Powered Search Engine</div>
</div>
""", unsafe_allow_html=True)

# Stats Dashboard
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(f"""
    <div class="stats-card">
        <span class="stats-number">{len(st.session_state.indexed_pdfs)}</span>
        <div class="stats-label">📄 PDFs Indexed</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="stats-card">
        <span class="stats-number">{len(st.session_state.indexed_videos)}</span>
        <div class="stats-label">🎥 Videos Indexed</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="stats-card">
        <span class="stats-number">{st.session_state.total_searches}</span>
        <div class="stats-label">🔍 Total Searches</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
    <div class="stats-card">
        <span class="stats-number">{len(st.session_state.search_history)}</span>
        <div class="stats-label">📚 Search History</div>
    </div>
    """, unsafe_allow_html=True)

# Initialize Database
try:
    initialize_database()
except Exception as e:
    st.error(f"Error initializing database: {str(e)}")
    st.stop()

# Enhanced Tabbed Interface
tab1, tab2 = st.tabs(["📄 PDF Image Search", "🎥 Video Navigator"])

# ==============================================================================
# PDF Image Search Tab
# ==============================================================================
with tab1:
    # Enhanced Sidebar for PDF Actions
    with st.sidebar:
        st.markdown("""
        <div class="sidebar-section">
            <div class="sidebar-header">📄 PDF Control Center</div>
        """, unsafe_allow_html=True)
        
        st.markdown("### 🎯 Upload PDF Documents")
        pdf_files = st.file_uploader(
            "Drop your PDF files here",
            type="pdf",
            accept_multiple_files=True,
            key="pdf_uploader",
            help="Upload multiple PDF files to index and search through their images"
        )

        if pdf_files:
            st.markdown("### 📋 Uploaded Files Status")
            st.markdown('<div class="file-status-list">', unsafe_allow_html=True)
            for file in pdf_files:
                status = "✅ Indexed" if file.name in st.session_state.indexed_pdfs else "⏳ Pending"
                st.markdown(f'<div class="file-status-item">📄 <strong>{file.name}</strong><br><small>{status}</small></div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("### 🚀 Processing Controls")
        if st.button("🔥 Start PDF Indexing", key="pdf_index_button", help="Begin processing your PDF files"):
            if pdf_files:
                files_to_index = [f for f in pdf_files if f.name not in st.session_state.indexed_pdfs]
                
                if not files_to_index:
                    st.success("🎉 All uploaded PDF files have already been indexed!")
                else:
                    st.markdown(f"""
                    <div class="loading-container">
                        <div class="loading-emoji">📄</div>
                        <div><strong>Processing {len(files_to_index)} PDF file(s)...</strong></div>
                        <div style="font-size: 0.9rem; color: #6c757d;">Extracting images and performing OCR analysis</div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    progress_bar = st.progress(0)
                    status_placeholder = st.empty()
                    
                    for i, uploaded_file in enumerate(files_to_index):
                        try:
                            status_placeholder.info(f"🔍 Analyzing '{uploaded_file.name}'... Extracting images and text...")
                            
                            file_path = os.path.join(DOCUMENTS_DIR, uploaded_file.name)
                            with open(file_path, "wb") as f:
                                f.write(uploaded_file.getbuffer())

                            extracted_data = process_pdf(file_path, OUTPUT_DIR)
                            if extracted_data:
                                add_to_index(extracted_data)
                            
                            st.session_state.indexed_pdfs.add(uploaded_file.name)
                            progress_bar.progress((i + 1) / len(files_to_index))
                        except Exception as e:
                            st.error(f"Error processing {uploaded_file.name}: {str(e)}")
                            continue

                    status_placeholder.empty()
                    st.balloons()
                    st.success("🎉 PDF Indexing complete! Your documents are ready for search.")
            else:
                st.warning("📂 Please upload at least one PDF file to get started.")
        
        st.markdown("</div>", unsafe_allow_html=True)

    # Main Search Interface for PDFs
    st.markdown("""
    <div class="search-container">
        <div class="search-header">🔍 Search Through Your PDF Images</div>
        <div style="text-align: center; color: #6c757d; margin-bottom: 1rem;">
            Find any text within images embedded in your PDF documents using advanced OCR technology
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Search history chips
    if st.session_state.search_history:
        st.markdown("### 🕒 Recent Searches")
        cols = st.columns(min(len(st.session_state.search_history), 5))
        for i, query in enumerate(st.session_state.search_history[-5:]):
            if cols[i].button(f"🔍 {query}", key=f"history_pdf_{i}"):
                st.session_state.pdf_search_input = query

    pdf_search_query = st.text_input(
        "",
        placeholder="💭 Enter keywords to search in document images...",
        key="pdf_search_input",
        help="Search for text that appears within images in your PDF documents"
    )

    if pdf_search_query:
        if pdf_search_query not in st.session_state.search_history:
            st.session_state.search_history.append(pdf_search_query)
        st.session_state.total_searches += 1
        
        with st.spinner("🔍 Searching through your documents..."):
            try:
                results = search_keyword(pdf_search_query)
            except Exception as e:
                st.error(f"Search error: {str(e)}")
                results = []
        
        st.markdown(f"""
        <div style="text-align: center; padding: 1rem; background: white; border-radius: 15px; margin: 1rem 0; box-shadow: 0 5px 15px rgba(0,0,0,0.1);">
            <h3>🎯 Found <span style="color: #667eea;">{len(results)}</span> result(s) for '<span class="highlight">{pdf_search_query}</span>'</h3>
        </div>
        """, unsafe_allow_html=True)

        if results:
            for i, result in enumerate(results):
                try:
                    doc_path, page_num, img_path, extracted_text, ocr_data_json = result
                    
                    st.markdown(f"""
                    <div class="result-card">
                        <div class="result-header">
                            <span style="font-size: 1.5rem;">📄</span>
                            <div class="result-title">Result #{i+1}: Found in {os.path.basename(doc_path)} (Page {page_num})</div>
                        </div>
                    """, unsafe_allow_html=True)
                    
                    col1, col2 = st.columns([1, 1])
                    
                    with col1:
                        st.markdown("#### 🖼️ **Image with Highlighted Keywords**")
                        if os.path.exists(img_path) and ocr_data_json:
                            try:
                                image = Image.open(img_path).convert("RGB")
                                draw = ImageDraw.Draw(image)
                                ocr_data = json.loads(ocr_data_json)
                                
                                for bbox, text, conf in ocr_data:
                                    if pdf_search_query.lower() in text.lower():
                                        draw.polygon([tuple(p) for p in bbox], outline="red", width=5)
                                
                                st.image(image, caption=f"🔍 Found '{pdf_search_query}' highlighted in red", use_container_width=True)
                            except Exception as e:
                                st.error(f"⚠️ Could not display image. Error: {e}")
                                if os.path.exists(img_path):
                                    st.image(img_path, caption=f"📄 Page {page_num}", use_container_width=True)
                        else:
                            st.warning("⚠️ Image file not found or no OCR data available.")
                    
                    with col2:
                        st.markdown("#### 📋 **Details & Context**")
                        st.markdown(f"**📂 Document:** `{os.path.basename(doc_path)}`")
                        st.markdown(f"**📖 Page:** `{page_num}`")
                        
                        if extracted_text:
                            highlighted_text = extracted_text.replace(
                                pdf_search_query, 
                                f'<span class="highlight">{pdf_search_query}</span>'
                            )
                            st.markdown("**🔍 Full Extracted Text:**")
                            st.markdown(f"""
                            <div style='height: 250px; overflow-y: auto; border: 2px solid #e0e6ed; 
                                        border-radius: 15px; padding: 15px; background: #f8f9fa;
                                        font-family: monospace; line-height: 1.6;'>
                                {highlighted_text}
                            </div>
                            """, unsafe_allow_html=True)
                        else:
                            st.info("No text extracted from this image.")
                    
                    st.markdown("</div>", unsafe_allow_html=True)
                except Exception as e:
                    st.error(f"Error displaying result #{i+1}: {str(e)}")
                    continue
        else:
            st.markdown(f"""
            <div style="text-align: center; padding: 2rem; background: white; border-radius: 20px; 
                        box-shadow: 0 5px 15px rgba(0,0,0,0.1); margin: 2rem 0;">
                <div style="font-size: 3rem; margin-bottom: 1rem;">🤔</div>
                <h3>No results found for '{pdf_search_query}'</h3>
                <p style="color: #6c757d;">Try different keywords or index more PDF documents</p>
            </div>
            """, unsafe_allow_html=True)

# ==============================================================================
# Video Navigator Tab
# ==============================================================================
with tab2:
    with st.sidebar:
        st.markdown("""
        <div class="sidebar-section">
            <div class="sidebar-header">🎥 Video Control Center</div>
        """, unsafe_allow_html=True)
        
        st.markdown("### 🎬 Upload Video Files")
        video_files = st.file_uploader(
            "Drop your video files here",
            type=["mp4", "mov", "avi", "mkv"],
            accept_multiple_files=True,
            key="video_uploader",
            help="Upload video files to transcribe and search through their audio content"
        )
        
        if video_files:
            st.markdown("### 📋 Uploaded Videos Status")
            st.markdown('<div class="file-status-list">', unsafe_allow_html=True)
            for file in video_files:
                status = "✅ Transcribed" if file.name in st.session_state.indexed_videos else "⏳ Pending"
                st.markdown(f'<div class="file-status-item">🎥 <strong>{file.name}</strong><br><small>{status}</small></div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown("### 🚀 Processing Controls")
        if st.button("🔥 Start Video Indexing", key="video_index_button", help="Begin transcribing your video files"):
            if video_files:
                files_to_index = [f for f in video_files if f.name not in st.session_state.indexed_videos]
                
                if not files_to_index:
                    st.success("🎉 All uploaded video files have already been indexed!")
                else:
                    st.markdown(f"""
                    <div class="loading-container">
                        <div class="loading-emoji">🎬</div>
                        <div><strong>Transcribing {len(files_to_index)} video file(s)...</strong></div>
                        <div style="font-size: 0.9rem; color: #6c757d;">This may take several minutes per video</div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    progress_bar_video = st.progress(0)
                    status_placeholder = st.empty()
                    
                    for i, uploaded_file in enumerate(files_to_index):
                        try:
                            status_placeholder.info(f"🎤 Transcribing '{uploaded_file.name}'... Processing audio...")
                            
                            file_path = os.path.join(VIDEOS_DIR, uploaded_file.name)
                            with open(file_path, "wb") as f:
                                f.write(uploaded_file.getbuffer())

                            extracted_data = process_video(file_path)
                            if extracted_data:
                                add_video_to_index(extracted_data)
                            
                            st.session_state.indexed_videos.add(uploaded_file.name)
                            progress_bar_video.progress((i + 1) / len(files_to_index))
                        except Exception as e:
                            st.error(f"Error processing {uploaded_file.name}: {str(e)}")
                            continue

                    status_placeholder.empty()
                    st.balloons()
                    st.success("🎉 Video Indexing complete! Your videos are ready for search.")
            else:
                st.warning("📂 Please upload at least one video file to get started.")
        
        st.markdown("</div>", unsafe_allow_html=True)
    
    # Main Search Interface for Videos
    st.markdown("""
    <div class="search-container">
        <div class="search-header">🎥 Navigate Your Video Content by Keywords</div>
        <div style="text-align: center; color: #6c757d; margin-bottom: 1rem;">
            Find specific moments in your videos by searching for spoken words using advanced speech recognition
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Search history for videos
    if st.session_state.search_history:
        st.markdown("### 🕒 Recent Searches")
        cols = st.columns(min(len(st.session_state.search_history), 5))
        for i, query in enumerate(st.session_state.search_history[-5:]):
            if cols[i].button(f"🔍 {query}", key=f"history_video_{i}"):
                st.session_state.video_search_input = query

    video_search_query = st.text_input(
        "",
        placeholder="🎯 Enter spoken keywords to find in your videos...",
        key="video_search_input",
        help="Search for words that were spoken in your video content"
    )

    if video_search_query:
        if video_search_query not in st.session_state.search_history:
            st.session_state.search_history.append(video_search_query)
        st.session_state.total_searches += 1
        
        with st.spinner("🎬 Searching through video transcriptions..."):
            try:
                results = search_keyword_in_videos(video_search_query)
            except Exception as e:
                st.error(f"Video search error: {str(e)}")
                results = []
        
        st.markdown(f"""
        <div style="text-align: center; padding: 1rem; background: white; border-radius: 15px; margin: 1rem 0; box-shadow: 0 5px 15px rgba(0,0,0,0.1);">
            <h3>🎯 Found <span style="color: #667eea;">{len(results)}</span> mention(s) of '<span class="highlight">{video_search_query}</span>'</h3>
        </div>
        """, unsafe_allow_html=True)

        if results:
            # Group results by video
            results_by_video = {}
            for result in results:
                try:
                    # Handle different result formats
                    if len(result) >= 2:
                        video_path = result[0]
                        start_time = result[1]
                        
                        # Additional data might be available
                        transcript_text = result[2] if len(result) > 2 else None
                        confidence = result[3] if len(result) > 3 else None
                        
                        if video_path not in results_by_video:
                            results_by_video[video_path] = []
                        results_by_video[video_path].append({
                            'start_time': start_time,
                            'transcript_text': transcript_text,
                            'confidence': confidence
                        })
                except Exception as e:
                    st.warning(f"Error processing result: {str(e)}")
                    continue
            
            for video_path, matches in results_by_video.items():
                try:
                    st.markdown(f"""
                    <div class="result-card">
                        <div class="result-header">
                            <span style="font-size: 1.5rem;">🎥</span>
                            <div class="result-title">Found {len(matches)} time(s) in {os.path.basename(video_path)}</div>
                        </div>
                    """, unsafe_allow_html=True)
                    
                    # Check if video file exists
                    if os.path.exists(video_path):
                        # Show video
                        st.video(video_path)
                        
                        st.markdown("#### 🕒 **Jump to Timestamps**")
                        st.markdown("*Click on any timestamp to jump to that moment in the video*")
                        
                        # Create timestamp grid
                        cols = st.columns(4)
                        col_idx = 0
                        
                        for match in sorted(matches, key=lambda x: x['start_time']):
                            start_time = match['start_time']
                            transcript_text = match.get('transcript_text', '')
                            
                            # Format timestamp
                            try:
                                timestamp_str = str(datetime.timedelta(seconds=int(float(start_time))))
                            except (ValueError, TypeError):
                                timestamp_str = f"{start_time}s"
                            
                            # Create button for timestamp
                            button_key = f"{os.path.basename(video_path)}_{start_time}_{col_idx}"
                            if cols[col_idx].button(
                                f"⏱️ {timestamp_str}", 
                                key=button_key,
                                help=f"Jump to {timestamp_str}"
                            ):
                                try:
                                    # Try to jump to timestamp
                                    st.video(video_path, start_time=int(float(start_time)))
                                    st.success(f"🎯 Jumped to {timestamp_str}")
                                except Exception as e:
                                    st.warning(f"Could not jump to timestamp: {str(e)}")
                            
                            col_idx = (col_idx + 1) % 4
                        
                        # Show transcript context if available
                        transcript_contexts = [m.get('transcript_text', '') for m in matches if m.get('transcript_text')]
                        if transcript_contexts:
                            st.markdown("#### 📝 **Transcript Context**")
                            for i, context in enumerate(transcript_contexts):
                                if context and context.strip():
                                    # Highlight the search query in context
                                    highlighted_context = context
                                    if video_search_query.lower() in context.lower():
                                        import re
                                        highlighted_context = re.sub(
                                            f"({re.escape(video_search_query)})", 
                                            r'<span class="highlight">\1</span>', 
                                            context, 
                                            flags=re.IGNORECASE
                                        )
                                    
                                    st.markdown(f"""
                                    <div class="transcript-content">
                                        <strong>Context #{i+1}:</strong><br>
                                        {highlighted_context}
                                    </div>
                                    """, unsafe_allow_html=True)
                    else:
                        st.error(f"❌ Video file not found: {video_path}")
                        st.info("The video may have been moved or deleted. Please re-upload the video.")
                    
                    st.markdown("</div>", unsafe_allow_html=True)
                    
                except Exception as e:
                    st.error(f"Error displaying video results: {str(e)}")
                    st.write(f"Debug info - Video path: {video_path}")
                    continue
        else:
            st.markdown(f"""
            <div style="text-align: center; padding: 2rem; background: white; border-radius: 20px; 
                        box-shadow: 0 5px 15px rgba(0,0,0,0.1); margin: 2rem 0;">
                <div style="font-size: 3rem; margin-bottom: 1rem;">🤔</div>
                <h3>No results found for '{video_search_query}'</h3>
                <p style="color: #6c757d;">Try different keywords or index more video files</p>
                <div style="margin-top: 1rem; font-size: 0.9rem; color: #6c757d;">
                    <strong>Tips:</strong><br>
                    • Make sure your videos have been fully transcribed<br>
                    • Try shorter, more specific keywords<br>
                    • Check if the audio quality is clear enough for transcription
                </div>
            </div>
            """, unsafe_allow_html=True)

# Debug Section (only show if there are errors)
if st.checkbox("🐛 Show Debug Information", help="Toggle to show debug information"):
    st.markdown("### 🔧 Debug Information")
    
    col1, col2 = st.columns(2)
    with col1:
        st.write("**Session State:**")
        st.json({
            "indexed_pdfs": list(st.session_state.indexed_pdfs),
            "indexed_videos": list(st.session_state.indexed_videos),
            "search_history": st.session_state.search_history[-5:],  # Last 5 searches
            "total_searches": st.session_state.total_searches
        })
    
    with col2:
        st.write("**Directory Contents:**")
        for dir_name in [DOCUMENTS_DIR, VIDEOS_DIR, OUTPUT_DIR]:
            if os.path.exists(dir_name):
                files = os.listdir(dir_name)
                st.write(f"**{dir_name}:** {len(files)} files")
                if files:
                    st.write(files[:5])  # Show first 5 files
            else:
                st.write(f"**{dir_name}:** Directory not found")

# Beautiful Footer
st.markdown("""
<div class="footer">
    <h3>✨ VisionVerse - Where Documents Meet Intelligence ✨</h3>
    <p>Empowering researchers and professionals with cutting-edge AI-powered search capabilities</p>
    <div style="margin-top: 1rem; opacity: 0.8;">
        🔍 Advanced OCR Technology • 🎤 Speech Recognition • 🤖 AI-Powered Search Engine • 🌟 Intelligent Document Analysis
    </div>
    <div style="margin-top: 1rem; font-size: 0.9rem; opacity: 0.7;">
        Transform your research workflow • Navigate through complex documents • Find information instantly
    </div>
</div>
""", unsafe_allow_html=True)