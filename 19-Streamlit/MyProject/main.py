import streamlit as st
from langchain_core.messages.chat import ChatMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv
from langchain_core.prompts import load_prompt
from langchain import hub

load_dotenv()

st.title("나의 챗 GPT TEST")

## c처음 1번 실행
if "messages" not in st.session_state:
    # 대화기록 저장하기 위한 용도
    st.session_state.messages = []

# 사이드바
with st.sidebar:
    # 초기화 버튼생성
    clear_btn = st.button("대화기록 초기화")

    selected_prompt = st.selectbox("프롬프트를 선택해주세요", ("기본", "요약"), index=0)


# 초기화 버튼 눌리면
if clear_btn:
    st.session_state["messages"] = []
    # st.experimental_rerun()


# 이전 대화를 출력
def print_messages():
    for Chat_Message in st.session_state.messages:
        st.chat_message(Chat_Message.role).write(Chat_Message.content)


# 이전 대화를 출력
# for role, message in st.session_state.messages:
#     st.chat_message(role).write(message)


# 새로운 메세지를 추가
def add_message(role, message):
    st.session_state["messages"].append(ChatMessage(role=role, content=message))


# 새로운 체인을 생성
def create_chain(prompt_type):

    # 프롬프트
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", "당신은 도우미입니다. 간단하게 답변해주세요."),
            ("user", "#Question:\n{question}"),
        ]
    )
    if prompt_type == "요약":
        prompt = hub.pull("teddynote/chain-of-density-map-korean")

    # LLM
    llm = ChatOpenAI(model="gpt-4o", temperature=0)

    # 출력파서
    output_parser = StrOutputParser()

    # 체인 생성
    chain = prompt | llm | output_parser
    return chain


# 이전 대화를 출력
print_messages()

# 사용자 입력
user_input = st.chat_input("안녕!")

# 만약에 사용자가 입력이 들어오면..
if user_input:
    # 사용자입력
    st.chat_message("user").write(user_input)

    # chain 생성
    chain = create_chain(selected_prompt)

    # 유저의 질문을 체인에 전달하여 AI 답변을 받음
    # ai_anser = chain.invoke({"question": user_input})
    response = chain.stream({"question": user_input})
    with st.chat_message("assistant"):
        # 빈공간 컨테이너를 만들어서, 여기에 토큰 스트리밍을 하면서 답변을 출력
        container = st.empty()
        ai_anser = ""
        for token in response:
            ai_anser += token
            container.markdown(ai_anser)

    # 대화기록 저장
    add_message("user", user_input)
    add_message("assistant", ai_anser)
