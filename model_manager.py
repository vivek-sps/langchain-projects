"""
Model Manager for DocuTalker
Handles both online (OpenAI) and offline (local models) modes
"""

import os
import streamlit as st
from typing import Optional, Tuple
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.llms import Ollama
from langchain.schema import BaseLanguageModel, BaseEmbeddings
from langchain.prompts import PromptTemplate
import config

class ModelManager:
    """Manages model initialization for both online and offline modes"""
    
    def __init__(self):
        self.offline_mode = config.OFFLINE_MODE
        self.embeddings = None
        self.llm = None
        self.retrieval_prompt = None
        
    def initialize_models(self) -> Tuple[BaseEmbeddings, BaseLanguageModel, PromptTemplate]:
        """Initialize embeddings, LLM, and retrieval prompt based on mode"""
        
        # Initialize embeddings
        self.embeddings = self._get_embeddings()
        
        # Initialize LLM
        self.llm = self._get_llm()
        
        # Initialize retrieval prompt
        self.retrieval_prompt = self._get_retrieval_prompt()
        
        return self.embeddings, self.llm, self.retrieval_prompt
    
    def _get_embeddings(self) -> BaseEmbeddings:
        """Get embeddings model based on mode"""
        if self.offline_mode:
            return self._get_offline_embeddings()
        else:
            return self._get_online_embeddings()
    
    def _get_offline_embeddings(self) -> BaseEmbeddings:
        """Initialize offline embeddings using sentence-transformers"""
        try:
            st.info("🔄 Loading offline embeddings model...")
            embeddings = HuggingFaceEmbeddings(
                model_name=config.DEFAULT_EMBEDDING_MODEL,
                model_kwargs={'device': 'cpu'},
                encode_kwargs={'normalize_embeddings': True}
            )
            st.success("✅ Offline embeddings loaded successfully")
            return embeddings
        except Exception as e:
            st.error(f"❌ Failed to load offline embeddings: {str(e)}")
            st.warning("🔄 Falling back to online embeddings...")
            return self._get_online_embeddings()
    
    def _get_online_embeddings(self) -> BaseEmbeddings:
        """Initialize online embeddings using OpenAI"""
        try:
            if not config.OPENAI_API_KEY:
                raise ValueError("OpenAI API key not found")
            
            embeddings = OpenAIEmbeddings(api_key=config.OPENAI_API_KEY)
            st.success("✅ Online embeddings loaded successfully")
            return embeddings
        except Exception as e:
            st.error(f"❌ Failed to load online embeddings: {str(e)}")
            if not self.offline_mode:
                st.warning("🔄 Falling back to offline embeddings...")
                return self._get_offline_embeddings()
            else:
                raise e
    
    def _get_llm(self) -> BaseLanguageModel:
        """Get LLM model based on mode"""
        if self.offline_mode:
            return self._get_offline_llm()
        else:
            return self._get_online_llm()
    
    def _get_offline_llm(self) -> BaseLanguageModel:
        """Initialize offline LLM using Ollama"""
        try:
            st.info("🔄 Loading offline LLM model...")
            llm = Ollama(
                model=config.DEFAULT_LLM_MODEL,
                temperature=0.1
            )
            st.success("✅ Offline LLM loaded successfully")
            return llm
        except Exception as e:
            st.error(f"❌ Failed to load offline LLM: {str(e)}")
            st.warning("🔄 Falling back to online LLM...")
            return self._get_online_llm()
    
    def _get_online_llm(self) -> BaseLanguageModel:
        """Initialize online LLM using OpenAI"""
        try:
            if not config.OPENAI_API_KEY:
                raise ValueError("OpenAI API key not found")
            
            llm = ChatOpenAI(
                api_key=config.OPENAI_API_KEY,
                temperature=0.1
            )
            st.success("✅ Online LLM loaded successfully")
            return llm
        except Exception as e:
            st.error(f"❌ Failed to load online LLM: {str(e)}")
            if not self.offline_mode:
                st.warning("🔄 Falling back to offline LLM...")
                return self._get_offline_llm()
            else:
                raise e
    
    def _get_retrieval_prompt(self) -> PromptTemplate:
        """Get retrieval prompt template"""
        # Local prompt template instead of using LangChain Hub
        template = """You are a helpful AI assistant that answers questions based on the provided context.

Context: {context}

Question: {question}

Please provide a comprehensive answer based on the context above. If the context doesn't contain enough information to answer the question, say so. Be accurate and helpful.

Answer:"""

        return PromptTemplate(
            template=template,
            input_variables=["context", "question"]
        )
    
    def get_mode_info(self) -> str:
        """Get current mode information"""
        if self.offline_mode:
            return f"🖥️ Offline Mode - Embeddings: {config.DEFAULT_EMBEDDING_MODEL}, LLM: {config.DEFAULT_LLM_MODEL}"
        else:
            return "☁️ Online Mode - OpenAI GPT"
    
    def check_ollama_status(self) -> bool:
        """Check if Ollama is running"""
        try:
            import requests
            response = requests.get("http://localhost:11434/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False
