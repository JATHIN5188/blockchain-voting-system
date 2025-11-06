"""
Cryptographic utilities for blockchain voting system
Handles digital signatures and vote verification
"""

from Crypto.PublicKey import RSA
from Crypto.Signature import pkcs1_15
from Crypto.Hash import SHA256
import json
import base64

# Generate RSA key pair for the system
key = RSA.generate(2048)
private_key = key
public_key = key.publickey()


def sign_vote(vote_data):
    """
    Sign vote data using private key
    
    Args:
        vote_data: Dictionary containing voter_id and candidate_id
    
    Returns:
        Base64 encoded signature string
    """
    try:
        # Create a copy without signature field
        vote_copy = {k: v for k, v in vote_data.items() if k != 'signature'}
        
        # Convert vote data to JSON string
        vote_string = json.dumps(vote_copy, sort_keys=True)
        
        # Create hash of the vote
        vote_hash = SHA256.new(vote_string.encode())
        
        # Sign the hash
        signature = pkcs1_15.new(private_key).sign(vote_hash)
        
        # Return base64 encoded signature
        return base64.b64encode(signature).decode('utf-8')
    except Exception as e:
        print(f"Error signing vote: {e}")
        return None


def verify_vote(vote_data, signature):
    """
    Verify vote signature using public key
    
    Args:
        vote_data: Dictionary containing voter_id and candidate_id
        signature: Base64 encoded signature string
    
    Returns:
        Boolean indicating if signature is valid
    """
    try:
        # Create a copy without signature field
        vote_copy = {k: v for k, v in vote_data.items() if k != 'signature'}
        
        # Convert vote data to JSON string
        vote_string = json.dumps(vote_copy, sort_keys=True)
        
        # Create hash of the vote
        vote_hash = SHA256.new(vote_string.encode())
        
        # Decode signature from base64
        signature_bytes = base64.b64decode(signature)
        
        # Verify signature
        pkcs1_15.new(public_key).verify(vote_hash, signature_bytes)
        return True
    except (ValueError, TypeError) as e:
        print(f"Invalid signature: {e}")
        return False


def get_public_key_pem():
    """
    Get public key in PEM format for display
    
    Returns:
        String containing PEM formatted public key
    """
    return public_key.export_key().decode('utf-8')


def hash_block(block_data):
    """
    Create SHA-256 hash of block data
    
    Args:
        block_data: Dictionary or string to hash
    
    Returns:
        Hexadecimal hash string
    """
    if isinstance(block_data, dict):
        block_data = json.dumps(block_data, sort_keys=True)
    
    return SHA256.new(block_data.encode()).hexdigest()