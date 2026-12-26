import streamlit as st
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_community.llms import ollama
from langchain_ollama import OllamaLLM

import os
from dotenv import load_dotenv
load_dotenv()

## settig up Langsmith tracking
os.environ["LANGCHAIN_API_KEY"] = os.getenv("LANGCHAIN_API_KEY")
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_PROJECT"] = "Q&A Chatbot With Ollama"

## Prompt template

prompt =ChatPromptTemplate(
    [
        ("system" , "You are help full assistance provide answer to the question"),
        ("user" , "question : {question}")
    ]
)

ouput_parser = StrOutputParser()
def generate_response(question,llm,temperature,max_tokens,):
    llm = OllamaLLM(
        model = llm,
        temperature=temperature,
        max_tokens=max_tokens
    )
    chain = prompt | llm | ouput_parser

    response =chain.invoke({"question" : question})
    return response

## Now seting up streamlit

st.title("Q&A Chatbot with Ollama Pratvi Griva and Jaiditya")

# ## Select the OpenAI model
llm=st.sidebar.selectbox("Select Open Source model",["mistral","llama3.2"])

## Adjust response parameter
temperature=st.sidebar.slider("Temperature",min_value=0.0,max_value=1.0,value=0.7)
max_tokens = st.sidebar.slider("Max Tokens", min_value=50, max_value=300, value=150)

## MAin interface for user input
st.write("Goe ahead and ask any question")
user_input=st.text_input("You:")



if user_input :
    response=generate_response(user_input,llm,temperature,max_tokens)
    st.write(response)
else:
    st.write("Please provide the user input")



