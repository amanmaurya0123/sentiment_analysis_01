# import re
# import mimetypes
# from typing import Optional, Tuple

# class ValidationError(Exception):
#     """Custom validation error"""
#     pass

# def validate_text_input(text: str, max_length: int = 50000) -> Tuple[str, None]:
#     """
#     Validate and clean text input
    
#     Args:
#         text: Input text to validate
#         max_length: Maximum allowed text length
        
#     Returns:
#         Tuple of (cleaned_text, error)
        
#     Raises:
#         ValidationError: If validation fails
#     """
#     if not text or not text.strip():
#         raise ValidationError("Text cannot be empty")
    
#     cleaned_text = text.strip()
    
#     if len(cleaned_text) == 0:
#         raise ValidationError("Text cannot be empty or whitespace only")
    
#     if len(cleaned_text) > max_length:
#         raise ValidationError(f"Text exceeds maximum length of {max_length} characters")
    
#     # if re.search(r'<script|javascript:|on\w+\s*=', cleaned_text, re.IGNORECASE):
#     #     raise ValidationError("Text contains potentially unsafe content")
    
#     return cleaned_text

# def validate_file_upload(file, allowed_extensions: set, max_size: int = 16 * 1024 * 1024) -> Tuple[str, str, None]:
#     """
#     Validate uploaded file
    
#     Args:
#         file: File object from Flask request
#         allowed_extensions: Set of allowed file extensions
#         max_size: Maximum file size in bytes
        
#     Returns:
#         Tuple of (filename, file_extension, error)
        
#     Raises:
#         ValidationError: If validation fails
#     """
#     if not file or not file.filename:
#         raise ValidationError("No file provided")
    
#     filename = file.filename
#     if not filename or filename.strip() == '':
#         raise ValidationError("Invalid filename")
    
#     # Check file extension
#     file_extension = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
#     if file_extension not in allowed_extensions:
#         raise ValidationError(
#             f"File type '.{file_extension}' not allowed. "
#             f"Allowed types: {', '.join(sorted(allowed_extensions))}"
#         )
    
#     # Check file size because we  want to calculate total byte of file
#     file.seek(0, 2)  # Seek to end
#     file_size = file.tell()
#     file.seek(0)  # Reset to beginning
    
#     if file_size > max_size:
#         max_size_mb = max_size / (1024 * 1024)
#         raise ValidationError(f"File size exceeds maximum limit of {max_size_mb:.1f}MB")
    
#     if file_size == 0:
#         raise ValidationError("File is empty")
    
#     # # Additional MIME type verification
#     # mime_type, _ = mimetypes.guess_type(filename)
#     # if not mime_type:
#     #     raise ValidationError("Unable to determine file type")
    
#     return filename, file_extension

# def validate_audio_file(file, max_size: int = 10 * 1024 * 1024) -> str:
#     """
#     Validate audio file for speech recognition
    
#     Args:
#         file: Audio file object
#         max_size: Maximum file size in bytes
        
#     Returns:
#         filename if validation passes
        
#     Raises:
#         ValidationError: If validation fails
#     """
#     if not file or not file.filename:
#         raise ValidationError("No audio file provided")
    
#     filename = file.filename
#     if not filename or filename.strip() == '':
#         raise ValidationError("Invalid audio filename")
    
#     # Check file extension for audio formats
#     audio_extensions = {'wav', 'mp3', 'ogg', 'flac', 'm4a', 'webm'}
#     file_extension = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
    
#     if file_extension not in audio_extensions:
#         raise ValidationError(
#             f"Audio format '.{file_extension}' not supported. "
#             f"Supported formats: {', '.join(sorted(audio_extensions))}"
#         )
    
#     # Check file size
#     file.seek(0, 2)
#     file_size = file.tell()
#     file.seek(0)
    
#     if file_size > max_size:
#         max_size_mb = max_size / (1024 * 1024)
#         raise ValidationError(f"Audio file size exceeds maximum limit of {max_size_mb:.1f}MB")
    
#     if file_size == 0:
#         raise ValidationError("Audio file is empty")
    
#     return filename

# def sanitize_filename(filename: str) -> str:
#     """
#     Sanitize filename to prevent directory traversal
    
#     Args:
#         filename: Original filename
        
#     Returns:
#         Sanitized filename
#     """
#     # Remove path separators and dangerous characters
#     sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)
#     # Remove leading dots and slashes
#     sanitized = sanitized.lstrip('./\\')
#     # Limit length
#     if len(sanitized) > 255:
#         name, ext = sanitized.rsplit('.', 1) if '.' in sanitized else (sanitized, '')
#         sanitized = name[:250] + ('.' + ext if ext else '')
    
#     return sanitized

# def extract_text_safely(text: str, max_length: int = 50000) -> str:
#     """
#     Safely extract and limit text content
    
#     Args:
#         text: Extracted text
#         max_length: Maximum allowed length
        
#     Returns:
#         Safe text content
#     """
#     if not text:
#         return ""
    
#     # Remove excessive whitespace
#     text = re.sub(r'\s+', ' ', text.strip())
    
