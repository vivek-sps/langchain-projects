import os
import streamlit as st
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain.chains.retrieval import create_retrieval_chain
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import CharacterTextSplitter
from model_manager import ModelManager
import json
import time

load_dotenv()

# Custom CSS for professional styling
st.set_page_config(
    page_title="DocuTalker - Document Q&A System",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        color: white;
        text-align: center;
    }
    
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        border-left: 4px solid #667eea;
    }
    
    .query-section {
        background: #f8f9fa;
        padding: 2rem;
        border-radius: 10px;
        margin: 1rem 0;
        border: 1px solid #e9ecef;
    }
    
    .answer-section {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        border-left: 4px solid #28a745;
        margin: 1rem 0;
    }
    
    .source-section {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        margin: 0.5rem 0;
        border-left: 3px solid #17a2b8;
    }
    
    .sidebar-stats {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        margin: 0.5rem 0;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
    
    .sidebar-config {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        margin: 0.5rem 0;
        border: 1px solid #e9ecef;
    }
    
    .stButton > button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 25px;
        padding: 0.5rem 2rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
    }
    
    .stSelectbox > div > div {
        border-radius: 8px;
    }
    
    .stTextInput > div > div > input {
        border-radius: 8px;
    }
    
    .status-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 15px;
        font-size: 0.875rem;
        font-weight: 500;
    }
    
    .status-active {
        background: #d4edda;
        color: #155724;
        border: 1px solid #c3e6cb;
    }
    
    .status-inactive {
        background: #f8d7da;
        color: #721c24;
        border: 1px solid #f5c6cb;
    }
    
    .sidebar-metric {
        text-align: center;
        padding: 0.5rem;
        margin: 0.5rem 0;
        background: #f8f9fa;
        border-radius: 6px;
    }
    
    .sidebar-metric-value {
        font-size: 1.5rem;
        font-weight: bold;
        color: #667eea;
    }
    
    .sidebar-metric-label {
        font-size: 0.75rem;
        color: #6c757d;
        margin-top: 0.25rem;
    }
    
    .file-item {
        background: white;
        padding: 0.5rem;
        border-radius: 4px;
        margin: 0.25rem 0;
        border-left: 3px solid #17a2b8;
        font-size: 0.8rem;
    }
    

    
    .upload-success {
        background: #d4edda;
        color: #155724;
        padding: 0.5rem;
        border-radius: 4px;
        margin: 0.25rem 0;
        border-left: 3px solid #28a745;
    }
    
    .upload-error {
        background: #f8d7da;
        color: #721c24;
        padding: 0.5rem;
        border-radius: 4px;
        margin: 0.25rem 0;
        border-left: 3px solid #dc3545;
    }
