from pydantic import BaseModel

from app.schemas.public_report import DecisionReportPublic

class DocumentAnalyzeRequest(BaseModel):

    file_name: str
    sender: str
    recipient: str
    channel_id: int

DocumentAnalyzeResponse = DecisionReportPublic