#     # Limit length
#     if len(text) > max_length:
#         text = text[:max_length] + "... (truncated)"
    
#     return text

# def validate_sentiment_analysis_result(result: dict) -> dict:
#     """
#     Validate and sanitize sentiment analysis result
    
#     Args:
#         result: Raw analysis result
        
#     Returns:
#         Sanitized result
        
#     Raises:
#         ValidationError: If result is invalid
#     """
#     required_fields = ['text', 'sentiment', 'score', 'confidence']
    
#     for field in required_fields:
#         if field not in result:
#             raise ValidationError(f"Missing required field: {field}")
    
#     # Validate sentiment label
#     valid_sentiments = {'positive', 'negative', 'neutral'}
#     if result['sentiment'] not in valid_sentiments:
#         raise ValidationError(f"Invalid sentiment: {result['sentiment']}")
    
#     # Validate score range
#     try:
#         score = float(result['score'])
#         if not -1 <= score <= 1:
#             raise ValidationError(f"Score out of range: {score}")
#         result['score'] = round(score, 4)
#     except (ValueError, TypeError):
#         raise ValidationError("Invalid score value")
    
#     # Validate confidence
#     try:
#         confidence = float(result['confidence'])
#         if not 0 <= confidence <= 1:
#             raise ValidationError(f"Confidence out of range: {confidence}")
#         result['confidence'] = round(confidence, 4)
#     except (ValueError, TypeError):
#         raise ValidationError("Invalid confidence value")
    
#     # Sanitize text
#     if 'text' in result:
#         result['text'] = extract_text_safely(result['text'], 1000)  # Limit display text
    
#     return result

# def create_error_response(error_message: str, status_code: int = 400, details: dict = None) -> tuple:
#     """
#     Create standardized error response
    
#     Args:
#         error_message: Main error message
#         status_code: HTTP status code
#         details: Additional error details
        
#     Returns:
#         Tuple of (response_dict, status_code)
#     """
#     response = {
#         "error": error_message,
#         "status": "error"
#     }
    
#     if details:
#         response["details"] = details
    
#     return response, status_code


import os
import re

class ValidationError(Exception):
    pass

def validate_text_input(
    text: str,
    max_length: int = 50000
):

    if not text or not text.strip():
        raise ValidationError(
            "Text cannot be empty"
        )
    cleaned_text = text.strip()

    if len(cleaned_text) > max_length:
        raise ValidationError(
            f"Text exceeds {max_length} characters"
        )
    return cleaned_text


def validate_file_upload(
    file,
    allowed_extensions: set,
    max_size: int = 16 * 1024 * 1024
):
    if not file or not file.filename:
        raise ValidationError(
            "No file provided"
        )
    filename = sanitize_filename(
        file.filename
    )

    if "." not in filename:
        raise ValidationError(
            "File has no extension"
        )

    file_extension = filename.rsplit(".", 1)[-1].lower()

    if file_extension not in allowed_extensions:
        raise ValidationError(f"Unsupported file type: .{file_extension}")

    file.seek(0, os.SEEK_END)
    file_size = file.tell()
    file.seek(0)

    if file_size == 0:
        raise ValidationError("File is empty")

    if file_size > max_size:
        raise ValidationError(f"File exceeds {max_size // (1024 * 1024)}MB limit"
        )
    return filename, file_extension


def sanitize_filename(filename: str):
    sanitized = re.sub(r'[<>:"/\\|?*]','_', filename)
    sanitized = sanitized.lstrip("./\\")
    if len(sanitized) > 255:
        name, ext = sanitized.rsplit(".",1)
        sanitized = (name[:250] + "." + ext)
    return sanitized

def extract_text_safely(text: str,max_length: int = 50000):
    if not text:
        return ""
    
    text = re.sub(r"\s+", " ", text.strip())
    if len(text) > max_length:
        text = (text[:max_length]+ "... (truncated)")
    return text

def validate_sentiment_analysis_result(
    result: dict
):
    required_fields = [
        "text",
        "sentiment",
        "score",
        "confidence"
    ]

    for field in required_fields:
        if field not in result:
            raise ValidationError(f"Missing required field: {field}")

    valid_sentiments = {
        "positive",
        "negative",
        "neutral"
    }

    if result["sentiment"] not in valid_sentiments:
        raise ValidationError(
            f"Invalid sentiment: {result['sentiment']}"
        )

    score = float(result["score"])

    if not -1 <= score <= 1:
        raise ValidationError(
            "Score must be between -1 and 1"
        )

    confidence = float(
        result["confidence"]
    )

    if not 0 <= confidence <= 1:
        raise ValidationError(
            "Confidence must be between 0 and 1"
        )

    result["score"] = round(score, 4)

    result["confidence"] = round(confidence, 4)

    if "text" in result:
        result["text"] = extract_text_safely(
            result["text"],
            1000
        )

    return result

def create_error_response(
    error_message: str,
    status_code: int = 400,
    details: dict = None
):

    response = {
        "status": "error",
        "error": error_message
    }

    if details:
        response["details"] = details

    return response, status_code