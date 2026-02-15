import json
import anoncreds

def encode(value):
    """
    AnonCreds expects attributes to be encoded as decimal strings.
    For strings, we convert to bytes and then to a large integer.
    For integers, we can just use the value.
    """
    return str(int.from_bytes(str(value).encode(), 'big'))

def main():
    print("=== AnonCreds REAL Zero-Knowledge Range Proof Demo ===", flush=True)
    print("Scenario: Holder proves 'age >= 18' without revealing the actual age.", flush=True)
    print("-" * 60, flush=True)

    # 1. SETUP: Issuer defines the Schema and Credential Definition
    # -----------------------------------------------------------
    issuer_id = "did:example:issuer"
    schema_name = "IdentityCard"
    schema_version = "1.0"
    schema = anoncreds.Schema.create(schema_name, schema_version, issuer_id, ["age"])
    
    schema_id = f"{issuer_id}/schemas/{schema_name}/{schema_version}"
    
    print("[Issuer] Creating Credential Definition (this generates cryptographic keys)...", flush=True)
    # CredentialDefinition.create returns (cred_def, cred_def_private, key_proof)
    cred_def, cred_def_private, key_proof = anoncreds.CredentialDefinition.create(
        schema_id, schema, issuer_id, "tag", "CL"
    )
    cred_def_id = f"{issuer_id}/cred_defs/{schema_name}/tag"
    print(f"[Issuer] Credential Definition created: {cred_def_id}", flush=True)
    
    # 2. ISSUANCE: Issuer signs raw data for a specific Holder
    # --------------------------------------------------------
    # In real world, Holder would provide their Link Secret's blinding factor
    attr_raw_values = {"age": "25"}
    encoded_values = {"age": encode("25")}
    
    print(f"[Issuer] Issuing credential with raw age: {attr_raw_values['age']}", flush=True)
    
    # 2.1 Holder creates a Credential Request
    link_secret = anoncreds.create_link_secret()
    link_secret_id = "default_link_secret"
    
    cred_offer = anoncreds.CredentialOffer.create(schema_id, cred_def_id, key_proof)
    
    cred_request, cred_request_metadata = anoncreds.CredentialRequest.create(
        entropy=anoncreds.generate_nonce(), 
        prover_did=None, 
        cred_def=cred_def, 
        link_secret=link_secret, 
        link_secret_id=link_secret_id, 
        cred_offer=cred_offer
    )
    
    # 2.2 Issuer creates the Credential
    credential = anoncreds.Credential.create(
        cred_def, cred_def_private, cred_offer, cred_request, attr_raw_values, encoded_values, None
    )
    
    # 2.3 Holder processes and stores the Credential
    credential = credential.process(cred_request_metadata, link_secret, cred_def)
    print("[Holder] Credential received and stored securely.", flush=True)
    
    # 3. PROOF GENERATION: Holder proves age >= 18
    # --------------------------------------------
    print("\n[Verifier] Sending Presentation Request: Prove 'age >= 18'", flush=True)
    nonce = anoncreds.generate_nonce()
    pres_req = anoncreds.PresentationRequest.load({
        "nonce": nonce,
        "name": "Age-Verification",
        "version": "1.0",
        "requested_attributes": {},
        "requested_predicates": {
            "p1": {"name": "age", "p_type": ">=", "p_value": 18}
        }
    })
    
    print("[Holder] Generating Zero-Knowledge Range Proof...", flush=True)
    present_creds = anoncreds.PresentCredentials()
    present_creds.add_predicates(credential, "p1")
    
    # Presentation.create generates the actual ZKP
    presentation = anoncreds.Presentation.create(
        pres_req, 
        present_creds, 
        {}, # self_attested_attributes
        link_secret, 
        {schema_id: schema}, 
        {cred_def_id: cred_def}
    )
    
    # 4. VERIFICATION: Verifier checks the proof
    # -----------------------------------------
    print("[Verifier] Verifying the proof...", flush=True)
    is_valid = presentation.verify(
        pres_req, 
        {schema_id: schema}, 
        {cred_def_id: cred_def}
    )
    
    if is_valid:
        print("\n✅ Success! The proof is mathematically valid.", flush=True)
        print("Result: The Holder has proven their age is at least 18.", flush=True)
        
        # Check if age was revealed
        proof_dict = presentation.to_dict()
        revealed = proof_dict.get('requested_proof', {}).get('revealed_attrs', {})
        if not revealed:
            print("Privacy Check: No raw attribute values (like 'age') were disclosed to the Verifier.", flush=True)
    else:
        print("\n❌ Failed! The proof is invalid.", flush=True)

if __name__ == "__main__":
    main()
