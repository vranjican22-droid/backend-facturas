from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import anthropic
import base64
import json
import re

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

client = anthropic.Anthropic()

PROMPT_PDF = """Extraé los datos de esta factura electrónica argentina y respondé SOLO con JSON sin markdown:
{"cuit":"CUIT emisor sin guiones 11 dígitos","tipo":"código tipo (11=FactC,1=FactA,6=FactB,19=FactE)","pdv":"punto de venta 5 dígitos","nro":"número comprobante 8 dígitos","cae":"CAE exactamente 14 dígitos","vcae":"fecha vto CAE YYYY-MM-DD","fecha":"fecha emisión YYYY-MM-DD","imp":"importe total solo número entero sin decimales","razon":"razón social emisor","recep":"CUIT receptor sin guiones","iva":"monotributo o ri o exento"}"""

PROMPT_QR = """Esta imagen tiene un código QR de factura ARCA/AFIP argentina. Leé el QR y extraé los datos. Respondé SOLO con JSON sin markdown:
{"cuit":"CUIT emisor","tipoCmp":"tipo número","ptoVta":"punto venta","nroCmp":"número comprobante","codAut":"CAE 14 dígitos","fecha":"YYYY-MM-DD","importe":"número entero","nroDocRec":"CUIT receptor"}"""


@app.post("/extraer-pdf")
async def extraer_pdf(file: UploadFile = File(...)):
    try:
        content = await file.read()
        b64 = base64.standard_b64encode(content).decode()
        
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=500,
            messages=[{
                "role": "user",
                "content": [
                    {"type": "document", "source": {"type": "base64", "media_type": "application/pdf", "data": b64}},
                    {"type": "text", "text": PROMPT_PDF}
                ]
            }]
        )
        
        txt = response.content[0].text.strip()
        txt = re.sub(r'```json|```', '', txt).strip()
        data = json.loads(txt)
        return {"ok": True, "data": data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/leer-qr")
async def leer_qr(file: UploadFile = File(...)):
    try:
        content = await file.read()
        b64 = base64.standard_b64encode(content).decode()
        media_type = file.content_type or "image/jpeg"
        
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=400,
            messages=[{
                "role": "user",
                "content": [
                    {"type": "image", "source": {"type": "base64", "media_type": media_type, "data": b64}},
                    {"type": "text", "text": PROMPT_QR}
                ]
            }]
        )
        
        txt = response.content[0].text.strip()
        txt = re.sub(r'```json|```', '', txt).strip()
        data = json.loads(txt)
        return {"ok": True, "data": data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/")
def root():
    return {"status": "ok", "service": "Verificador de Facturas API"}
