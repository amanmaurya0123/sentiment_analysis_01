# from flask import Flask, request, jsonify
# from flask_cors import CORS
# from pydantic import BaseModel, ValidationError
# from typing import Optional, List
# import re
# import os
# import io
# import speech_recognition as sr
# from werkzeug.utils import secure_filename
# from pydub import AudioSegment
# from PyPDF2 import PdfReader
# from docx import Document
# import pandas as pd
# from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
# from textblob import TextBlob
# from datetime import datetime, timezone
# import tempfile
# import logging
# from utils import (
#     validate_text_input, validate_file_upload, validate_audio_file,
#     sanitize_filename, extract_text_safely, validate_sentiment_analysis_result,
#     create_error_response, ValidationError as CustomValidationError
# )

# app = Flask(__name__)
# CORS(app)

# # Configure logging
# logging.basicConfig(level=logging.INFO)
# logger = logging.getLogger(__name__)

# # Configure file upload settings
# # UPLOAD_FOLDER = 'uploads'
# ALLOWED_EXTENSIONS = {'txt', 'pdf', 'doc', 'docx', 'xls', 'xlsx'}
# MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB max file size

# # app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
# app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# # Create uploads directory if it doesn't exist
# # os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# _vader = SentimentIntensityAnalyzer()

# # Initialize speech recognizer
# recognizer = sr.Recognizer()

# class SentimentRequest(BaseModel):
#     text:      str
#     user_id:   Optional[str] = None
#     timestamp: Optional[str] = None

# class SentimentResponse(BaseModel):
#     text:            str
#     sentiment:       str
#     emotion:         str
#     display_emotion: dict
#     color:           str
#     score:           float
#     textblob:        dict
#     vader:           dict
#     confidence:      float
#     timestamp:       str
#     source:          Optional[str] = None

# DISPLAY_EMOTION_MAP = {
#     "excited": {
#         "key":   "excited",
#         "label": "Excited",
#         "emoji": "🤩",
#         "color": "#7c3aed",
#         "bg":    "#ede9fe",
#         "border":"rgba(124, 58, 237, 0.2)",
#     },
#     "happy": {
#         "key":   "happy",
#         "label": "Happy",
#         "emoji": "😊",
#         "color": "#059669",
#         "bg":    "#d1fae5",
#         "border":"rgba(5, 150, 105, 0.2)",
#     },
#     "neutral": {
#         "key":   "neutral",
#         "label": "Neutral",
#         "emoji": "😐",
#         "color": "#d97706",
#         "bg":    "#fef3c7",
#         "border":"rgba(217, 119, 6, 0.2)",
#     },
#     "unhappy": {
#         "key":   "unhappy",
#         "label": "Unhappy",
#         "emoji": "😢",
#         "color": "#2563eb",
#         "bg":    "#dbeafe",
#         "border":"rgba(37, 99, 235, 0.2)",
#     },
#     "frustrated": {
#         "key":   "frustrated",
#         "label": "Frustrated",
#         "emoji": "😤",
#         "color": "#dc2626",
#         "bg":    "#fee2e2",
#         "border":"rgba(220, 38, 38, 0.2)",
#     },
# }

# def allowed_file(filename):
#     return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# def extract_text_from_pdf(file_content):
#     """Extract text from PDF file content"""
#     try:
#         pdf_reader = PdfReader(io.BytesIO(file_content))
#         text = ""
#         for page in pdf_reader.pages:
#             text += page.extract_text() + "\n"
#         return text.strip()
#     except Exception as e:
#         logger.error(f"Error extracting text from PDF: {e}")
#         raise ValueError("Failed to extract text from PDF file")

# def extract_text_from_docx(file_content):
#     """Extract text from DOCX file content"""
#     try:
#         doc = Document(io.BytesIO(file_content))
#         text = ""
#         for paragraph in doc.paragraphs:
#             text += paragraph.text + "\n"
#         return text.strip()
#     except Exception as e:
#         logger.error(f"Error extracting text from DOCX: {e}")
#         raise ValueError("Failed to extract text from DOCX file")

# def extract_text_from_excel(file_content):
#     """Extract text from Excel file content"""
#     try:
#         df = pd.read_excel(io.BytesIO(file_content))
#         # Convert all columns to strings and join them
#         text = ""
#         for column in df.columns:
#             text += df[column].astype(str).str.cat(sep=' ') + "\n"
#         return text.strip()
#     except Exception as e:
#         logger.error(f"Error extracting text from Excel: {e}")
#         raise ValueError("Failed to extract text from Excel file")

# def extract_text_from_txt(file_content):
#     """Extract text from TXT file content"""
#     try:
#         # Try to decode as UTF-8 first, then fallback to other encodings
#         try:
#             text = file_content.decode('utf-8')
#         except UnicodeDecodeError:
#             text = file_content.decode('latin-1')
#         return text.strip()
#     except Exception as e:
#         logger.error(f"Error extracting text from TXT: {e}")
#         raise ValueError("Failed to extract text from TXT file")

# # def speech_to_text(audio_file_path):
# #     """Convert speech to text using speech recognition"""
# #     try:
# #         with sr.AudioFile(audio_file_path) as source:
# #             audio_data = recognizer.record(source)
# #             # Try Google's speech recognition first
# #             # recognizer → object from speech_recognition library
# #             # audio_data → recorded microphone audio
# #             # recognize_google() → sends audio to Google's speech-to-text API
# #             try:
# #                 text = recognizer.recognize_google(audio_data)
# #                 return text
# #             except sr.UnknownValueError:
    
# #                 text = recognizer.recognize_sphinx(audio_data)
# #                 return text
# #     except Exception as e:
# #         logger.error(f"Error in speech recognition: {e}")
# #         raise ValueError("Failed to convert speech to text")


# AudioSegment.converter = r"C:\Users\Aman.Maurya\Downloads\ffmpeg-2026-05-11-git-17bc88e67f-full_build\bin\ffmpeg.exe"

# AudioSegment.ffprobe = r"C:\Users\Aman.Maurya\Downloads\ffmpeg-2026-05-11-git-17bc88e67f-full_build\bin\ffprobe.exe"


# def speech_to_text(audio_file_path):
#     """Convert speech to text"""

#     wav_path = None

#     try:
#         extension = audio_file_path.split(".")[-1].lower()

#         # Convert non-wav files to wav
#         if extension != "wav":

#             wav_temp = tempfile.NamedTemporaryFile(
#                 delete=False,
#                 suffix=".wav"
#             )

#             wav_path = wav_temp.name

#             # IMPORTANT: close file immediately
#             wav_temp.close()

#             audio = AudioSegment.from_file(audio_file_path)

#             audio.export(wav_path, format="wav")

#             audio_file_path = wav_path

#         with sr.AudioFile(audio_file_path) as source:

#             recognizer.adjust_for_ambient_noise(
#                 source,
#                 duration=0.5
#             )

#             audio_data = recognizer.record(source)

#             text = recognizer.recognize_google(audio_data)

#             return text

#     except Exception as e:
#         logger.exception(f"Speech recognition failed: {e}")

#         raise ValueError(
#             f"Failed to convert speech to text: {str(e)}"
#         )

#     finally:
#         # cleanup temp wav
#         if wav_path and os.path.exists(wav_path):
#             try:
#                 os.remove(wav_path)
#             except Exception as cleanup_error:
#                 logger.warning(
#                     f"Failed to delete temp wav: {cleanup_error}"
#                 )


# def get_display_emotion(label: str, score: float) -> dict:
#     if label == "positive":
#         if abs(score) >= 0.5:
#             return DISPLAY_EMOTION_MAP["excited"]
#         return DISPLAY_EMOTION_MAP["happy"]
#     elif label == "negative":
#         return DISPLAY_EMOTION_MAP["unhappy"]
#     return DISPLAY_EMOTION_MAP["neutral"]

# def analyse_enhanced(text: str, source: str = None, user_id: str = None, timestamp: str = None) -> dict:
#     # VADER analysis
#     vader_raw = _vader.polarity_scores(text)
#     compound = vader_raw["compound"]
    
#     # TextBlob analysis
#     blob = TextBlob(text)
    
#     # Determine sentiment label
#     if compound >= 0.05:
#         label = "positive"
#     elif compound <= -0.05:
#         label = "negative"
#     else:
#         label = "neutral"
    
#     # Get display emotion
#     display_emotion = get_display_emotion(label, compound)
    
#     return {
#         "text": text,
#         "sentiment": label,
#         "emotion": "Neutral",
#         "display_emotion": display_emotion,
#         "color": display_emotion["color"],
#         "score": round(compound, 4),
#         "textblob": {
#             "polarity": round(blob.sentiment.polarity, 4),
#             "subjectivity": round(blob.sentiment.subjectivity, 4),
#         },
#         "vader": {
#             "positive": round(vader_raw["pos"], 4),
#             "neutral":  round(vader_raw["neu"], 4),
#             "negative": round(vader_raw["neg"], 4),
#             "compound": round(compound, 4),
#         },
#         "confidence": abs(compound),
#         "timestamp": timestamp or datetime.now(timezone.utc).isoformat(),
#         "source": source
#     }

# @app.route("/", methods=["GET"])
# def index():
#     return jsonify({
#         "service": "sentiment-analysis-enhanced",
#         "status": "running",
#         "features": ["text", "voice", "file_upload"],
#         "supported_formats": list(ALLOWED_EXTENSIONS)
#     }), 200

# @app.route("/analyze", methods=["POST"])
# def analyze_text():
#     """Analyze text input"""
#     try:
#         body = request.get_json(force=True, silent=True) or {}
        
#         # Validate request body
#         if not body:
#             return create_error_response("No request body provided")
        
#         req = SentimentRequest(**body)
        
#         # Validate and clean text input
#         cleaned_text = validate_text_input(req.text)
        
#         result = analyse_enhanced(
#             text=cleaned_text,
#             source="direct_text",
#             user_id=req.user_id,
#             timestamp=req.timestamp,
#         )

#         # Validate and sanitize result
#         validated_result = validate_sentiment_analysis_result(result)
#         response = SentimentResponse(**validated_result)
        
#         return jsonify(response.model_dump()), 200
        
#     except (ValidationError, CustomValidationError) as e:
#         logger.warning(f"Validation error in analyze_text: {e}")
#         return create_error_response(str(e), 400)
#     except Exception as e:
#         logger.error(f"Unexpected error in analyze_text: {e}")
#         return create_error_response("Internal server error", 500)

# # @app.route("/analyze-voice", methods=["POST"])
# # def analyze_voice():
# #     """Analyze voice input"""
# #     temp_audio_path = None
    
# #     try:
# #         if 'audio' not in request.files:
# #             return create_error_response("No audio file provided")
        
# #         file = request.files['audio']
# #         if file.filename == '':
# #             return create_error_response("No audio file selected")
        
        
# #         filename = validate_audio_file(file)
# #         # temp_audio_path = validate_audio_file(file)
        
       
# #         safe_filename = sanitize_filename(filename)
# #         with tempfile.NamedTemporaryFile(delete=False, suffix=f'_{safe_filename}') as temp_file:
# #             file.save(temp_file.name)
# #             temp_audio_path = temp_file.name
        
# #         try:
           
# #             text = speech_to_text(temp_audio_path)
            
# #             if not text or not text.strip():
# #                 return create_error_response("Could not recognize speech from audio")
            
          
# #             cleaned_text = validate_text_input(text, max_length=1000)  # Shorter limit for voice
            
            
# #             result = analyse_enhanced(
# #                 text=cleaned_text,
# #                 source="voice_input",
# #                 timestamp=datetime.now(timezone.utc).isoformat()
# #             )
            
# #             # Add transcription info
# #             result["transcription"] = cleaned_text
# #             result["original_filename"] = filename
            
           
# #             validated_result = validate_sentiment_analysis_result(result)
# #             response = SentimentResponse(**validated_result)
            
# #             return jsonify(response.model_dump()), 200
            
# #         finally:
            
# #             if temp_audio_path and os.path.exists(temp_audio_path):
# #                 try:
# #                     os.unlink(temp_audio_path)
# #                 except Exception as cleanup_error:
# #                     logger.warning(f"Failed to cleanup temp file {temp_audio_path}: {cleanup_error}")
                
# #     except (ValidationError, CustomValidationError) as e:
# #         logger.warning(f"Validation error in analyze_voice: {e}")
# #         return create_error_response(str(e), 400)
# #     except Exception as e:
# #         logger.error(f"Error processing voice input: {e}")
# #         return create_error_response("Failed to process voice input", 500)




# @app.route("/analyze-voice", methods=["POST"])
# def analyze_voice():
#     """Analyze voice input"""

#     temp_audio_path = None

#     try:
#         if "audio" not in request.files:
#             return create_error_response("No audio file provided", 400)

#         file = request.files["audio"]

#         if file.filename == "":
#             return create_error_response("No audio file selected", 400)

#         filename = file.filename

#         logger.info(f"📥 Received file: {filename}")

#         allowed_extensions = {
#             "wav",
#             "webm",
#             "ogg",
#             "mp3",
#             "m4a"
#         }

#         extension = filename.rsplit(".", 1)[-1].lower()

#         if extension not in allowed_extensions:
#             return create_error_response(
#                 f"Unsupported audio format: {extension}",
#                 400
#             )

#         safe_filename = sanitize_filename(filename)

#         with tempfile.NamedTemporaryFile(
#             delete=False,
#             suffix=f".{extension}"
#         ) as temp_file:

#             file.save(temp_file.name)
#             temp_audio_path = temp_file.name

#         logger.info(f"💾 Temp file saved: {temp_audio_path}")

#         if not os.path.exists(temp_audio_path):
#             return create_error_response(
#                 "Audio file was not saved correctly",
#                 500
#             )

#         file_size = os.path.getsize(temp_audio_path)

#         logger.info(f"📦 File size: {file_size} bytes")

#         if file_size == 0:
#             return create_error_response(
#                 "Uploaded audio file is empty",
#                 400
#             )

