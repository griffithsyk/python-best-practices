from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class CredentialSubject(BaseModel):
    """
    Represents the subject of the credential (the claims).
    In a real VC, this would be a JSON-LD object, but for BBS+, we often flatten it to a list of messages.
    """
    id: str
    attributes: Dict[str, str] = Field(..., description="Key-value pairs of attributes")

class VerifiableCredential(BaseModel):
    """
    A simplified Verifiable Credential model.
    """
    context: List[str] = Field(default=["https://www.w3.org/2018/credentials/v1"], alias="@context")
    type: List[str] = Field(default=["VerifiableCredential"])
    issuer: str
    issuanceDate: str
    credentialSubject: CredentialSubject
    proof: Optional[Dict[str, Any]] = None  # The BBS signature will be stored here

class VerifiablePresentation(BaseModel):
    """
    A simplified Verifiable Presentation model.
    """
    context: List[str] = Field(default=["https://www.w3.org/2018/credentials/v1"], alias="@context")
    type: List[str] = Field(default=["VerifiablePresentation"])
    verifiableCredential: List[VerifiableCredential] = [] # In ZKP, we might not include the full VC
    proof: Dict[str, Any]  # The ZK proof
    holder: Optional[str] = None