</style>
""", unsafe_allow_html=True)

# Metadata file path
METADATA_FILE = "folder_metadata.json"

def load_metadata():
    """Load existing metadata from file"""
    if os.path.exists(METADATA_FILE):
        with open(METADATA_FILE, 'r') as f:
            return json.load(f)
    return {"folder_path": "", "last_sync": "", "files": {}}

def save_metadata(metadata):
    """Save metadata to file"""
    with open(METADATA_FILE, 'w') as f:
        json.dump(metadata, f, indent=2)

def get_file_metadata(file_path):
    """Get file metadata (size, modification time)"""
    stat = os.stat(file_path)
    return {
        "size": stat.st_size,
        "modified": time.ctime(stat.st_mtime),
        "modified_timestamp": stat.st_mtime
    }

def scan_pdf_folder(folder_path):
    """Scan folder for PDF files"""
    if not os.path.exists(folder_path):
        return []
    
    pdf_files = []
    for file in os.listdir(folder_path):
        if file.lower().endswith('.pdf'):
            file_path = os.path.join(folder_path, file)
            pdf_files.append((file, file_path))
    
    return pdf_files

def detect_changes(folder_path, existing_metadata):
    """Detect new, modified, and deleted files"""
    current_files = scan_pdf_folder(folder_path)
    existing_files = existing_metadata.get("files", {})
    
    new_files = []
    modified_files = []
    deleted_files = []
    
    # Check for new and modified files
    for filename, file_path in current_files:
        current_meta = get_file_metadata(file_path)
        
        if filename not in existing_files:
            new_files.append((filename, file_path, current_meta))
        else:
            existing_meta = existing_files[filename]
            if current_meta["modified_timestamp"] > existing_meta.get("modified_timestamp", 0):
                modified_files.append((filename, file_path, current_meta))
    
    # Check for deleted files
    for filename in existing_files:
        if not any(f[0] == filename for f in current_files):
            deleted_files.append(filename)
    
    return new_files, modified_files, deleted_files

def process_pdf_file(file_path, filename, chunk_size, chunk_overlap):
    """Process single PDF file and return chunks"""
    try:
        loader = PyPDFLoader(file_path)
        documents = loader.load()
        
        # Add filename as metadata
        for doc in documents:
            doc.metadata["source_file"] = filename
            doc.metadata["file_path"] = file_path
        
        text_splitter = CharacterTextSplitter(
            separator="\n", 
            chunk_size=chunk_size, 
            chunk_overlap=chunk_overlap
        )
        texts = text_splitter.split_documents(documents)
        
        return texts, len(texts)
    except Exception as e:
        st.error(f"Error processing {filename}: {str(e)}")
        return None, 0

def sync_folder_to_index(folder_path, chunk_size, chunk_overlap):
    """Main sync function - process all files"""
    metadata = load_metadata()
    
    # Detect changes
    new_files, modified_files, deleted_files = detect_changes(folder_path, metadata)
    
    # Initialize models using model manager
    embeddings, llm, retrieval_prompt = model_manager.initialize_models()
    
    # Create Chroma vector store with persistent directory
    persist_directory = "chroma_db"
    vectorstore = Chroma(
        persist_directory=persist_directory,
        embedding_function=embeddings,
        collection_name=os.environ.get('INDEX_NAME', 'default-index')
    )
    
    processed_count = 0
    error_count = 0
    
    # Process new and modified files
    all_files_to_process = new_files + modified_files
    
    if all_files_to_process:
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        for i, (filename, file_path, file_meta) in enumerate(all_files_to_process):
            status_text.text(f"Processing {filename}...")
            
            # Process file
            texts, chunk_count = process_pdf_file(file_path, filename, chunk_size, chunk_overlap)
            
            if texts:
                try:
                    # Index in vector store
                    vectorstore.add_documents(texts)
                    
                    # Update metadata
                    metadata["files"][filename] = {
                        "path": file_path,
                        "size": file_meta["size"],
                        "modified": file_meta["modified"],
                        "modified_timestamp": file_meta["modified_timestamp"],
                        "indexed": True,
                        "chunk_count": chunk_count
                    }
                    
                    processed_count += 1
                except Exception as e:
                    st.error(f"Error indexing {filename}: {str(e)}")
                    error_count += 1
            else:
                error_count += 1
            
            # Update progress
            progress_bar.progress((i + 1) / len(all_files_to_process))
        
        progress_bar.empty()
        status_text.empty()
    
    # Remove deleted files from index
    for filename in deleted_files:
        try:
            # For Chroma, we need to delete by metadata filter
            # Get all documents with the specific source_file
            results = vectorstore.get(where={"source_file": filename})
            if results and results['ids']:
                vectorstore.delete(ids=results['ids'])
            del metadata["files"][filename]
        except Exception as e:
            st.error(f"Error removing {filename}: {str(e)}")
    
    # Update metadata
    metadata["folder_path"] = folder_path
    metadata["last_sync"] = time.ctime()
    save_metadata(metadata)
    
    return processed_count, error_count, len(deleted_files)

def get_available_files():
    """Get list of available files from folder metadata"""
    metadata = load_metadata()
    folder_files = list(metadata.get("files", {}).keys())
    return sorted(folder_files)

def is_running_in_docker():
    """Check if the application is running in a Docker container"""
    return os.path.exists("/app/pdf_documents")

def validate_pdf_file(uploaded_file):
    """Validate uploaded PDF file"""
    # Check file size (100MB limit)
    max_size = 100 * 1024 * 1024  # 100MB in bytes
    if uploaded_file.size > max_size:
        return False, f"File size ({uploaded_file.size / (1024*1024):.1f}MB) exceeds 100MB limit"
    
    # Check if file is actually a PDF
    if not uploaded_file.name.lower().endswith('.pdf'):
        return False, "File must be a PDF"
    
    return True, "Valid PDF file"

# Load metadata
metadata = load_metadata()

# Set folder path based on environment
if is_running_in_docker():
    current_folder = "/app/pdf_documents"
else:
    current_folder = "./pdf_documents"

# Ensure folder exists
os.makedirs(current_folder, exist_ok=True)

# Update metadata with current folder
metadata["folder_path"] = current_folder
save_metadata(metadata)

filename_options = get_available_files()

# Initialize model manager
@st.cache_resource
def get_model_manager():
    return ModelManager()

model_manager = get_model_manager()

# Sidebar - Document Management
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; margin-bottom: 1rem;">
        <h3>📁 Document Management</h3>
    </div>
    """, unsafe_allow_html=True)
    
    # Model Configuration Section
    st.markdown("""
    <div class="sidebar-config">
        <h4>🤖 Model Configuration</h4>
    </div>
    """, unsafe_allow_html=True)
    
    # Mode toggle
    offline_mode = st.toggle(
        "🖥️ Offline Mode", 
        value=model_manager.offline_mode,
        help="Enable offline mode to use local models (Ollama + sentence-transformers)"
    )
    
    # Show current mode info
    mode_info = model_manager.get_mode_info()
    st.info(mode_info)
    
    # Check Ollama status if in offline mode
    if offline_mode:
        if model_manager.check_ollama_status():
            st.success("✅ Ollama is running")
        else:
            st.error("❌ Ollama is not running. Please start Ollama to use offline mode.")
            st.info("💡 Install and start Ollama: https://ollama.ai")
    
    # Show Docker mode indicator
    if is_running_in_docker():
        st.info("🐳 Running in Docker mode - Files uploaded to ./pdf_documents/ folder")
    else:
        st.info("💻 Running in local mode - Files uploaded to ./pdf_documents/ folder")
    
    # File Upload Section
    st.markdown("""
    <div class="sidebar-config">
        <h4>📤 File Upload</h4>
    </div>
    """, unsafe_allow_html=True)
    
    # File uploader
    uploaded_files = st.file_uploader(
        "Upload PDF files",
        type=['pdf'],
        accept_multiple_files=True,
        help="Upload PDF files to be processed and indexed"
    )
    
    # Process uploaded files
    if uploaded_files:
        upload_folder = current_folder
        
        uploaded_count = 0
        error_count = 0
        
        # Show upload progress
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        for i, uploaded_file in enumerate(uploaded_files):
            status_text.text(f"Processing {uploaded_file.name}...")
            
            # Validate file first
            is_valid, validation_message = validate_pdf_file(uploaded_file)
            
            if not is_valid:
                error_count += 1
                st.markdown(f"""
                <div class="upload-error">
                    ❌ {uploaded_file.name}: {validation_message}
                </div>
                """, unsafe_allow_html=True)
                continue
            
            try:
                # Create file path
                file_path = os.path.join(upload_folder, uploaded_file.name)
                
                # Check if file already exists
                if os.path.exists(file_path):
                    st.markdown(f"""
                    <div class="upload-error">
                    ⚠️ {uploaded_file.name}: File already exists (skipping)
                    </div>
                    """, unsafe_allow_html=True)
                    continue
                
                # Save uploaded file
                with open(file_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                
                uploaded_count += 1
                st.markdown(f"""
                <div class="upload-success">
                    ✅ Uploaded: {uploaded_file.name} ({(uploaded_file.size / (1024*1024)):.1f}MB)
                </div>
                """, unsafe_allow_html=True)
                
            except Exception as e:
                error_count += 1
                st.markdown(f"""
                <div class="upload-error">
                    ❌ Error uploading {uploaded_file.name}: {str(e)}
                </div>
                """, unsafe_allow_html=True)
            
            # Update progress
            progress_bar.progress((i + 1) / len(uploaded_files))
        
        progress_bar.empty()
        status_text.empty()
        
        if uploaded_count > 0:
            st.markdown(f"""
            <div class="sidebar-stats">
                <strong>📁 Upload Summary</strong><br>
                ✅ {uploaded_count} files uploaded successfully<br>
                {f"❌ {error_count} errors" if error_count > 0 else ""}<br>
                <small>Location: {upload_folder}</small>
            </div>
            """, unsafe_allow_html=True)
            
            # # Auto-sync after upload
            # if st.button("🔄 Auto-sync uploaded files", type="secondary"):
            #     with st.spinner("🔄 Processing uploaded files..."):
            #         processed, errors, deleted = sync_folder_to_index(
            #             upload_folder, 
            #             int(chunk_size), 
            #             int(chunk_overlap)
            #         )
                
            #     # Show results
            #     if processed > 0:
            #         st.success(f"✅ {processed} files processed")
            #     if errors > 0:
            #         st.warning(f"⚠️ {errors} errors")
                
            #     st.rerun()
    
    # Show current files in upload directory
    with st.expander("📁 Current Files in Directory", expanded=False):
        try:
            files = [f for f in os.listdir(current_folder) if f.lower().endswith('.pdf')]
            if files:
                for file in sorted(files):
                    file_path = os.path.join(current_folder, file)
                    file_size = os.path.getsize(file_path) / (1024 * 1024)  # MB
                    st.markdown(f"""
                    <div class="file-item">
                        <strong>📄 {file}</strong><br>
                        <small>{file_size:.1f}MB</small>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("No PDF files found in directory")
        except Exception as e:
            st.error(f"Error reading directory: {str(e)}")
    
    # Advanced Configuration
    with st.expander('⚙️ Advanced Config', expanded=False):
        chunk_size = st.text_input("Chunk Size:", value="1000", help="Characters per chunk")
        chunk_overlap = st.text_input("Chunk Overlap:", value="0", help="Overlap between chunks")
    
    # Sync Button
    if st.button("🔄 Sync Folder", type="primary", help="Process all PDF files in the documents folder"):
        with st.spinner("🔄 Syncing..."):
            processed, errors, deleted = sync_folder_to_index(
                current_folder, 
                int(chunk_size), 
                int(chunk_overlap)
            )
        
        # Show results
        if processed > 0:
            st.success(f"✅ {processed} files processed")
        if errors > 0:
            st.warning(f"⚠️ {errors} errors")
        if deleted > 0:
            st.info(f"🗑️ {deleted} removed")
        
        st.rerun()
    
    # Document Statistics
    st.markdown("""
    <div class="sidebar-config">
        <h4>📊 Statistics</h4>
    </div>
    """, unsafe_allow_html=True)
    
    if filename_options:
        # Count files
        folder_files = list(metadata.get("files", {}).keys())
        indexed_count = sum(1 for f in metadata.get("files", {}).values() if f.get("indexed", False))
        total_chunks = sum(f.get("chunk_count", 0) for f in metadata.get("files", {}).values())
        
        # Metrics in sidebar
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"""
            <div class="sidebar-metric">
                <div class="sidebar-metric-value">{len(filename_options)}</div>
                <div class="sidebar-metric-label">Documents</div>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown(f"""
            <div class="sidebar-metric">
                <div class="sidebar-metric-value">{indexed_count}</div>
                <div class="sidebar-metric-label">Indexed</div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown(f"""
        <div class="sidebar-metric">
            <div class="sidebar-metric-value">{total_chunks}</div>
            <div class="sidebar-metric-label">Total Chunks</div>
        </div>
        """, unsafe_allow_html=True)
        
        # Folder status
        if current_folder:
            st.markdown(f"""
            <div class="sidebar-stats">
                <strong>📁 Active Folder</strong><br>
                <small>{current_folder.split('/')[-1]}</small>
            </div>
            """, unsafe_allow_html=True)
        
        # File list in sidebar
        with st.expander("📋 Document List", expanded=False):
            if folder_files:
                for filename in folder_files:
                    file_info = metadata.get("files", {}).get(filename, {})
                    size_mb = file_info.get("size", 0) / (1024 * 1024)
                    chunks = file_info.get("chunk_count", 0)
                    
                    st.markdown(f"""
                    <div class="file-item">
                        <strong>📄 {filename}</strong><br>
                        <small>{size_mb:.1f}MB • {chunks} chunks</small>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Remove button
                    if st.button("🗑️", key=f"del_{filename}", help=f"Remove {filename}"):
                        try:
                            # Initialize models using model manager
                            embeddings, llm, retrieval_prompt = model_manager.initialize_models()
                            persist_directory = "chroma_db"
                            vectorstore = Chroma(
                                persist_directory=persist_directory,
                                embedding_function=embeddings,
                                collection_name=os.environ.get('INDEX_NAME', 'default-index')
                            )
                            # Get all documents with the specific source_file
                            results = vectorstore.get(where={"source_file": filename})
                            if results and results['ids']:
                                vectorstore.delete(ids=results['ids'])
                            del metadata["files"][filename]
                            save_metadata(metadata)
                            st.success(f"✅ Removed {filename}")
                            st.rerun()
                        except Exception as e:
                            st.error(f"❌ Error: {str(e)}")
    else:
        st.markdown("""
        <div class="sidebar-stats">
            <p>⚠️ No documents found</p>
            <small>Configure folder and sync to get started</small>
        </div>
        """, unsafe_allow_html=True)

# Main header
st.markdown("""
<div class="main-header">
    <h1>🔍 DocuTalker</h1>
    <p style="font-size: 1.2rem; margin: 0; opacity: 0.9;">Intelligent Document Q&A System</p>
</div>
""", unsafe_allow_html=True)



# Query section
st.markdown("""
<div class="query-section">
    <h2>💬 Ask Questions</h2>
</div>
""", unsafe_allow_html=True)

# User inputs in a clean layout
col1, col2 = st.columns([3, 1])

with col1:
    query = st.text_input(
        "Enter your question:",
        placeholder="e.g., What are the main points discussed in the documents?",
        help="Ask any question about your indexed documents"
    )

with col2:
    # File filter
    if filename_options:
        selected_filename = st.selectbox(
            "Filter by specific file (optional):",
            options=["-- All Files --"] + filename_options,
            help="Limit your search to a specific document"
        )
    else:
        selected_filename = "-- All Files --"

# Run query
if query:
    with st.spinner("🔍 Searching through your documents..."):
        index_number = os.environ.get('INDEX_NAME', 'default-index')
        
        # Initialize models using model manager
        embeddings, llm, retrieval_prompt = model_manager.initialize_models()
        
        # Vector DB setup
        persist_directory = "chroma_db"
        vectorstore = Chroma(
            persist_directory=persist_directory,
            embedding_function=embeddings,
            collection_name=index_number
        )

        # Retrieval setup
        combine_docs_chain = create_stuff_documents_chain(llm, retrieval_prompt)

        # Use filter only if filename is provided
        search_kwargs = {}
        if selected_filename != '-- All Files --':
            search_kwargs["filter"] = {"source_file": selected_filename}

        retriever = vectorstore.as_retriever(search_kwargs=search_kwargs)
        retrieval_chain = create_retrieval_chain(retriever=retriever, combine_docs_chain=combine_docs_chain)

        result = retrieval_chain.invoke({"input": query})

        # Display answer
        st.markdown("""
        <div class="answer-section">
            <h3>💡 Answer</h3>
        </div>
        """, unsafe_allow_html=True)
        
        st.write(result.get("answer", "No answer returned."))

        # Optional: Show retrieved context and sources
        if "context" in result:
            with st.expander("📄 View Source Context", expanded=False):
                for i, doc in enumerate(result["context"], 1):
                    source = doc.metadata.get("source_file", "Unknown source")
                    file_path = doc.metadata.get("file_path", "")
                    
                    st.markdown(f"""
                    <div class="source-section">
                        <h4>📄 Source {i}: {source}</h4>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    st.write(doc.page_content)
                    
                    # Show source info
                    if file_path:
                        st.caption(f"📁 File path: {file_path}")
                    
                    st.markdown("---")

# Show message if no files
if not filename_options:
    st.markdown("""
    <div class="metric-card">
        <h3>⚠️ No Documents Found</h3>
        <p>Please configure a folder and sync documents using the sidebar to get started.</p>
    </div>
    """, unsafe_allow_html=True)