#         # Speech to text
#         text = speech_to_text(temp_audio_path)

#         logger.info(f"📝 Transcription: {text}")

#         if not text or not text.strip():
#             return create_error_response(
#                 "Could not recognize speech from audio",
#                 400
#             )

#         cleaned_text = validate_text_input(
#             text,
#             max_length=1000
#         )

#         result = analyse_enhanced(
#             text=cleaned_text,
#             source="voice_input",
#             timestamp=datetime.now(timezone.utc).isoformat()
#         )

#         result["transcription"] = cleaned_text
#         result["original_filename"] = filename

#         validated_result = validate_sentiment_analysis_result(result)

#         response = SentimentResponse(**validated_result)

#         return jsonify(response.model_dump()), 200

#     except (ValidationError, CustomValidationError) as e:
#         logger.warning(f"⚠️ Validation error: {e}")

#         return create_error_response(str(e), 400)

#     except Exception as e:
#         logger.exception("❌ Voice processing failed")

#         return create_error_response(str(e), 500)

#     finally:
#         if temp_audio_path and os.path.exists(temp_audio_path):
#             try:
#                 os.unlink(temp_audio_path)
#                 logger.info("🗑️ Temp audio file deleted")
#             except Exception as cleanup_error:
#                 logger.warning(
#                     f"Failed to cleanup temp file: {cleanup_error}"
#                 )


# @app.route("/analyze-file", methods=["POST"])
# def analyze_file():
#     """Analyze text from uploaded file"""
#     try:
#         if 'file' not in request.files:
#             return create_error_response("No file provided")
        
#         file = request.files['file']
#         if file.filename == '':
#             return create_error_response("No file selected")
        
        
#         filename, file_ext = validate_file_upload(file, ALLOWED_EXTENSIONS)
        
       
#         file_content = file.read()
        
       
#         try:
#             if file_ext == 'txt':
#                 text = extract_text_from_txt(file_content)
#             elif file_ext == 'pdf':
#                 text = extract_text_from_pdf(file_content)
#             elif file_ext in ['doc', 'docx']:
#                 text = extract_text_from_docx(file_content)
#             elif file_ext in ['xls', 'xlsx']:
#                 text = extract_text_from_excel(file_content)
#             else:
#                 return create_error_response("Unsupported file type")
#         except Exception as extract_error:
#             logger.error(f"Text extraction failed for {file_ext}: {extract_error}")
#             return create_error_response(f"Failed to extract text from {file_ext.upper()} file")
        
#         if not text or not text.strip():
#             return create_error_response("No text could be extracted from the file")
        
#         # Safely extract and limit text
#         cleaned_text = extract_text_safely(text, 50000)  # 50k characters limit
        
#         # Analyze extracted text
#         result = analyse_enhanced(
#             text=cleaned_text,
#             source=f"file_upload_{file_ext}",
#             timestamp=datetime.now(timezone.utc).isoformat()
#         )
        
#         # Add file info
#         result["file_info"] = {
#             "filename": sanitize_filename(filename),
#             "file_size": len(file_content),
#             "file_type": file_ext,
#             "extracted_length": len(cleaned_text)
#         }
        
#         # Validate and sanitize result
#         validated_result = validate_sentiment_analysis_result(result)
#         response = SentimentResponse(**validated_result)
        
#         return jsonify(response.model_dump()), 200
        
#     except (ValidationError, CustomValidationError) as e:
#         logger.warning(f"Validation error in analyze_file: {e}")
#         return create_error_response(str(e), 400)
#     except Exception as e:
#         logger.error(f"Error processing file: {e}")
#         return create_error_response("Failed to process file", 500)

# @app.errorhandler(413)
# def too_large(e):
#     return jsonify({"error": "File too large", "max_size": "16MB"}), 413

# @app.errorhandler(404)
# def not_found(e):
#     return jsonify({"error": "Endpoint not found"}), 404

# @app.errorhandler(500)
# def internal_error(e):
#     return jsonify({"error": "Internal server error"}), 500

# if __name__ == "__main__":
#     port = int(os.environ.get("PORT", 5002))
#     print(f"🐍 Python enhanced sentiment service running on http://localhost:{port}")
#     print(f"📁 Supported file formats: {', '.join(ALLOWED_EXTENSIONS)}")
#     print(f"🎤 Voice input enabled")
#     app.run(host="0.0.0.0", port=port, debug=True)



# import os

# # IMPORTANT: add ffmpeg path BEFORE importing pydub
# os.environ["PATH"] += os.pathsep + r"C:\Users\Aman.Maurya\Downloads\ffmpeg-2026-05-11-git-17bc88e67f-full_build\bin"

# from flask import Flask, request, jsonify
# from flask_cors import CORS
# from pydantic import BaseModel, ValidationError
# from typing import Optional
# import io
# import speech_recognition as sr
# from werkzeug.utils import secure_filename
# from pydub import AudioSegment
# from PyPDF2 import PdfReader
# from docx import Document
# import pandas as pd
# from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
# from textblob import TextBlob
# from datetime import datetime, timezone
# import tempfile
# import logging

# from utils import (
#     validate_text_input,
#     validate_file_upload,
#     sanitize_filename,
#     extract_text_safely,
#     validate_sentiment_analysis_result,
#     create_error_response,
#     ValidationError as CustomValidationError
# )

# app = Flask(__name__)
# CORS(app)

# # logging
# logging.basicConfig(level=logging.INFO)
# logger = logging.getLogger(__name__)

# # constants
# ALLOWED_EXTENSIONS = {
#     "txt",
#     "pdf",
#     "doc",
#     "docx",
#     "xls",
#     "xlsx"
# }

# MAX_FILE_SIZE = 16 * 1024 * 1024

# app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_SIZE

# # sentiment analyzer
# _vader = SentimentIntensityAnalyzer()

# # speech recognizer
# recognizer = sr.Recognizer()


# class SentimentRequest(BaseModel):
#     text: str
#     user_id: Optional[str] = None
#     timestamp: Optional[str] = None


# class SentimentResponse(BaseModel):
#     text: str
#     sentiment: str
#     emotion: str
#     display_emotion: dict
#     color: str
#     score: float
#     textblob: dict
#     vader: dict
#     confidence: float
#     timestamp: str
#     source: Optional[str] = None


# DISPLAY_EMOTION_MAP = {
#     "excited": {
#         "key": "excited",
#         "label": "Excited",
#         "emoji": "🤩",
#         "color": "#7c3aed",
#         "bg": "#ede9fe",
#         "border": "rgba(124, 58, 237, 0.2)",
#     },
#     "happy": {
#         "key": "happy",
#         "label": "Happy",
#         "emoji": "😊",
#         "color": "#059669",
#         "bg": "#d1fae5",
#         "border": "rgba(5, 150, 105, 0.2)",
#     },
#     "neutral": {
#         "key": "neutral",
#         "label": "Neutral",
#         "emoji": "😐",
#         "color": "#d97706",
#         "bg": "#fef3c7",
#         "border": "rgba(217, 119, 6, 0.2)",
#     },
#     "unhappy": {
#         "key": "unhappy",
#         "label": "Unhappy",
#         "emoji": "😢",
#         "color": "#2563eb",
#         "bg": "#dbeafe",
#         "border": "rgba(37, 99, 235, 0.2)",
#     },
#     "frustrated": {
#         "key": "frustrated",
#         "label": "Frustrated",
#         "emoji": "😤",
#         "color": "#dc2626",
#         "bg": "#fee2e2",
#         "border": "rgba(220, 38, 38, 0.2)",
#     },
# }


