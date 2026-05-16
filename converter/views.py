from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.files.storage import FileSystemStorage
from django.conf import settings
import os
import uuid

# Conversion libraries
try:
    from pdf2docx import Converter
except ImportError:
    Converter = None

try:
    from docx2pdf import convert
except ImportError:
    convert = None

def home(request):
    """Renders the single-page index template."""
    return render(request, 'index.html')

def save_uploaded_file(uploaded_file):
    """Helper function to safely store the uploaded file."""
    fs = FileSystemStorage()
    # Generate a unique filename to avoid collisions
    ext = os.path.splitext(uploaded_file.name)[1]
    filename = f"{uuid.uuid4()}{ext}"
    saved_filename = fs.save(filename, uploaded_file)
    return fs.path(saved_filename)

@csrf_exempt
def convert_pdf_to_word(request):
    """Endpoint for PDF to Word conversion using pdf2docx."""
    if request.method == 'POST' and request.FILES.get('file'):
        if not Converter:
            return JsonResponse({'status': 'error', 'message': 'pdf2docx library not installed on server.'}, status=500)

        pdf_file = request.FILES['file']
        if not pdf_file.name.lower().endswith('.pdf'):
            return JsonResponse({'status': 'error', 'message': 'Invalid file format. Please upload a PDF.'}, status=400)

        pdf_path = None
        docx_path = None

        try:
            # 1. Save uploaded PDF
            pdf_path = save_uploaded_file(pdf_file)
            docx_path = pdf_path.replace('.pdf', '.docx')

            # 2. Convert PDF to DOCX
            cv = Converter(pdf_path)
            cv.convert(docx_path, start=0, endurance=None)
            cv.close()

            # 3. Get download URL
            docx_filename = os.path.basename(docx_path)
            download_url = f"{settings.MEDIA_URL}{docx_filename}"

            return JsonResponse({
                'status': 'success',
                'message': 'PDF converted to Word successfully!',
                'download_url': download_url
            })

        except Exception as e:
            return JsonResponse({'status': 'error', 'message': f'Conversion failed: {str(e)}'}, status=500)
        finally:
            # Cleanup: Delete the original PDF file
            if pdf_path and os.path.exists(pdf_path):
                os.remove(pdf_path)
                
    return JsonResponse({'status': 'error', 'message': 'Invalid request.'}, status=400)

@csrf_exempt
def convert_word_to_pdf(request):
    """Endpoint for Word to PDF conversion using docx2pdf."""
    if request.method == 'POST' and request.FILES.get('file'):
        if not convert:
            return JsonResponse({'status': 'error', 'message': 'docx2pdf library not installed on server.'}, status=500)

        word_file = request.FILES['file']
        if not (word_file.name.lower().endswith('.doc') or word_file.name.lower().endswith('.docx')):
            return JsonResponse({'status': 'error', 'message': 'Invalid file format. Please upload a Word document.'}, status=400)

        word_path = None
        pdf_path = None

        try:
            # 1. Save uploaded Word file
            word_path = save_uploaded_file(word_file)
            pdf_path = os.path.splitext(word_path)[0] + '.pdf'

            # 2. Convert Word to PDF
            # Note: docx2pdf requires Microsoft Word on Windows/macOS or LibreOffice on Linux.
            # On some Linux environments, it might fail if dependencies are missing.
            convert(word_path, pdf_path)

            # 3. Get download URL
            pdf_filename = os.path.basename(pdf_path)
            download_url = f"{settings.MEDIA_URL}{pdf_filename}"

            return JsonResponse({
                'status': 'success',
                'message': 'Word converted to PDF successfully!',
                'download_url': download_url
            })

        except Exception as e:
            # Fallback/Helpful message for Linux servers where docx2pdf might need extra config
            error_msg = str(e)
            if "Microsoft Word" in error_msg:
                error_msg = "Server Error: docx2pdf requires Microsoft Word. For Linux production, consider using LibreOffice or pypandoc."
            return JsonResponse({'status': 'error', 'message': f'Conversion failed: {error_msg}'}, status=500)
        finally:
            # Cleanup: Delete the original Word file
            if word_path and os.path.exists(word_path):
                os.remove(word_path)

    return JsonResponse({'status': 'error', 'message': 'Invalid request.'}, status=400)
