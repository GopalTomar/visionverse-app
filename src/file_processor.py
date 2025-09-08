import streamlit as st ### Step 1: Import Streamlit
import fitz  # PyMuPDF
import easyocr
import os
import json
from moviepy.editor import VideoFileClip
import whisper_timestamped as whisper
import tempfile

# ==============================================================================
# --- Cached Model Loading Functions ---
# These functions will run only once, and their results will be stored in memory.
# This prevents the app from crashing on startup by loading models on demand.
# ==============================================================================

### Step 2: Create a cached function for the EasyOCR model
@st.cache_resource
def load_easyocr_model():
    """Loads the EasyOCR reader model into memory."""
    print("Loading EasyOCR model for the first time...")
    reader = easyocr.Reader(['en'])
    print("EasyOCR model loaded successfully.")
    return reader

### Step 3: Create a cached function for the Whisper model
@st.cache_resource
def load_whisper_model():
    """Loads the Whisper model into memory."""
    print("Loading Whisper model for the first time...")
    model = whisper.load_model("base", device="cpu")
    print("Whisper model loaded successfully.")
    return model

# ==============================================================================
# --- PDF Processing ---
# ==============================================================================

def extract_text_from_image(image_bytes, reader):
    """
    Performs OCR on an image to extract text along with its bounding box.
    """
    try:
        result = reader.readtext(image_bytes, detail=1)
        return result
    except Exception as e:
        print(f"Error during OCR: {e}")
        return []

def process_pdf(pdf_path, output_dir_base="output/extracted_images"):
    """
    Extracts images from a PDF, performs OCR to get text and bounding boxes,
    and returns a list of dictionaries with the extracted data.
    """
    ### Step 4: Load the OCR model using the cached function inside the processor
    reader = load_easyocr_model()

    pdf_filename = os.path.basename(pdf_path)
    pdf_name_without_ext = os.path.splitext(pdf_filename)[0]
    specific_output_dir = os.path.join(output_dir_base, pdf_name_without_ext)

    if not os.path.exists(specific_output_dir):
        os.makedirs(specific_output_dir)

    doc = fitz.open(pdf_path)
    extracted_data = []
    image_count = 0

    for page_num in range(len(doc)):
        page = doc.load_page(page_num)
        image_list = page.get_images(full=True)

        if image_list:
            for img_index, img in enumerate(image_list):
                xref = img[0]
                base_image = doc.extract_image(xref)
                image_bytes = base_image["image"]
                image_ext = base_image["ext"]

                ocr_results = extract_text_from_image(image_bytes, reader)

                if ocr_results:
                    image_count += 1
                    
                    serializable_results = []
                    for bbox, text, conf in ocr_results:
                        serializable_bbox = [[int(p[0]), int(p[1])] for p in bbox]
                        serializable_conf = float(conf)
                        serializable_results.append((serializable_bbox, text, serializable_conf))
                    
                    ocr_data_json = json.dumps(serializable_results)
                    full_text = ' '.join([text for _, text, _ in ocr_results])
                    image_filename = f"image_{page_num + 1}_{img_index + 1}.{image_ext}"
                    image_save_path = os.path.join(specific_output_dir, image_filename)

                    with open(image_save_path, "wb") as f:
                        f.write(image_bytes)

                    extracted_data.append({
                        "document_path": pdf_path,
                        "page_number": page_num + 1,
                        "image_path": image_save_path,
                        "extracted_text": full_text,
                        "ocr_data": ocr_data_json
                    })
    return extracted_data

# ==============================================================================
# --- Video Processing ---
# ==============================================================================

def process_video(video_path):
    """
    Extracts audio from a video, performs timestamped speech-to-text,
    and returns a list of dictionaries with the word, start, and end times.
    """
    ### Step 5: Load the Whisper model using the cached function inside the processor
    model = load_whisper_model()

    print(f"--- Processing video: {video_path} ---")
    audio_path = None
    extracted_data = []

    try:
        video = VideoFileClip(video_path)
        
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmpfile:
            audio_path = tmpfile.name
        
        video.audio.write_audiofile(audio_path, codec='pcm_s16le')
        video.close()

        print(f"[+] Extracted audio to {audio_path}")
        print("[*] Starting transcription...")
        
        result = whisper.transcribe(model, audio_path, fp16=False)
        
        for segment in result['segments']:
            for word in segment['words']:
                extracted_data.append({
                    'video_path': video_path,
                    'word': word['text'],
                    'start_time': word['start'],
                    'end_time': word['end']
                })
        
        print(f"[*] Successfully transcribed {len(extracted_data)} words.")
        
    except Exception as e:
        print(f"Error processing video {video_path}: {e}")
        
    finally:
        if audio_path and os.path.exists(audio_path):
            os.remove(audio_path)
            
    return extracted_data