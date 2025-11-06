import hashlib
import json
import time
from utils.crypto import sign_vote, verify_vote

class Blockchain:
    def __init__(self):
        self.chain = []
        self.pending_votes = []
        
        # Create genesis block
        self.create_block(proof=1, previous_hash='0')
    
    def create_block(self, proof, previous_hash):
        """Create a new block in the blockchain"""
        block = {
            'index': len(self.chain) + 1,
            'timestamp': time.time(),
            'votes': self.pending_votes,
            'proof': proof,
            'previous_hash': previous_hash,
        }
        
        # Calculate hash for this block
        block['hash'] = self.hash_block(block)
        
        # Clear pending votes
        self.pending_votes = []
        
        # Add block to chain
        self.chain.append(block)
        
        return block
    
    def get_previous_block(self):
        """Get the last block in the chain"""
        return self.chain[-1]
    
    def proof_of_work(self, previous_proof):
        """
        Proof of work algorithm
        Find a number that when hashed with previous proof starts with '0000'
        """
        new_proof = 1
        check_proof = False
        
        while check_proof is False:
            # Hash operation
            hash_operation = hashlib.sha256(
                str(new_proof**2 - previous_proof**2).encode()
            ).hexdigest()
            
            # Check if hash starts with '0000'
            if hash_operation[:4] == '0000':
                check_proof = True
            else:
                new_proof += 1
        
        return new_proof
    
    def hash_block(self, block):
        """Create SHA-256 hash of a block"""
        # Create a copy without the hash field
        block_copy = {k: v for k, v in block.items() if k != 'hash'}
        encoded_block = json.dumps(block_copy, sort_keys=True).encode()
        return hashlib.sha256(encoded_block).hexdigest()
    
    def add_vote(self, voter_id, candidate_id):
        """Add a vote to pending transactions"""
        try:
            vote = {
                'voter_id': voter_id,
                'candidate_id': candidate_id,
                'timestamp': time.time()
            }
            
            # Sign the vote
            signature = sign_vote(vote)
            vote['signature'] = signature
            
            # Add to pending votes
            self.pending_votes.append(vote)
            
            return True
        except Exception as e:
            print(f"Error adding vote: {e}")
            return False
    
    def mine_pending_votes(self):
        """Mine pending votes into a new block"""
        if not self.pending_votes:
            return None
        
        previous_block = self.get_previous_block()
        previous_proof = previous_block['proof']
        
        # Calculate proof of work
        proof = self.proof_of_work(previous_proof)
        previous_hash = previous_block['hash']
        
        # Create new block
        block = self.create_block(proof, previous_hash)
        
        return block
    
    def is_chain_valid(self):
        """Validate the entire blockchain"""
        previous_block = self.chain[0]
        block_index = 1
        
        while block_index < len(self.chain):
            block = self.chain[block_index]
            
            # Check if previous hash matches
            if block['previous_hash'] != previous_block['hash']:
                return False
            
            # Check proof of work
            previous_proof = previous_block['proof']
            current_proof = block['proof']
            hash_operation = hashlib.sha256(
                str(current_proof**2 - previous_proof**2).encode()
            ).hexdigest()
            
            if hash_operation[:4] != '0000':
                return False
            
            # Verify all vote signatures in the block
            for vote in block['votes']:
                vote_data = {
                    'voter_id': vote['voter_id'],
                    'candidate_id': vote['candidate_id'],
                    'timestamp': vote['timestamp']
                }
                if not verify_vote(vote_data, vote['signature']):
                    return False
            
            previous_block = block
            block_index += 1
        
        return True
    
    def get_results(self):
        """Count votes from all mined blocks"""
        results = {}
        
        # Skip genesis block (index 0)
        for block in self.chain[1:]:
            for vote in block['votes']:
                candidate = vote['candidate_id']
                if candidate in results:
                    results[candidate] += 1
                else:
                    results[candidate] = 1
        
        return results