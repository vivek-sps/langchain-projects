# DocuTalker - Local Folder Document Q&A System

A Streamlit-based document Q&A application that automatically processes PDF files from a local folder and allows users to ask questions about their content using AI-powered retrieval.

## 🚀 Features

### 📁 **Folder-Based Processing**

- **Automatic PDF Detection**: Scans a configured folder for PDF files
- **Smart Change Detection**: Only processes new or modified files
- **Manual Sync**: Click sync button to process folder changes
- **File Management**: View, re-index, and remove files from the index

### 🔍 **Advanced Q&A**

- **Natural Language Queries**: Ask questions in plain English
- **File Filtering**: Query specific files or search across all documents
- **Source Attribution**: See which documents provided the answers
- **Context Display**: View the source text that was used to answer

### 📊 **Comprehensive Monitoring**

- **Folder Status**: Real-time folder monitoring status
- **File Statistics**: Track file sizes, chunk counts, and indexing status
- **Processing Progress**: Visual progress indicators during sync
- **Error Handling**: Graceful handling of file processing errors

## 🏗️ Architecture

### **Core Components**

- **Folder Scanner**: Detects PDF files in configured directory
- **Change Detector**: Identifies new, modified, and deleted files
- **Document Processor**: Splits PDFs into searchable chunks
- **Vector Store**: Chroma integration for local semantic search
- **Q&A Engine**: LangChain-based retrieval and answer generation

### **Data Flow**

```
Local PDF Folder → File Scanner → Change Detection → Processing → Vector Index → Q&A Interface
```

## 🚀 Migration from Pinecone to Chroma

This version uses **Chroma** as the vector database instead of Pinecone, providing:

### **Benefits of Chroma**

- **Local Storage**: No cloud costs or API limits
- **Privacy**: All data stays on your local machine
- **Speed**: Faster operations with local access
- **Simplicity**: No API keys or cloud setup required
- **Persistence**: Data is automatically saved to disk

### **Migration Steps**

If you're upgrading from a Pinecone version:

1. Run the migration script: `python migrate_to_chroma.py`
2. Install new dependencies: `pip install -r requirements.txt`
3. Re-sync your documents (they'll be stored locally now)

## 🛠️ Installation & Setup

### **Prerequisites**

- Python 3.8+
- OpenAI API key
- No cloud vector database required (uses local Chroma)

### **Environment Variables**

Create a `.env` file with:

```env
OPENAI_API_KEY=your_openai_api_key
INDEX_NAME=your_collection_name
```

### **Installation**

```bash
pip install -r requirements.txt
```

### **Running the Application**

```bash
streamlit run chat.py
```

## 📖 Usage Guide

### **1. Configure Folder**

1. Navigate to the "Your Data" page
2. Enter the path to your PDF folder
3. Click "Save" to store the configuration

### **2. Sync Documents**

1. Click the "🔄 Sync Folder" button
2. Monitor progress as files are processed
3. View results and any error messages

### **3. Ask Questions**

1. Go to the main chat interface
2. Optionally select a specific file to query
3. Enter your question
4. View the AI-generated answer with source attribution

### **4. Manage Files**

- **View Files**: See all indexed files with metadata
- **Re-index**: Process individual files again
- **Remove**: Delete files from index (keeps local files)

## 📁 File Structure

```
docuTalker-streamlit/
├── chat.py                    # Main Q&A interface
├── config.py                  # Configuration settings
├── requirements.txt           # Python dependencies
├── migrate_to_chroma.py       # Migration helper script
├── folder_metadata.json       # File tracking metadata
├── chroma_db/                 # Local Chroma vector database
├── pages/
│   ├── 01_your_data.py        # Folder management
│   └── 02_youtube_data.py     # YouTube processing
└── README.md
```

## ⚙️ Configuration

### **Chunking Settings**

- **Chunk Size**: Number of characters per text chunk (default: 1000)
- **Chunk Overlap**: Overlap between chunks (default: 0)

### **File Processing**

- **Supported Formats**: PDF files only
- **File Size Limit**: 100MB per file
- **Flat Structure**: No subfolder processing

## 🔧 Advanced Features

### **Smart Processing**

- **Incremental Updates**: Only process changed files
- **Error Recovery**: Skip corrupted files and continue processing
- **Progress Tracking**: Real-time processing status

### **File Management**

- **Metadata Tracking**: File size, modification time, chunk count
- **Status Indicators**: Visual indicators for file status
- **Batch Operations**: Process multiple files efficiently

## 🚨 Troubleshooting

### **Common Issues**

**Folder Not Found**

- Verify the folder path is correct
- Ensure the application has read permissions

**Processing Errors**

- Check if PDF files are corrupted
- Verify file permissions
- Check OpenAI API quota

**Indexing Issues**

- Check local disk space for Chroma database
- Verify file permissions for chroma_db directory
- Ensure collection exists and is accessible

### **Performance Tips**

- Use appropriate chunk sizes for your documents
- Monitor folder size and file count
- Regular cleanup of unused files

## 📈 Future Enhancements

- **Multi-format Support**: Word, Excel, PowerPoint documents
- **Real-time Monitoring**: Automatic folder change detection
- **Advanced Filtering**: Content-based file filtering
- **Collaboration Features**: Multi-user access control
- **Backup & Recovery**: Automated metadata backups

## 🤝 Contributing

Feel free to submit issues and enhancement requests!

## 📄 License

This project is licensed under the MIT License.
