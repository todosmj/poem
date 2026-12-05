from flask import Flask, request, render_template
from flask_cors import CORS
import time
import os
import pymupdf
import tool

app = Flask(__name__)  # __name__ == '__main__'
CORS(app)

app.config['ALLOWED_EXTENSIONS']={'pdf','PDF'}

def allowed_size(fsize):
  return True if fsize <= 1024 * 1024 * 25 else False

def allowed_file(filename): # ccc.gif
  return '.' in filename and filename.rsplit(".",1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

# pdf to text 함수
def pdf_to_text(pdf_file_path: str):
    doc = pymupdf.open(pdf_file_path)

    header_height = 80 # 단위: 포인트(pt) -> PDF 표준 규격에서 정의하는 기본 단위
    footer_height = 80 # 단위: 포인트(pt)

    full_text = ''

    for page in doc:
        rect = page.rect # 페이지 크기 가져오기        
        header = page.get_text(clip=(0, 0, rect.width , header_height))
        footer = page.get_text(clip=(0, rect.height - footer_height, rect.width , rect.height))
        # 본문내용
        text = page.get_text(clip=(0, header_height, rect.width , rect.height - footer_height))
    
        full_text += text + '\n------------------------------------\n'


    txt_file_path = f'static/pdf/pdf_text.txt'

    with open(txt_file_path, 'w', encoding='utf-8') as f:
        f.write(full_text)

    return txt_file_path

# text 요약 함수
def summarize_txt(file_path: str, ): 
    
    # 주어진 텍스트 파일을 읽어들인다.
    with open(file_path, 'r', encoding='utf-8') as f:
        txt = f.read()

    # 요약을 위한 시스템 프롬프트를 생성한다.

    role = '요약 시스템이야'
    prompt = f''' 
     아래 글을 읽고, 저자의 문제 인식과 주장을 파악하고, 주요 내용을 요약하라. 

    작성해야 하는 포맷은 다음과 같다. 
    <ol style='margin:auto; width:800px; text-align:left;'>
    <li> 제목 :
    <br>
    <li> 저자의 문제 인식 및 주장 (15문장 이내):
    <br>
    <li> 저자 소개:
    </ol>
    <br>
    =============== 이하 텍스트 ===============

    { txt }
    '''

    return tool.answer(role,prompt,output='text')

@app.get('/')
def index():
  return "업로드된 논문 요약서비스"

# http://127.0.0.1:5000/pdf_upload
@app.get('/pdf_upload')
def form():
  return render_template('pdf_upload.html')

# http://127.0.0.1:5000/pdf_upload
@app.post('/pdf_upload')
def proc():
  time.sleep(3) 
  # 업로드된 파일 받기(하나만 받는다)
  f = request.files.get('file')
  # 파일사이즈 확인
  file_size = len(f.read())
  #파일 포인터를 처음으로 이동
  f.seek(0)
  #파일 사이즈 확인
  if allowed_size(file_size) == False:
    resp = {'message':"파일 사이즈가 25M를 넘습니다."+str(file_size/1024/1024)+' M'}
  
  #허용 가능한 파일 확장자인지 확인
  if f and allowed_file(f.filename):
    # 저장할 경로 지정(예:'static/pdf' 폴더에 저장)
    upload_folder = os.path.join(os.getcwd(),'static','pdf')
    if not os.path.exists(upload_folder):
      os.makedirs(upload_folder)
    # 파일저장
    f.save(os.path.join(upload_folder,f.filename))
    # 업로드된 파일 
    file_path = os.path.join(upload_folder,f.filename)
    # pdf를 text 파일로 변환
    file = pdf_to_text(file_path)
    # text를 요약
    summary = summarize_txt(file)
    resp = {'summary':summary}
    f.close()
  else:
    resp = {'message':'전송할 수 없는 파일 형식입니다.'}

  return resp

app.run(host="0.0.0.0", port=5000, debug=True) # 0.0.0.0: 어디서나 접속, debug=True: 소스 변경시 자동 재시작
'''
python main.py
'''