from flask import Flask, render_template, request, jsonify
from blockchain import Blockchain

app = Flask(__name__)

# Initialize blockchain
blockchain = Blockchain()

@app.route('/')
def index():
    """Homepage"""
    return render_template('index.html')

@app.route('/vote', methods=['GET', 'POST'])
def vote():
    """Cast a vote"""
    if request.method == 'GET':
        return render_template('vote.html')
    
    try:
        data = request.get_json()
        voter_id = data.get('voter_id')
        candidate_id = data.get('candidate_id')
        
        if not voter_id or not candidate_id:
            return jsonify({'error': 'voter_id and candidate_id are required'}), 400
        
        # Add vote to blockchain
        result = blockchain.add_vote(voter_id, candidate_id)
        
        if result:
            return jsonify({
                'message': 'Vote submitted successfully!',
                'voter_id': voter_id,
                'candidate_id': candidate_id
            }), 200
        else:
            return jsonify({'error': 'Failed to add vote'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/mine', methods=['GET'])
def mine():
    """Mine pending transactions - HTML page"""
    return render_template('mine.html')

@app.route('/api/mine', methods=['POST'])
def api_mine():
    """API endpoint to mine pending transactions"""
    try:
        block = blockchain.mine_pending_votes()
        
        if block:
            return jsonify({
                'message': 'Block mined successfully!',
                'block': {
                    'index': block['index'],
                    'timestamp': block['timestamp'],
                    'votes': block['votes'],
                    'proof': block['proof'],
                    'hash': block['hash']
                }
            }), 200
        else:
            return jsonify({'message': 'No pending votes to mine'}), 200
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/chain', methods=['GET'])
def chain_page():
    """Blockchain viewer page"""
    return render_template('chain.html')

@app.route('/api/chain', methods=['GET'])
def get_chain():
    """API endpoint to get the entire blockchain"""
    return jsonify({
        'chain': blockchain.chain,
        'length': len(blockchain.chain)
    }), 200

@app.route('/results', methods=['GET'])
def results():
    """Results page"""
    return render_template('results.html')

@app.route('/api/results', methods=['GET'])
def api_results():
    """API endpoint to get voting results"""
    try:
        vote_results = blockchain.get_results()
        total = sum(vote_results.values())
        
        return jsonify({
            'results': vote_results,
            'total_votes': total
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/validate', methods=['GET'])
def validate_page():
    """Validation page"""
    return render_template('validate.html')

@app.route('/api/validate', methods=['GET'])
def api_validate():
    """API endpoint to validate the blockchain"""
    try:
        is_valid = blockchain.is_chain_valid()
        
        return jsonify({
            'valid': is_valid,
            'message': 'Blockchain is valid!' if is_valid else 'Blockchain is invalid!'
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/public_key', methods=['GET'])
def public_key_page():
    """Public key page"""
    return render_template('public_key.html')

@app.route('/api/public_key', methods=['GET'])
def api_public_key():
    """API endpoint to get public key"""
    try:
        from utils.crypto import get_public_key_pem
        key = get_public_key_pem()
        return jsonify({'public_key': key}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)