# def allowed_file(filename):
#     return (
#         "." in filename and
#         filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
#     )


# def extract_text_from_pdf(file_content):

#     try:
#         pdf_reader = PdfReader(io.BytesIO(file_content))

#         text = ""

#         for page in pdf_reader.pages:
#             extracted = page.extract_text()

#             if extracted:
#                 text += extracted + "\n"

#         return text.strip()

#     except Exception as e:
#         logger.exception(f"PDF extraction failed: {e}")

#         raise ValueError("Failed to extract text from PDF")


# def extract_text_from_docx(file_content):

#     try:
#         doc = Document(io.BytesIO(file_content))

#         text = ""

#         for paragraph in doc.paragraphs:
#             text += paragraph.text + "\n"

#         return text.strip()

#     except Exception as e:
#         logger.exception(f"DOCX extraction failed: {e}")

#         raise ValueError("Failed to extract text from DOCX")


# # def extract_text_from_excel(file_content):

# #     try:
# #         df = pd.read_excel(io.BytesIO(file_content))

# #         text = ""

# #         for column in df.columns:
# #             text += df[column].astype(str).str.cat(sep=" ") + "\n"

# #         return text.strip()

# #     except Exception as e:
# #         logger.exception(f"Excel extraction failed: {e}")

# #         raise ValueError("Failed to extract text from Excel")


# def extract_text_from_txt(file_content):

#     try:

#         try:
#             text = file_content.decode("utf-8")

#         except UnicodeDecodeError:
#             text = file_content.decode("latin-1")

#         return text.strip()

#     except Exception as e:
#         logger.exception(f"TXT extraction failed: {e}")

#         raise ValueError("Failed to extract text from TXT")

# # FFmpeg configuration
# ffmpeg_path = r"C:\Users\Aman.Maurya\Downloads\ffmpeg-2026-05-11-git-17bc88e67f-full_build\bin"

# AudioSegment.converter = os.path.join(ffmpeg_path, "ffmpeg.exe")
# AudioSegment.ffprobe = os.path.join(ffmpeg_path, "ffprobe.exe")

# # Add ffmpeg to system PATH for current Python process
# os.environ["PATH"] += os.pathsep + ffmpeg_path

# print("FFmpeg Path:", AudioSegment.converter)
# print("FFprobe Path:", AudioSegment.ffprobe)

# def speech_to_text(audio_file_path):

#     wav_path = None

#     try:

#         extension = audio_file_path.split(".")[-1].lower()

#         # convert non wav to wav
#         if extension != "wav":

#             temp_wav = tempfile.NamedTemporaryFile(
#                 delete=False,
#                 suffix=".wav"
#             )

#             wav_path = temp_wav.name

#             temp_wav.close()

#             logger.info(f"🎵 Converting {extension} to wav")

#             audio = AudioSegment.from_file(audio_file_path)

#             audio.export(wav_path, format="wav")

#             audio_file_path = wav_path

#         logger.info(f"🎤 Reading audio: {audio_file_path}")

#         with sr.AudioFile(audio_file_path) as source:

#             recognizer.adjust_for_ambient_noise(
#                 source,
#                 duration=0.5
#             )

#             audio_data = recognizer.record(source)

#             logger.info("🧠 Converting speech to text")

#             text = recognizer.recognize_google(audio_data)

#             return text

#     except sr.UnknownValueError:

#         raise ValueError(
#             "Could not understand the audio"
#         )

#     except sr.RequestError as e:

#         raise ValueError(
#             f"Google Speech API error: {str(e)}"
#         )

#     except Exception as e:

#         logger.exception(f"Speech recognition failed: {e}")

#         raise ValueError(
#             f"Failed to convert speech to text: {str(e)}"
#         )

#     finally:

#         if wav_path and os.path.exists(wav_path):

#             try:
#                 os.remove(wav_path)

#                 logger.info("🗑️ Temp wav deleted")

#             except Exception as cleanup_error:
#                 logger.warning(
#                     f"Failed to delete temp wav: {cleanup_error}"
#                 )


# def get_display_emotion(label, score):

#     if label == "positive":

#         if abs(score) >= 0.5:
#             return DISPLAY_EMOTION_MAP["excited"]

#         return DISPLAY_EMOTION_MAP["happy"]

#     elif label == "negative":

#         return DISPLAY_EMOTION_MAP["unhappy"]

#     return DISPLAY_EMOTION_MAP["neutral"]


# def analyse_enhanced(
#     text,
#     source=None,
#     user_id=None,
#     timestamp=None
# ):

#     vader_raw = _vader.polarity_scores(text)

#     compound = vader_raw["compound"]

#     blob = TextBlob(text)

#     if compound >= 0.05:
#         label = "positive"

#     elif compound <= -0.05:
#         label = "negative"

#     else:
#         label = "neutral"

#     display_emotion = get_display_emotion(
#         label,
#         compound
#     )

#     return {
#         "text": text,
#         "sentiment": label,
#         "emotion": display_emotion["label"],
#         "display_emotion": display_emotion,
#         "color": display_emotion["color"],
#         "score": round(compound, 4),
#         "textblob": {
#             "polarity": round(blob.sentiment.polarity, 4),
#             "subjectivity": round(blob.sentiment.subjectivity, 4),
#         },
#         "vader": {
#             "positive": round(vader_raw["pos"], 4),
#             "neutral": round(vader_raw["neu"], 4),
#             "negative": round(vader_raw["neg"], 4),
#             "compound": round(compound, 4),
#         },
#         "confidence": abs(compound),
#         "timestamp": timestamp or datetime.now(
#             timezone.utc
#         ).isoformat(),
#         "source": source
#     }


# @app.route("/", methods=["GET"])
# def index():

#     return jsonify({
#         "service": "sentiment-analysis-enhanced",
#         "status": "running",
#         "features": [
#             "text",
#             "voice",
#             "file_upload"
#         ],
#         "supported_formats": list(ALLOWED_EXTENSIONS)
#     })


# @app.route("/analyze", methods=["POST"])
# def analyze_text():

#     try:

#         body = request.get_json(
#             force=True,
#             silent=True
#         ) or {}

#         if not body:
#             return create_error_response(
#                 "No request body provided",
#                 400
#             )

#         req = SentimentRequest(**body)

#         cleaned_text = validate_text_input(req.text)

#         result = analyse_enhanced(
#             text=cleaned_text,
#             source="direct_text",
#             user_id=req.user_id,
#             timestamp=req.timestamp
#         )

#         validated_result = validate_sentiment_analysis_result(result)

