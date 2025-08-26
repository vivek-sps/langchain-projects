import os
from dotenv import load_dotenv

load_dotenv()

# Application Configuration
APP_TITLE = "DocuTalker"
APP_ICON = "🔍"

# File Paths
METADATA_FILE = "folder_metadata.json"

# Default Settings
DEFAULT_CHUNK_SIZE = 1000
DEFAULT_CHUNK_OVERLAP = 0

# Vector Database
INDEX_NAME = os.environ.get('INDEX_NAME', 'default-index')
YOUTUBE_INDEX_NAME = 'youtube'
CHROMA_PERSIST_DIRECTORY = "chroma_db"

# File Processing
SUPPORTED_PDF_EXTENSIONS = ['.pdf', '.PDF']
MAX_FILE_SIZE_MB = 100  # 100MB limit

# UI Settings
PROGRESS_BAR_ENABLED = True
SHOW_FILE_DETAILS = True

# Error Messages
ERROR_MESSAGES = {
    'folder_not_found': "❌ Folder does not exist!",
    'no_files_found': "⚠️ No files found! Please add files using the 'Your Data' page.",
    'processing_error': "❌ Error processing file: {}",
    'indexing_error': "❌ Error indexing file: {}",
    'removal_error': "❌ Error removing file: {}"
}

# Success Messages
SUCCESS_MESSAGES = {
    'folder_saved': "✅ Folder path saved: {}",
    'file_synced': "✅ Synced {} files successfully!",
    'file_removed': "✅ Removed {} from index"
}
