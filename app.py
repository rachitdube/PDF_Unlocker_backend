from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import tempfile
import pikepdf
import os
import shutil

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "PDF Unlocker API is running"}

@app.post("/unlock")
async def unlock_pdf(
    file: UploadFile = File(...),
    password: str = Form(...)
):
    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".pdf"
        ) as temp_input:

            shutil.copyfileobj(file.file, temp_input)

        output_path = temp_input.name.replace(
            ".pdf",
            "_unlocked.pdf"
        )

        with pikepdf.open(
            temp_input.name,
            password=password
        ) as pdf:
            pdf.save(output_path)

        return FileResponse(
            output_path,
            media_type="application/pdf",
            filename=file.filename.replace(
                ".pdf",
                "_unlocked.pdf"
            )
        )

    except pikepdf.PasswordError:
        raise HTTPException(
            status_code=401,
            detail="Incorrect password"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )