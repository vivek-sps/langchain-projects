#!/bin/bash

# DocuTalker Docker Deployment Script

set -e

echo "🚀 DocuTalker Docker Deployment"
echo "================================"

# Check if .env file exists
if [ ! -f .env ]; then
    echo "❌ .env file not found!"
    echo "Please create a .env file with the following content:"
    echo ""
    echo "OPENAI_API_KEY=your_openai_api_key_here"
    echo "INDEX_NAME=your_collection_name_here"
    echo ""
    exit 1
fi

# Load environment variables
source .env

# Check if OPENAI_API_KEY is set
if [ -z "$OPENAI_API_KEY" ]; then
    echo "❌ OPENAI_API_KEY not found in .env file"
    exit 1
fi

echo "✅ Environment variables loaded"

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p pdf_documents
mkdir -p chroma_db

# Ensure proper permissions for Docker
chmod 755 pdf_documents
chmod 755 chroma_db

echo "📋 Directory structure created:"
echo "  - ./pdf_documents/ (upload PDF files here or use the uploader)"
echo "  - ./chroma_db/ (Chroma database storage)"
echo "  - ./folder_metadata.json (file tracking metadata)"

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker and try again."
    exit 1
fi

echo "✅ Docker is running"

# Build and start the application
echo "🔨 Building and starting DocuTalker..."
docker-compose up --build -d

echo ""
echo "✅ DocuTalker is now running!"
echo ""
echo "🌐 Access the application at: http://localhost:8501"
echo ""
echo "📁 Place your PDF files in the 'pdf_documents' folder"
echo "💾 Chroma database is stored in 'chroma_db' folder"
echo ""
echo "📋 Useful commands:"
echo "  - View logs: docker-compose logs -f"
echo "  - Stop app: docker-compose down"
echo "  - Restart app: docker-compose restart"
echo "  - Update app: docker-compose up --build -d"
echo ""
