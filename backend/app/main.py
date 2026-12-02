import os
import logging
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from app.parser import extract_docx_lines, extract_pdf_lines
from app.llm_client import LLMOutputError, LLMProviderError
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.embeddings import warm_up as warm_up_embeddings
from timing import StepTimer
from app.pipeline import NoResumeContentError, analyze

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")


LINE_READERS = {
    ".docx" : extract_docx_lines,
    ".pdf" : extract_pdf_lines
}

EVIDENCE_CHUNKS = 6

@asynccontextmanager
async def lifespan(app: FastAPI):
    warm_up_embeddings()
    yield

app = FastAPI(
    title="CVlint API",
    description="Evidence-grounded job-fit analysis",
    version="0.2.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173",],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {
        "message": "CVlint API is running"
    }

def read_uploaded_resume(resume: UploadFile) -> list[dict]:
    suffix = os.path.splitext(resume.filename or "")[1].lower()
    reader = LINE_READERS.get(suffix)
    if reader is None:
        raise HTTPException(status_code=400, detail="Only .docx and .pdf resumes are supported")
    try:
        return reader(resume.file)
    except Exception as error:
        raise HTTPException(status_code=400, detail=f"Could not read this {suffix} file") from error   
    
@app.post("/api/v1/parse-resume")
def parse_resume(resume: UploadFile = File(...),job_desc: str = Form(...)):
    timer = StepTimer()
    if not job_desc.strip():
        raise HTTPException(status_code=400, detail="Please provide a job description")
    
    with timer.step("read_uploaded_resume"):
        lines = read_uploaded_resume(resume)
    
    try : 
        result = analyze(lines, job_desc, timer)
    except NoResumeContentError as error:
        raise HTTPException(status_code=422, detail="No resume content could be found in this file. Scanned PDFs (images of text) are not supported") from error
    except LLMOutputError as error:
        raise HTTPException(status_code=502, detail="The AI model returned an invalid response. Please try again") from error
    except ConnectionError as error: 
        raise HTTPException(status_code=503, detail="The AI model is not reachable. Is Ollama running?") from error
    except LLMProviderError as error:
        logging.getLogger("cvlint").error("LLM provider error: %s", error)
        raise HTTPException(status_code=503, detail="The AI model provider returned an error. Please try again later") from error
    
    return {
        "filename": resume.filename,
        **result
    }