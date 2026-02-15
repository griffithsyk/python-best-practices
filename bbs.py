from typing import List, Tuple, Optional, Union
import ursa_bbs_signatures as ursa

class Bbs:
    """
    BBS+ signatures wrapper around ursa-bbs-signatures.
    This provides the API expected by the zkp_demo.py and bbs_service.py.
    """
    
    @staticmethod
    def generate_keys() -> Tuple[bytes, bytes]:
        """
        Generates a BLS12-381 G2 key pair.
        Returns: (public_key, secret_key)
        """
        key_pair = ursa.BlsKeyPair.generate_g2()
        return key_pair.public_key, key_pair.secret_key

    @staticmethod
    def sign(secret_key: bytes, public_key: bytes, messages: List[str]) -> bytes:
        """
        Signs multiple messages using BBS+ signature.
        """
        key_pair = ursa.BlsKeyPair(public_key, secret_key)
        request = ursa.SignRequest(key_pair, messages)
        return ursa.sign(request)

    @staticmethod
    def create_proof(public_key: bytes, signature: bytes, messages: List[str], revealed_indices: List[int], nonce: Optional[Union[str, bytes]] = None) -> bytes:
        """
        Creates a Zero-Knowledge Proof from a BBS+ signature.
        """
        # Convert public key to BbsKey (which includes message count)
        key_pair = ursa.BlsKeyPair(public_key)
        bbs_key = key_pair.get_bbs_key(message_count=len(messages))
        
        # Prepare proof messages (Revealed vs Hidden)
        proof_messages = []
        for i, msg in enumerate(messages):
            if i in revealed_indices:
                proof_messages.append(ursa.ProofMessage(msg, ursa.ProofMessageType.Revealed))
            else:
                proof_messages.append(ursa.ProofMessage(msg, ursa.ProofMessageType.HiddenProofSpecificBlinding))
        
        # Prepare nonce
        nonce_bytes = Bbs._to_bytes(nonce or "default_nonce")
            
        request = ursa.CreateProofRequest(bbs_key, proof_messages, signature, nonce_bytes)
        return ursa.create_proof(request)

    @staticmethod
    def verify_proof(public_key: bytes, proof: bytes, revealed_messages: List[str], revealed_indices: List[int], nonce: Optional[Union[str, bytes]] = None, total_count: Optional[int] = None) -> bool:
        """
        Verifies a BBS+ Zero-Knowledge Proof.
        """
        # We need the original message count to reconstruct the BbsKey generators correctly.
        # If total_count is not provided, we infer it from the revealed_indices.
        message_count = total_count if total_count is not None else (max(revealed_indices) + 1 if revealed_indices else 0)
        
        key_pair = ursa.BlsKeyPair(public_key)
        bbs_key = key_pair.get_bbs_key(message_count=message_count)
        
        nonce_bytes = Bbs._to_bytes(nonce or "default_nonce")
            
        request = ursa.VerifyProofRequest(bbs_key, proof, revealed_messages, nonce_bytes)
        try:
            result = ursa.verify_proof(request)
            return result
        except Exception as e:
            print(f"Bbs.verify_proof error: {e}")
            return False

    @staticmethod
    def _to_bytes(val: Union[str, bytes]) -> bytes:
        if isinstance(val, str):
            return val.encode()
        return val
