from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from dotenv import load_dotenv
import asyncio
import os

load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")

current_dir = os.path.dirname(os.path.abspath(__file__))

# main()이라는 비동기 함수를 정의합니다.
async def main():
    # OpenAI API 키를 사용하여 OpenAIEmbeddings 클래스를 초기화합니다.
    embeddings = OpenAIEmbeddings(api_key=api_key)

    # 지정된 임베딩을 사용하여 로컬에 저장된 FAISS 인덱스를 로드합니다.
    # allow_dangerous_deserialization=True 옵션은 역직렬화를 허용합니다.
    load_db = FAISS.load_local(f'{current_dir}/faiss-cpu', embeddings, allow_dangerous_deserialization=True)

    # 검색할 쿼리 문자열을 정의합니다.
    query = "기존에 프로젝트가 있는데 연동할수 있나요?"

    # 로드된 FAISS 인덱스를 사용하여 쿼리와 유사한 문서를 검색, 동기함수로 검색
    # `similarity_search` 메서드는 쿼리와 가장 유사한 문서를 찾기 위해 사용
    # `query` 변수는 사용자가 검색하려는 질문이나 문장을 담고 있다.
    # `k=2`는 가장 유사한 문서 2개를 반환하도록 지정.
    result = load_db.similarity_search(query, k=2)

    print(len(result),"\n")

    # 비동기 함수로 검색 
    # 질문을 임베딩 벡터로 변환합니다.
    embedding_vector_query = embeddings.embed_query(query)
    # print("Query vector: ", embedding_vector_query, "\n")

    # 임베딩 벡터를 사용하여 비동기 방식으로 유사한 문서를 검색.
    docs = await load_db.asimilarity_search_by_vector(embedding_vector_query, k=2)

    print(len(docs),'\n')


    # 동기 및 비동기 검색결과 출력
    print("=== 동기 검색 결과 ===")
    for doc in result:
      print(doc.page_content,'\n')

    print("=== 비동기 검색 결과 ===")
    for doc in docs:
      print(doc.page_content,'\n')


# 이 스크립트가 직접 실행될 때, main() 함수를 asyncio.run()을 사용하여 실행합니다.
if __name__ == "__main__":
    asyncio.run(main())
