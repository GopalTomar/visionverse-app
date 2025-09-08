

import fitz  # PyMuPDF
import easyocr
from PIL import Image
import io
import os
import json
import numpy # Import numpy to check for its types
from moviepy.editor import VideoFileClip
import whisper_timestamped as whisper
import tempfile

# ==============================================================================
# --- DEFINITIVE FIX FOR FFMPEG PATH ON WINDOWS ---
# This block explicitly adds the directory containing ffmpeg.exe to the script's
# runtime PATH. This is the most reliable way to ensure whisper can find it.
#
# IMPORTANT: Make sure this path ('C:/FFmpeg/bin') is correct for your system.
# It should be the folder where you placed the unzipped FFmpeg files.
# ==============================================================================
ffmpeg_path = "C:/FFmpeg/bin"
if ffmpeg_path not in os.environ['PATH']:
    os.environ['PATH'] += os.pathsep + ffmpeg_path
# ==============================================================================

# Initialize the OCR reader for images
reader = easyocr.Reader(['en'])

def extract_text_from_image(image_bytes):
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
            # This print statement is for verbosity, can be removed if desired
            # print(f"[+] Found {len(image_list)} images on page {page_num + 1}")
            for img_index, img in enumerate(image_list):
                xref = img[0]
                base_image = doc.extract_image(xref)
                image_bytes = base_image["image"]
                image_ext = base_image["ext"]

                ocr_results = extract_text_from_image(image_bytes)

                if ocr_results:
                    image_count += 1
                    
                    serializable_results = []
                    for bbox, text, conf in ocr_results:
                        serializable_bbox = [[int(p[0]), int(p[1])] for p in bbox]
                        serializable_conf = float(conf)
                        serializable_results.append((serializable_bbox, text, serializable_conf))
                    
                    ocr_data_json = json.dumps(serializable_results)
                    full_text = ' '.join([text for bbox, text, conf in ocr_results])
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

    # This print statement is for verbosity, can be removed if desired
    # print(f"[*] Extracted text from {image_count} images in {pdf_path}")
    return extracted_data

def process_video(video_path):
    """
    Extracts audio from a video, performs timestamped speech-to-text,
    and returns a list of dictionaries with the word, start, and end times.
    """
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
        print("[*] Starting transcription... (This may take a long time)")

        model = whisper.load_model("base", device="cpu")
        
        # Using fp16=False is more stable on CPU
        result = whisper.transcribe(model, audio_path, fp16=False)
        
        for segment in result['segments']:
            for word in segment['words']:
                extracted_data.append({
                    'video_path': video_path,
                    'word': word['text'],
                    'start_time': word['start'],
                    'end_time': word['end']
                })
        
        print(f"[*] Successfully transcribed {len(extracted_data)} words from {video_path}")
        
    except Exception as e:
        print(f"Error processing video {video_path}: {e}")
        
    finally:
        if audio_path and os.path.exists(audio_path):
            os.remove(audio_path)
            
    return extracted_data