#         response = SentimentResponse(**validated_result)

#         return jsonify(response.model_dump()), 200

#     except (
#         ValidationError,
#         CustomValidationError
#     ) as e:

#         logger.warning(f"Validation error: {e}")

#         return create_error_response(str(e), 400)

#     except Exception as e:

#         logger.exception("Text analysis failed")

#         return create_error_response(
#             "Internal server error",
#             500
#         )


# @app.route("/analyze-voice", methods=["POST"])
# def analyze_voice():

#     temp_audio_path = None

#     try:

#         if "audio" not in request.files:
#             return create_error_response(
#                 "No audio file provided",
#                 400
#             )

#         file = request.files["audio"]

#         if file.filename == "":
#             return create_error_response(
#                 "No audio file selected",
#                 400
#             )

#         filename = secure_filename(file.filename)

#         logger.info(f"📥 Received audio: {filename}")

#         allowed_audio_extensions = {
#             "wav",
#             "webm",
#             "ogg",
#             "mp3",
#             "m4a"
#         }

#         extension = filename.rsplit(
#             ".",
#             1
#         )[-1].lower()

#         if extension not in allowed_audio_extensions:

#             return create_error_response(
#                 f"Unsupported audio format: {extension}",
#                 400
#             )

#         with tempfile.NamedTemporaryFile(
#             delete=False,
#             suffix=f".{extension}"
#         ) as temp_file:

#             file.save(temp_file.name)

#             temp_audio_path = temp_file.name

#         logger.info(f"💾 Temp audio saved: {temp_audio_path}")

#         if not os.path.exists(temp_audio_path):

#             return create_error_response(
#                 "Audio file was not saved correctly",
#                 500
#             )

#         if os.path.getsize(temp_audio_path) == 0:

#             return create_error_response(
#                 "Uploaded audio file is empty",
#                 400
#             )

#         text = speech_to_text(temp_audio_path)

#         logger.info(f"📝 Transcription: {text}")

#         if not text or not text.strip():

#             return create_error_response(
#                 "Could not recognize speech",
#                 400
#             )

#         cleaned_text = validate_text_input(
#             text,
#             max_length=1000
#         )

#         result = analyse_enhanced(
#             text=cleaned_text,
#             source="voice_input",
#             timestamp=datetime.now(
#                 timezone.utc
#             ).isoformat()
#         )

#         result["transcription"] = cleaned_text

#         result["original_filename"] = filename

#         validated_result = validate_sentiment_analysis_result(result)

#         response = SentimentResponse(**validated_result)

#         return jsonify(response.model_dump()), 200

#     except (
#         ValidationError,
#         CustomValidationError
#     ) as e:

#         logger.warning(f"Validation error: {e}")

#         return create_error_response(str(e), 400)

#     except Exception as e:

#         logger.exception("❌ Voice processing failed")

#         return create_error_response(str(e), 500)

#     finally:

#         if temp_audio_path and os.path.exists(temp_audio_path):

#             try:
#                 os.remove(temp_audio_path)

#                 logger.info("🗑️ Temp audio deleted")

#             except Exception as cleanup_error:

#                 logger.warning(
#                     f"Cleanup failed: {cleanup_error}"
#                 )


# @app.route("/analyze-file", methods=["POST"])
# def analyze_file():

#     try:

#         if "file" not in request.files:
#             return create_error_response(
#                 "No file provided",
#                 400
#             )

#         file = request.files["file"]

#         if file.filename == "":
#             return create_error_response(
#                 "No file selected",
#                 400
#             )

#         filename, file_ext = validate_file_upload(
#             file,
#             ALLOWED_EXTENSIONS
#         )

#         file_content = file.read()

#         if file_ext == "txt":
#             text = extract_text_from_txt(file_content)

#         elif file_ext == "pdf":
#             text = extract_text_from_pdf(file_content)

#         elif file_ext in ["doc", "docx"]:
#             text = extract_text_from_docx(file_content)

#         elif file_ext in ["xls", "xlsx"]:
#             text = extract_text_from_excel(file_content)

#         else:
#             return create_error_response(
#                 "Unsupported file type",
#                 400
#             )

#         if not text or not text.strip():

#             return create_error_response(
#                 "No text could be extracted",
#                 400
#             )

#         cleaned_text = extract_text_safely(
#             text,
#             50000
#         )

#         result = analyse_enhanced(
#             text=cleaned_text,
#             source=f"file_upload_{file_ext}",
#             timestamp=datetime.now(
#                 timezone.utc
#             ).isoformat()
#         )

#         result["file_info"] = {
#             "filename": sanitize_filename(filename),
#             "file_size": len(file_content),
#             "file_type": file_ext,
#             "extracted_length": len(cleaned_text)
#         }

#         validated_result = validate_sentiment_analysis_result(result)

#         response = SentimentResponse(**validated_result)

#         return jsonify(response.model_dump()), 200

#     except (
#         ValidationError,
#         CustomValidationError
#     ) as e:

#         logger.warning(f"Validation error: {e}")

#         return create_error_response(str(e), 400)

#     except Exception as e:

#         logger.exception("File processing failed")

#         return create_error_response(
#             "Failed to process file",
#             500
#         )


# @app.errorhandler(413)
# def too_large(e):

#     return jsonify({
#         "error": "File too large",
#         "max_size": "16MB"
#     }), 413


# @app.errorhandler(404)
# def not_found(e):

#     return jsonify({
#         "error": "Endpoint not found"
#     }), 404


# @app.errorhandler(500)
# def internal_error(e):

#     return jsonify({
#         "error": "Internal server error"
#     }), 500


# if __name__ == "__main__":

#     port = int(os.environ.get("PORT", 5002))

#     print(
#         f"🐍 Python enhanced sentiment service running on http://localhost:{port}"
#     )

#     print(
#         f"📁 Supported file formats: {', '.join(ALLOWED_EXTENSIONS)}"
#     )

#     print("🎤 Voice input enabled")

#     app.run(
#         host="0.0.0.0",
#         port=port,
#         debug=True
#     )


# ==============================
# app.py
# ==============================

# import os
# import io
# import tempfile
# import logging

# # IMPORTANT:
# # Add ffmpeg path BEFORE importing pydub
# ffmpeg_path = r"C:\Users\Aman.Maurya\Downloads\ffmpeg-2026-05-11-git-17bc88e67f-full_build\bin"

# os.environ["PATH"] += os.pathsep + ffmpeg_path

# from flask import Flask, request, jsonify
# from flask_cors import CORS
# from pydantic import BaseModel, ValidationError
# from typing import Optional
# from werkzeug.utils import secure_filename
# from pydub import AudioSegment
# from PyPDF2 import PdfReader
# from docx import Document
# import pandas as pd
# import speech_recognition as sr

# from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
# from textblob import TextBlob
# from datetime import datetime, timezone

# from utils import (
#     validate_text_input,
#     validate_file_upload,
#     sanitize_filename,
#     extract_text_safely,
#     validate_sentiment_analysis_result,
#     create_error_response,
#     ValidationError as CustomValidationError
# )

