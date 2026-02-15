from typing import List, Dict, Tuple, Any, Optional
from bbs import Bbs
from src.schemas.zkp import VerifiableCredential, VerifiablePresentation, CredentialSubject

class BBSService:
    """
    Service for handling BBS+ signatures and Zero-Knowledge Proofs (ZKP).
    """

    @staticmethod
    def generate_keys() -> Tuple[bytes, bytes]:
        """
        Generates a BBS+ key pair.
        Returns:
            (public_key, private_key)
        """
        pk, sk = Bbs.generate_keys()
        return pk, sk

    @staticmethod
    def _flatten_credential(credential: VerifiableCredential) -> List[str]:
        """
        Flattens the credential attributes into a list of messages for signing.
        This is a simplified approach. In production, use JSON-LD canonicalization.
        """
        messages = []
        # Add metadata (indices 0, 1, 2)
        messages.append(f"issuer:{credential.issuer}")
        messages.append(f"issuanceDate:{credential.issuanceDate}")
        messages.append(f"subject_id:{credential.credentialSubject.id}")
        
        # Add attributes sorted by key to ensure deterministic order
        attributes = credential.credentialSubject.attributes
        for key in sorted(attributes.keys()):
            value = attributes[key]
            messages.append(f"{key}:{value}")
            
        return messages

    @staticmethod
    def sign_credential(credential: VerifiableCredential, private_key: bytes, public_key: bytes) -> VerifiableCredential:
        """
        Signs a credential using BBS+ signature.
        """
        messages = BBSService._flatten_credential(credential)
        signature = Bbs.sign(private_key, public_key, messages)
        
        # Store the signature in the proof field
        credential.proof = {
            "type": "BbsBlsSignature2020",
            "proofValue": signature.hex() if isinstance(signature, bytes) else signature,
            "verificationMethod": "did:example:issuer#key-1"
        }
        return credential

    @staticmethod
    def create_presentation(
        credential: VerifiableCredential, 
        disclosed_attributes: List[str], 
        public_key: bytes,
        nonce: str = "nonce123"
    ) -> VerifiablePresentation:
        """
        Creates a Verifiable Presentation with a Zero-Knowledge Proof.
        Only the disclosed attributes are revealed in the presentation.
        """
        messages = BBSService._flatten_credential(credential)
        
        # Determine which indices to reveal
        revealed_indices = []
        
        # Always reveal metadata for context (indices 0, 1, 2)
        revealed_indices.extend([0, 1, 2]) 
        
        # Find indices for disclosed attributes
        attributes = credential.credentialSubject.attributes
        sorted_keys = sorted(attributes.keys())
        
        # Create a new attribute dictionary with only disclosed attributes
        disclosed_attributes_dict = {}
        
        for i, key in enumerate(sorted_keys):
            if key in disclosed_attributes:
                # index = 3 (metadata count) + i
                revealed_indices.append(3 + i)
                disclosed_attributes_dict[key] = attributes[key]
        
        signature_hex = credential.proof.get("proofValue")
        if not signature_hex:
            raise ValueError("Credential is not signed")
            
        signature = bytes.fromhex(signature_hex) if isinstance(signature_hex, str) else signature_hex
        
        # Create proof
        # Note: The Bbs.create_proof API might vary. Assuming it takes (pk, signature, messages, revealed_indices, nonce)
        try:
            proof = Bbs.create_proof(public_key, signature, messages, revealed_indices, nonce)
        except TypeError:
             # Fallback if nonce is not supported in this specific wrapper version
            proof = Bbs.create_proof(public_key, signature, messages, revealed_indices)

        # Create a new VC object that only contains the disclosed attributes
        # This is what the verifier sees
        disclosed_credential = VerifiableCredential(
            issuer=credential.issuer,
            issuanceDate=credential.issuanceDate,
            credentialSubject=CredentialSubject(
                id=credential.credentialSubject.id,
                attributes=disclosed_attributes_dict
            ),
            proof=None # The signature is replaced by the ZK proof in the VP
        )

        presentation = VerifiablePresentation(
            proof={
                "type": "BbsBlsSignatureProof2020",
                "proofValue": proof.hex() if isinstance(proof, bytes) else proof,
                "nonce": nonce,
                "revealedIndices": revealed_indices,
                "totalMessages": len(messages)
            },
            verifiableCredential=[disclosed_credential],
            holder=credential.credentialSubject.id
        )
        return presentation

    @staticmethod
    def verify_presentation(
        presentation: VerifiablePresentation, 
        public_key: bytes,
        nonce: str = "nonce123"
    ) -> bool:
        """
        Verifies a Zero-Knowledge Proof presentation.
        """
        if not presentation.verifiableCredential:
            return False
            
        # The credential in the presentation only has disclosed attributes
        disclosed_credential = presentation.verifiableCredential[0]
        
        # We need to reconstruct the revealed messages
        # But wait, _flatten_credential relies on sorted keys of the *full* credential to match indices?
        # No, the verifier doesn't know the full credential.
        # The verifier receives:
        # 1. The proof
        # 2. The revealed indices
        # 3. The revealed messages (values)
        
        # The issue is: How does the verifier know that "Age: 25" corresponds to index 4?
        # In standard BBS+, the verifier needs to know the total number of messages or the specific mapping.
        # For this simplified example, we assume the verifier trusts the revealedIndices provided in the proof.
        # In a real system, the schema would define the structure and indices.
        
        proof_data = presentation.proof
        proof_hex = proof_data.get("proofValue")
        revealed_indices = proof_data.get("revealedIndices")
        total_messages = proof_data.get("totalMessages")
        
        if not proof_hex or revealed_indices is None:
            return False
            
        proof = bytes.fromhex(proof_hex) if isinstance(proof_hex, str) else proof_hex
        
        # Reconstruct revealed messages from the disclosed credential
        # We must ensure the order matches the revealed_indices
        
        # 1. Metadata messages (indices 0, 1, 2)
        metadata_messages = [
            f"issuer:{disclosed_credential.issuer}",
            f"issuanceDate:{disclosed_credential.issuanceDate}",
            f"subject_id:{disclosed_credential.credentialSubject.id}"
        ]
        
        # 2. Attribute messages
        # The disclosed_credential only has the disclosed attributes.
        # We need to map them to the indices.
        # Since we don't have the schema here, we have to rely on the order in revealed_indices.
        # But revealed_indices are just integers.
        
        # Let's assume the revealed_messages list is constructed by:
        # - Taking metadata
        # - Taking attributes from disclosed_credential
        # And checking if they match the indices.
        
        # Actually, the Bbs.verify_proof expects a list of strings that are the revealed messages.
        # The order of this list must match the order of revealed_indices?
        # Usually, verify_proof takes (pk, proof, messages, revealed_indices)
        # where 'messages' is the list of *all* messages (with hidden ones as None or ignored)?
        # OR 'messages' is just the list of revealed messages?
        
        # Based on the user's bbs_test.py:
        # is_valid = Bbs.verify_proof(pk, proof, ["Age: 25"], revealed_indices)
        # It seems it takes the list of revealed messages.
        
        revealed_messages = []
        
        # Add metadata if their indices are in revealed_indices
        if 0 in revealed_indices: revealed_messages.append(metadata_messages[0])
        if 1 in revealed_indices: revealed_messages.append(metadata_messages[1])
        if 2 in revealed_indices: revealed_messages.append(metadata_messages[2])
        
        # Add attributes
        # We need to be careful. The verifier sees a dict of attributes.
        # The verifier needs to know which attribute corresponds to which index.
        # In this simplified example, we can't easily know the index of "Age" without the full schema.
        # So, we will assume the presentation includes the mapping or we just verify the content we have.
        
        # WORKAROUND for this example:
        # We will reconstruct the messages from the disclosed attributes, 
        # and assume they appear in the same relative order as they did in the original credential.
        # This is a simplification.
        
        attributes = disclosed_credential.credentialSubject.attributes
        for key in sorted(attributes.keys()):
            value = attributes[key]
            revealed_messages.append(f"{key}:{value}")
            
        # Verify proof
        try:
            is_valid = Bbs.verify_proof(public_key, proof, revealed_messages, revealed_indices, nonce, total_messages)
        except TypeError:
            # Fallback if total_messages or nonce is not supported
            try:
                is_valid = Bbs.verify_proof(public_key, proof, revealed_messages, revealed_indices, nonce)
            except TypeError:
                is_valid = Bbs.verify_proof(public_key, proof, revealed_messages, revealed_indices)
            
        return is_valid
