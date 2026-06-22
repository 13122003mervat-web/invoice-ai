import os
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

from pydantic import BaseModel, Field


load_dotenv()


# ---------- Model ----------
class InvoiceTotal(BaseModel):
    total_invoice: float = Field(..., description="إجمالي الفاتورة")
    category: str = Field(..., description="تصنيف الفاتورة")


parser = PydanticOutputParser(pydantic_object=InvoiceTotal)


# ---------- LLM ----------
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0
)


# ---------- Prompt ----------
prompt = ChatPromptTemplate.from_messages([
    ("system", """
You are an expert invoice analyzer.

Extract:
1. total_invoice (number)
2. category (one of:
طعام ومشروبات، تسوق، سفر، صحة وعلاج، مواصلات، فواتير، تعليم ودورات، ترفيه، ادخار، صدقات وتبرعات، صيانة وإصلاحات، أقساط وديون، أخرى)

Return ONLY valid JSON.

{format_instructions}
"""),
    ("user", [
        {
            "type": "text",
            "text": "Analyze this invoice image."
        },
        {
            "type": "image_url",
            "image_url": {"url": "data:image/jpeg;base64,{image_data}"}
        }
    ])
])


prompt = prompt.partial(
    format_instructions=parser.get_format_instructions()
)


# ---------- Pipeline ----------
from utils.img64 import read_image_base64

pipeline = prompt | llm | parser


# ---------- Function ----------
def get_invoice_total(img_path: str):
    image_data = read_image_base64(img_path)

    result = pipeline.invoke({
        "image_data": image_data
    })

    return result