# # ==============================
# # FLASK APP
# # ==============================

# app = Flask(__name__)
# CORS(app)

# # ==============================
# # LOGGING
# # ==============================

# logging.basicConfig(level=logging.INFO)
# logger = logging.getLogger(__name__)

# # ==============================
# # CONFIG
# # ==============================

# ALLOWED_EXTENSIONS = {
#     "txt",
#     "pdf",
#     "doc",
#     "docx",
#     "xls",
#     "xlsx"
# }

# ALLOWED_AUDIO_EXTENSIONS = {
#     "wav",
#     "mp3",
#     "ogg",
#     "m4a",
#     "webm"
# }

# MAX_FILE_SIZE = 16 * 1024 * 1024
# MAX_TEXT_LENGTH = 50000

# app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_SIZE

# # ==============================
# # SENTIMENT
# # ==============================

# _vader = SentimentIntensityAnalyzer()

# # ==============================
# # SPEECH RECOGNIZER
# # ==============================

# recognizer = sr.Recognizer()

# # ==============================
# # FFMPEG CONFIG
# # ==============================

# AudioSegment.converter = os.path.join(
#     ffmpeg_path,
#     "ffmpeg.exe"
# )

# AudioSegment.ffprobe = os.path.join(
#     ffmpeg_path,
#     "ffprobe.exe"
# )

# # ==============================
# # RESPONSE MODELS
# # ==============================

# class SentimentRequest(BaseModel):

#     text: str
#     user_id: Optional[str] = None
#     timestamp: Optional[str] = None


# class SentimentResponse(BaseModel):

#     text: str
#     sentiment: str
#     emotion: str
#     display_emotion: dict
#     color: str
#     score: float
#     textblob: dict
#     vader: dict
#     confidence: float
#     timestamp: str
#     source: Optional[str] = None


# # ==============================
# # DISPLAY EMOTION MAP
# # ==============================

# DISPLAY_EMOTION_MAP = {
#     "excited": {
#         "key": "excited",
#         "label": "Excited",
#         "emoji": "🤩",
#         "color": "#7c3aed",
#         "bg": "#ede9fe",
#         "border": "rgba(124, 58, 237, 0.2)",
#     },

#     "happy": {
#         "key": "happy",
#         "label": "Happy",
#         "emoji": "😊",
#         "color": "#059669",
#         "bg": "#d1fae5",
#         "border": "rgba(5, 150, 105, 0.2)",
#     },

#     "neutral": {
#         "key": "neutral",
#         "label": "Neutral",
#         "emoji": "😐",
#         "color": "#d97706",
#         "bg": "#fef3c7",
#         "border": "rgba(217, 119, 6, 0.2)",
#     },

#     "unhappy": {
#         "key": "unhappy",
#         "label": "Unhappy",
#         "emoji": "😢",
#         "color": "#2563eb",
#         "bg": "#dbeafe",
#         "border": "rgba(37, 99, 235, 0.2)",
#     },

#     "frustrated": {
#         "key": "frustrated",
#         "label": "Frustrated",
#         "emoji": "😤",
#         "color": "#dc2626",
#         "bg": "#fee2e2",
#         "border": "rgba(220, 38, 38, 0.2)",
#     },
# }

# # ==============================
# # FILE EXTRACTORS
# # ==============================

# def extract_text_from_pdf(file_content: bytes) -> str:

#     try:

#         pdf_reader = PdfReader(io.BytesIO(file_content))

#         pages = []

#         for page in pdf_reader.pages:

#             extracted = page.extract_text()

#             if extracted:
#                 pages.append(extracted)

#         return "\n".join(pages).strip()

#     except Exception as e:

#         logger.exception(f"PDF extraction failed: {e}")

#         raise ValueError("Failed to extract text from PDF")


# def extract_text_from_docx(file_content: bytes) -> str:

#     try:

#         document = Document(io.BytesIO(file_content))

#         paragraphs = [
#             paragraph.text
#             for paragraph in document.paragraphs
#             if paragraph.text.strip()
#         ]

#         return "\n".join(paragraphs).strip()

#     except Exception as e:

#         logger.exception(f"DOCX extraction failed: {e}")

#         raise ValueError("Failed to extract text from DOCX")


# def extract_text_from_excel(file_content: bytes) -> str:

#     try:

#         excel_file = pd.ExcelFile(io.BytesIO(file_content))

#         extracted_text = []

#         for sheet_name in excel_file.sheet_names:

#             df = pd.read_excel(
#                 excel_file,
#                 sheet_name=sheet_name,
#                 dtype=str
#             )

#             df = df.fillna("")

#             sheet_text = df.astype(str).apply(
#                 lambda row: " ".join(row),
#                 axis=1
#             )

#             extracted_text.extend(sheet_text.tolist())

#         return "\n".join(extracted_text).strip()

#     except Exception as e:

#         logger.exception(f"Excel extraction failed: {e}")

#         raise ValueError("Failed to extract text from Excel")


# def extract_text_from_txt(file_content: bytes) -> str:

#     encodings = [
#         "utf-8",
#         "latin-1",
#         "cp1252"
#     ]

#     for encoding in encodings:

#         try:
#             return file_content.decode(encoding).strip()

#         except UnicodeDecodeError:
#             continue

#     raise ValueError("Unable to decode text file")


# FILE_EXTRACTORS = {
#     "txt": extract_text_from_txt,
#     "pdf": extract_text_from_pdf,
#     "doc": extract_text_from_docx,
#     "docx": extract_text_from_docx,
#     "xls": extract_text_from_excel,
#     "xlsx": extract_text_from_excel,
# }

# # ==============================
# # SPEECH TO TEXT
# # ==============================

# def speech_to_text(audio_file_path):

#     wav_path = None

#     try:

#         extension = audio_file_path.split(".")[-1].lower()

#         if extension != "wav":

#             temp_wav = tempfile.NamedTemporaryFile(
#                 delete=False,
#                 suffix=".wav"
#             )

#             wav_path = temp_wav.name

#             temp_wav.close()

#             logger.info(f"🎵 Converting {extension} to wav")

#             audio = AudioSegment.from_file(audio_file_path)

#             audio.export(wav_path, format="wav")

#             audio_file_path = wav_path

#         logger.info(f"🎤 Reading audio: {audio_file_path}")

#         with sr.AudioFile(audio_file_path) as source:

#             recognizer.adjust_for_ambient_noise(
#                 source,
#                 duration=0.5
#             )

#             audio_data = recognizer.record(source)

#             logger.info("🧠 Converting speech to text")

#             text = recognizer.recognize_google(audio_data)

#             return text

#     except sr.UnknownValueError:

#         raise ValueError(
#             "Could not understand audio"
#         )

#     except sr.RequestError as e:

#         raise ValueError(
#             f"Google Speech API error: {str(e)}"
#         )

#     except Exception as e:

#         logger.exception(f"Speech recognition failed: {e}")

#         raise ValueError(
#             f"Failed to convert speech to text: {str(e)}"
#         )

#     finally:

#         if wav_path and os.path.exists(wav_path):

#             try:
#                 os.remove(wav_path)

