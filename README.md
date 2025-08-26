# DocuTalker - Local Folder Document Q&A System

A Streamlit-based document Q&A application that automatically processes PDF files from a local folder and allows users to ask questions about their content using AI-powered retrieval.

## 🚀 Features

### 📁 **Folder-Based Processing**

- **Automatic PDF Detection**: Scans a configured folder for PDF files
- **Smart Change Detection**: Only processes new or modified files
- **Manual Sync**: Click sync button to process folder changes
- **File Management**: View, re-index, and remove files from the index

### 📤 **File Upload System**

- **Simple File Browser**: Easy file selection interface
- **Multiple File Support**: Upload multiple PDFs at once
- **File Validation**: Automatic size and format validation (100MB limit)
- **Progress Tracking**: Real-time upload progress and status
- **Duplicate Detection**: Prevents overwriting existing files

### 🤖 **Model Configuration**

- **Mode Toggle**: Switch between online and offline modes
- **Automatic Fallback**: Falls back to alternative models if primary fails
- **Model Status**: Real-time status monitoring for Ollama
- **Flexible Configuration**: Easy model switching and configuration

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

## 🖥️ Offline Mode Support

DocuTalker now supports **complete offline operation** using local models:

### **Offline Components**

- **Embeddings**: `sentence-transformers` (all-MiniLM-L6-v2) - 80MB, fast
- **LLM**: Ollama with Llama2/Mistral - 3-7GB, good quality
- **Vector DB**: Chroma (already local)

### **Benefits of Offline Mode**

- ✅ **Complete Privacy**: No data leaves your machine
- ✅ **No API Costs**: Zero ongoing costs
- ✅ **Works Offline**: No internet required after setup
- ✅ **Full Control**: Complete ownership of your AI pipeline

### **Migration Steps**

If you're upgrading from a Pinecone version:

1. Run the migration script: `python migrate_to_chroma.py`
2. Install new dependencies: `pip install -r requirements.txt`
3. Re-sync your documents (they'll be stored locally now)

## 🛠️ Installation & Setup

### **Prerequisites**

- Python 3.8+ (for local development)
- Docker and Docker Compose (for containerized deployment)
- OpenAI API key
- No cloud vector database required (uses local Chroma)

### **Environment Variables**

Create a `.env` file with:

```env
OPENAI_API_KEY=your_openai_api_key
INDEX_NAME=your_collection_name
```

### **Installation**

#### **Option 1: Local Development**

```bash
pip install -r requirements.txt
```

#### **Option 2: Docker Deployment (Recommended)**

```bash
# Copy environment template
cp env.example .env

# Edit .env file with your OpenAI API key
nano .env

# Run deployment script
./deploy.sh
```

#### **Option 3: Offline Mode Setup**

```bash
# Run offline mode setup script
python setup_offline.py

# Or manually:
# 1. Install Ollama: https://ollama.ai
# 2. Start Ollama: ollama serve
# 3. Download model: ollama pull llama2
# 4. Set OFFLINE_MODE=true in .env
```

### **Running the Application**

#### **Local Development**

```bash
streamlit run chat.py
```

#### **Docker Deployment**

```bash
# Start the application
docker-compose up -d

# View logs
docker-compose logs -f

# Stop the application
docker-compose down
```

## 🐳 Docker Deployment

### **Quick Start**

1. **Clone and navigate to the project:**

   ```bash
   cd docuTalker-streamlit
   ```

2. **Set up environment:**

   ```bash
   cp env.example .env
   # Edit .env with your OpenAI API key
   ```

3. **Deploy with Docker:**

   ```bash
   ./deploy.sh
   ```

4. **Access the application:**
   - Open http://localhost:8501 in your browser

### **Docker Features**

- **Persistent Storage**: Chroma database and metadata persist across container restarts
- **Volume Mounting**: PDF documents folder is mounted for easy file management
- **Health Checks**: Automatic health monitoring
- **Non-root User**: Secure container execution
- **Environment Variables**: Easy configuration management

### **Docker Commands**

```bash
# Build and start
docker-compose up --build -d

# View logs
docker-compose logs -f

# Stop application
docker-compose down

# Restart application
docker-compose restart

# Update application
docker-compose up --build -d

# View container status
docker-compose ps
```

### **Volume Management**

- **PDF Documents**: Place files in `./pdf_documents/` folder (mounted to `/app/pdf_documents` in container)
- **Chroma Database**: Stored in `./chroma_db/` folder (persistent across container restarts)
- **Metadata**: Stored in `./folder_metadata.json` (persistent across container restarts)

### **Docker Folder Structure**

```
docuTalker-streamlit/
├── pdf_documents/          # Place your PDF files here
├── chroma_db/              # Chroma database (auto-created)
├── folder_metadata.json    # File tracking (auto-created)
└── ... (other files)
```

## 📖 Usage Guide

### **1. Upload Documents (Recommended)**

1. Use the **File Upload** section in the sidebar
2. Click "Browse files" to select PDF files
3. Files are automatically validated and uploaded
4. Use the "Sync Folder" button to process uploaded files

### **2. Sync Documents**

1. Click the "🔄 Sync Folder" button in the sidebar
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
├── Dockerfile                 # Docker container configuration
├── docker-compose.yml         # Docker Compose configuration
├── deploy.sh                  # Deployment script
├── env.example                # Environment variables template
├── .dockerignore              # Docker build exclusions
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
