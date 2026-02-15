import sys
import os
import anoncreds
# Add the project root to the python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from src.crypto.anoncreds_demo import main as run_anoncreds_demo
from src.schemas.zkp import VerifiableCredential, CredentialSubject
from src.crypto.bbs_service import BBSService

def main():
    print("=== BBS+ Signatures & Zero-Knowledge Proof Demo ===")
    
    # 1. Issuer Setup
    print("\n[Issuer] Generating keys...")
    pk, sk = BBSService.generate_keys()
    print(f"Public Key: {pk.hex()[:20]}...")
    
    # 2. Issue Credential
    print("\n[Issuer] Issuing credential...")
    credential = VerifiableCredential(
        issuer="did:example:issuer",
        issuanceDate="2023-10-27T12:00:00Z",
        credentialSubject=CredentialSubject(
            id="did:example:holder",
            attributes={
                "name": "Alice",
                "age": "25",
                "country": "China",
                "membership": "Gold"
            }
        )
    )
    
    signed_credential = BBSService.sign_credential(credential, sk, pk)
    print("Credential signed successfully.")
    print(f"Signature: {signed_credential.proof['proofValue'][:20]}...")
    
    # 3. Holder creates Presentation (ZKP)
    # Holder wants to prove they are 25 and have Gold membership, but hide name and country.
    print("\n[Holder] Creating presentation (ZKP)...")
    print("Disclosing: age, membership")
    print("Hiding: name, country")
    
    disclosed_attributes = ["age", "membership"]
    nonce = "challenge_123"
    
    presentation = BBSService.create_presentation(
        signed_credential, 
        disclosed_attributes, 
        pk, 
        nonce
    )
    
    print("Presentation created.")
    print(f"Proof: {presentation.proof['proofValue'][:20]}...")
    print(f"Revealed Indices: {presentation.proof['revealedIndices']}")
    print(f"Disclosed Attributes in VP: {presentation.verifiableCredential[0].credentialSubject.attributes}")
    
    # 4. Verifier verifies Presentation
    print("\n[Verifier] Verifying presentation...")
    is_valid = BBSService.verify_presentation(presentation, pk, nonce)
    
    if is_valid:
        print("✅ Verification SUCCESS: The proof is valid and the disclosed attributes are authentic.")
    else:
        print("❌ Verification FAILED.")

    # 5. CASE 2: REAL ZKP - Prove Age >= 18 without revealing exact age
    # -----------------------------------------------------------------
    print("\n" + "="*70)
    print("CASE 2: REAL CRYPTOGRAPHIC RANGE PROOF (using AnonCreds)")
    print("Scenario: Holder proves 'age >= 18' without revealing exact age.")
    print("Requirement: Issuer signs raw age only. Implementation must be REAL.")
    print("="*70)
    
    try:
        run_anoncreds_demo()
    except ImportError:
        print("\n[!] Error: 'anoncreds' library not found.")
        print("Please install it via: pip install anoncreds")
    except Exception as e:
        print(f"\n[!] Error running real range proof demo: {e}")

if __name__ == "__main__":
    try:
        main()
    except ImportError as e:
        print(f"Error: {e}")
        print("Please ensure 'bbs-signatures' is installed and the project structure is correct.")
    except Exception as e:
        print(f"An error occurred: {e}")