#                 logger.info("🗑️ Temp wav deleted")

#             except Exception as cleanup_error:

#                 logger.warning(
#                     f"Failed to delete temp wav: {cleanup_error}"
#                 )

# # ==============================
# # EMOTION
# # ==============================

# def get_display_emotion(label, score):

#     if label == "positive":

#         if abs(score) >= 0.5:
#             return DISPLAY_EMOTION_MAP["excited"]

#         return DISPLAY_EMOTION_MAP["happy"]

#     elif label == "negative":

#         return DISPLAY_EMOTION_MAP["unhappy"]

#     return DISPLAY_EMOTION_MAP["neutral"]

# # ==============================
# # ANALYSIS
# # ==============================

# def analyse_enhanced(
#     text,
#     source=None,
#     user_id=None,
#     timestamp=None
# ):

#     vader_raw = _vader.polarity_scores(text)

#     compound = vader_raw["compound"]

#     blob = TextBlob(text)

#     if compound >= 0.05:
#         label = "positive"

#     elif compound <= -0.05:
#         label = "negative"

#     else:
#         label = "neutral"

#     display_emotion = get_display_emotion(
#         label,
#         compound
#     )

#     return {
#         "text": text,
#         "sentiment": label,
#         "emotion": display_emotion["label"],
#         "display_emotion": display_emotion,
#         "color": display_emotion["color"],
#         "score": round(compound, 4),

#         "textblob": {
#             "polarity": round(blob.sentiment.polarity, 4),
#             "subjectivity": round(blob.sentiment.subjectivity, 4),
#         },

#         "vader": {
#             "positive": round(vader_raw["pos"], 4),
#             "neutral": round(vader_raw["neu"], 4),
#             "negative": round(vader_raw["neg"], 4),
#             "compound": round(compound, 4),
#         },

#         "confidence": abs(compound),

#         "timestamp": timestamp or datetime.now(
#             timezone.utc
#         ).isoformat(),

#         "source": source
#     }

# # ==============================
# # ROUTES
# # ==============================

# @app.route("/", methods=["GET"])
# def index():

#     return jsonify({
#         "service": "sentiment-analysis-enhanced",
#         "status": "running",
#         "features": [
#             "text",
#             "voice",
#             "file_upload"
#         ],
#         "supported_formats": list(ALLOWED_EXTENSIONS)
#     })


# @app.route("/analyze", methods=["POST"])
# def analyze_text():

#     try:

#         body = request.get_json(
#             force=True,
#             silent=True
#         ) or {}

#         if not body:

#             return create_error_response(
#                 "No request body provided",
#                 400
#             )

#         req = SentimentRequest(**body)

#         cleaned_text = validate_text_input(req.text)

#         result = analyse_enhanced(
#             text=cleaned_text,
#             source="direct_text",
#             user_id=req.user_id,
#             timestamp=req.timestamp
#         )

#         validated_result = validate_sentiment_analysis_result(
#             result
#         )

#         response = SentimentResponse(
#             **validated_result
#         )

#         return jsonify(response.model_dump()), 200

#     except (
#         ValidationError,
#         CustomValidationError
#     ) as e:

#         return create_error_response(str(e), 400)

#     except Exception:

#         logger.exception("Text analysis failed")

#         return create_error_response(
#             "Internal server error",
#             500
#         )


# @app.route("/analyze-file", methods=["POST"])
# def analyze_file():

#     try:

#         if "file" not in request.files:

#             return create_error_response(
#                 "No file provided",
#                 400
#             )

#         file = request.files["file"]

#         if not file or file.filename == "":

#             return create_error_response(
#                 "No file selected",
#                 400
#             )

#         filename, file_ext = validate_file_upload(
#             file,
#             ALLOWED_EXTENSIONS
#         )

#         logger.info(f"📁 Processing file: {filename}")

#         file_content = file.read()

#         extractor = FILE_EXTRACTORS.get(file_ext)

#         if not extractor:

#             return create_error_response(
#                 f"No extractor available for .{file_ext}",
#                 400
#             )

#         text = extractor(file_content)

#         if not text or not text.strip():

#             return create_error_response(
#                 "No readable text found in file",
#                 400
#             )

#         cleaned_text = extract_text_safely(
#             text,
#             MAX_TEXT_LENGTH
#         )

#         result = analyse_enhanced(
#             text=cleaned_text,
#             source=f"file_upload_{file_ext}",
#             timestamp=datetime.now(
#                 timezone.utc
#             ).isoformat()
#         )

#         result["file_info"] = {
#             "filename": sanitize_filename(filename),
#             "file_type": file_ext,
#             "file_size": len(file_content),
#             "character_count": len(cleaned_text),
#         }

#         validated_result = validate_sentiment_analysis_result(
#             result
#         )

#         response = SentimentResponse(
#             **validated_result
#         )

#         logger.info(f"✅ File processed: {filename}")

#         return jsonify(response.model_dump()), 200

#     except (
#         ValidationError,
#         CustomValidationError
#     ) as e:

#         return create_error_response(str(e), 400)

#     except Exception:

#         logger.exception("File processing failed")

#         return create_error_response(
#             "Failed to process file",
#             500
#         )


# @app.route("/analyze-voice", methods=["POST"])
# def analyze_voice():

#     temp_audio_path = None

#     try:

#         if "audio" not in request.files:

#             return create_error_response(
#                 "No audio file provided",
#                 400
#             )

#         file = request.files["audio"]

#         if file.filename == "":

#             return create_error_response(
#                 "No audio file selected",
#                 400
#             )

#         filename = secure_filename(file.filename)

#         extension = filename.rsplit(
#             ".",
#             1
#         )[-1].lower()

#         if extension not in ALLOWED_AUDIO_EXTENSIONS:

#             return create_error_response(
#                 f"Unsupported audio format: {extension}",
#                 400
#             )

#         with tempfile.NamedTemporaryFile(
#             delete=False,
#             suffix=f".{extension}"
#         ) as temp_file:

#             file.save(temp_file.name)

#             temp_audio_path = temp_file.name

#         if os.path.getsize(temp_audio_path) == 0:

#             return create_error_response(
#                 "Audio file is empty",
#                 400
#             )

#         text = speech_to_text(temp_audio_path)

#         cleaned_text = validate_text_input(
#             text,
#             max_length=1000
#         )

#         result = analyse_enhanced(
#             text=cleaned_text,
#             source="voice_input",
#             timestamp=datetime.now(
#                 timezone.utc
#             ).isoformat()
#         )

#         result["transcription"] = cleaned_text

#         result["original_filename"] = filename

#         validated_result = validate_sentiment_analysis_result(
#             result
#         )

#         response = SentimentResponse(
#             **validated_result
#         )

#         return jsonify(response.model_dump()), 200

#     except (
#         ValidationError,
#         CustomValidationError
#     ) as e:

#         return create_error_response(str(e), 400)

#     except Exception as e:

#         logger.exception("Voice processing failed")

#         return create_error_response(str(e), 500)

#     finally:

#         if temp_audio_path and os.path.exists(temp_audio_path):

