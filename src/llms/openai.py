"""
LLM initialization and configuration.
Supports: Gemini (FREE), Groq (FREE), OpenAI (Paid)
"""

import os
from dotenv import load_dotenv

load_dotenv()

# Choose your LLM provider (uncomment one)

# OPTION 1: Google Gemini (FREE - Recommended!)
from langchain_google_genai import ChatGoogleGenerativeAI
llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",
    temperature=0,
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

# OPTION 2: Groq (FREE - Fastest!)
# from langchain_groq import ChatGroq
# llm = ChatGroq(
#     model="llama-3.1-70b-versatile",
#     temperature=0,
#     groq_api_key=os.getenv("GROQ_API_KEY")
# )

# OPTION 3: OpenAI (Paid)
# from langchain_openai import ChatOpenAI
# llm = ChatOpenAI(
#     model="gpt-4o",
#     temperature=0,
#     openai_api_key=os.getenv("OPENAI_API_KEY")
# )