import streamlit as st
import tempfile
import os

from langchain_community.document_loaders import PyPDFLoader

def pdf_to_document(uploaded_file):
  temp_dir = tempfile.TemporaryDirectory() # 임시폴더 생성
  temp_filepath = os.path.join(temp_dir.name, uploaded_file.name)
  with open(temp_filepath, "wb") as f:
      f.write(uploaded_file.getvalue())
  loader = PyPDFLoader(temp_filepath)#임시폴더에서 업로드된 pdf로딩
  pages = loader.load_and_split()
  return pages



st.title("Chat PDF 😀")

uploaded_file = st.file_uploader('PDF 파일 업로드', type=["pdf"])
if uploaded_file is not None:
  pages = pdf_to_document(uploaded_file)
  print(pages[0])