#             try:
#                 os.remove(temp_audio_path)

#             except Exception:
#                 pass

# # ==============================
# # ERROR HANDLERS
# # ==============================

# @app.errorhandler(413)
# def too_large(e):

#     return jsonify({
#         "error": "File too large",
#         "max_size": "16MB"
#     }), 413


# @app.errorhandler(404)
# def not_found(e):

#     return jsonify({
#         "error": "Endpoint not found"
#     }), 404


# @app.errorhandler(500)
# def internal_error(e):

#     return jsonify({
#         "error": "Internal server error"
#     }), 500

# # ==============================
# # MAIN
# # ==============================

# if __name__ == "__main__":

#     port = int(os.environ.get("PORT", 5002))

#     print(
#         f"🐍 Sentiment service running on http://localhost:{port}"
#     )

#     print(
#         f"📁 Supported file formats: {', '.join(ALLOWED_EXTENSIONS)}"
#     )

#     print("🎤 Voice input enabled")

#     app.run(
#         host="0.0.0.0",
#         port=port,
#         debug=True
#     )   



import os
import io
import tempfile
import logging

from flask import Flask, request, jsonify
from flask_cors import CORS

from PyPDF2 import PdfReader
from docx import Document

import pandas as pd

from textblob import TextBlob
from vaderSentiment.vaderSentiment import (
    SentimentIntensityAnalyzer
)

from faster_whisper import WhisperModel

from datetime import datetime, timezone

from utils import (
    validate_text_input,
    validate_file_upload,
    sanitize_filename,
    extract_text_safely,
    validate_sentiment_analysis_result,
    create_error_response,
    ValidationError
)

app = Flask(__name__)

CORS(app)

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)

MAX_FILE_SIZE = 16 * 1024 * 1024

app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_SIZE

ALLOWED_EXTENSIONS = {
    "txt",
    "pdf",
    "docx",
    "doc",
}

ALLOWED_AUDIO = {
    "wav",
    "mp3",
    "ogg",
    "m4a",
    "webm"
}


_vader = SentimentIntensityAnalyzer()

whisper_model = WhisperModel(
    "base",
    device="cpu",
    compute_type="int8"
)

def extract_text_from_txt(content):
    try:
        return content.decode("utf-8")
    except UnicodeDecodeError:
        return content.decode("latin-1")


def extract_text_from_pdf(content):
    reader = PdfReader(
        io.BytesIO(content)
    )
    text = ""
    for page in reader.pages:
        extracted = page.extract_text()
        if extracted:
            text += extracted + "\n"
    return text

def extract_text_from_docx(content):
    doc = Document(
        io.BytesIO(content)
    )
    text = ""
    for para in doc.paragraphs:
        text += para.text + "\n"

    return text


def speech_to_text(audio_path):
    segments, info = whisper_model.transcribe(
        audio_path
    )
    text = ""
    for segment in segments:
        text += segment.text

    return text.strip()

def get_sentiment_label(score):
    if score >= 0.05:
        return "positive"
    if score <= -0.05:
        return "negative"
    return "neutral"

def analyse_sentiment(
    text,
    source="text"
):

    vader = _vader.polarity_scores(text)
    blob = TextBlob(text)
    compound = vader["compound"]

    label = get_sentiment_label(
        compound
    )
    return {
        "text": text,
        "preview_text": extract_text_safely(
            text,
            1000
        ),
        "sentiment": label,
        "score": compound,
        "confidence": abs(compound),
        "source": source,
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "vader": vader,
        "textblob": {
            "polarity":
            blob.sentiment.polarity,

            "subjectivity":
            blob.sentiment.subjectivity
        }
    }

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "status": "running",
        "service":
        "sentiment-analysis-api"
    })


@app.route("/analyze", methods=["POST"])
def analyze_text():

    try:
        body = request.get_json()
        text = validate_text_input(
            body.get("text")
        )

        result = analyse_sentiment(
            text,
            source="direct_text"
        )

        validated = (
            validate_sentiment_analysis_result(
                result
            )
        )

        return jsonify(validated)

    except ValidationError as e:

        return create_error_response(
            str(e),
            400
        )

    except Exception as e:

        logger.exception(e)

        return create_error_response(
            "Internal server error",
            500
        )


@app.route(
    "/analyze-file",
    methods=["POST"]
)
def analyze_file():

    try:

        if "file" not in request.files:

            return create_error_response(
                "No file uploaded",
                400
            )

        file = request.files["file"]

        filename, extension = (
            validate_file_upload(
                file,
                ALLOWED_EXTENSIONS
            )
        )

        content = file.read()

        if extension == "txt":

            text = extract_text_from_txt(
                content
            )

        elif extension == "pdf":

            text = extract_text_from_pdf(
                content
            )

        elif extension in [
            "doc",
            "docx"
        ]:

            text = extract_text_from_docx(
                content
            )

        elif extension in [
            "xls",
            "xlsx"
        ]:

            text = (
                extract_text_from_excel(
                    content
                )
            )

        else:

            return create_error_response(
                "Unsupported file",
                400
            )

        text = extract_text_safely(
            text,
            50000
        )

        result = analyse_sentiment(
            text,
            source=f"file_{extension}"
        )

        result["file_info"] = {
            "filename":
            sanitize_filename(filename),

            "file_type":
            extension,

            "file_size":
            len(content)
        }

        return jsonify(result)

    except ValidationError as e:

        return create_error_response(
            str(e),
            400
        )

    except Exception as e:

        logger.exception(e)

        return create_error_response(
            "File processing failed",
            500
        )


@app.route(
    "/analyze-voice",
    methods=["POST"]
)
def analyze_voice():

    temp_path = None

    try:

        if "audio" not in request.files:

            return create_error_response(
                "No audio uploaded",
                400
            )

        file = request.files["audio"]

        filename = file.filename

        extension = filename.rsplit(
            ".",
            1
        )[-1].lower()

        if extension not in ALLOWED_AUDIO:

            return create_error_response(
                "Unsupported audio format",
                400
            )

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=f".{extension}"
        ) as temp:

            file.save(temp.name)

            temp_path = temp.name

        text = speech_to_text(
            temp_path
        )

        cleaned = validate_text_input(
            text,
            10000
        )

        result = analyse_sentiment(
            cleaned,
            source="voice"
        )

        result["transcription"] = cleaned

        return jsonify(result)

    except ValidationError as e:

        return create_error_response(
            str(e),
            400
        )

    except Exception as e:

        logger.exception(e)

        return create_error_response(
            "Voice processing failed",
            500
        )

    finally:

        if (
            temp_path and
            os.path.exists(temp_path)
        ):

            os.remove(temp_path)

# -----------------------------------
# ERRORS
# -----------------------------------

@app.errorhandler(413)
def too_large(e):

    return jsonify({
        "error":
        "File too large"
    }), 413

# -----------------------------------
# START
# -----------------------------------

if __name__ == "__main__":

    print(
        "🚀 Server running on http://localhost:5002"
    )

    app.run(
        host="0.0.0.0",
        port=5002,
        debug=True
    )
    