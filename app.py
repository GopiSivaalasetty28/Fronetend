from flask import Flask, render_template, request, jsonify
from atm_dispenser import ATMDispenser

app = Flask(__name__)

# Initialize ATM with default denominations
atm = ATMDispenser({500: 10, 200: 20, 100: 50, 50: 100})

@app.route('/')
def index():
    """Render the main ATM interface."""
    return render_template('index.html', cassette_status=atm.get_cassette_status())

@app.route('/dispense', methods=['POST'])
def dispense():
    """Handle dispense requests."""
    try:
        amount = int(request.form.get('amount', 0))
        result = atm.dispense(amount)
        return jsonify({
            'success': True,
            'notes': result,
            'total_notes': sum(result.values()),
            'cassette_status': atm.get_cassette_status()
        })
    except ValueError as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'cassette_status': atm.get_cassette_status()
        })

@app.route('/reload', methods=['POST'])
def reload():
    """Reload a cassette."""
    try:
        denomination = int(request.form.get('denomination', 0))
        count = int(request.form.get('count', 0))
        atm.reload_cassette(denomination, count)
        return jsonify({
            'success': True,
            'cassette_status': atm.get_cassette_status()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/reset', methods=['POST'])
def reset():
    """Reset ATM to initial state."""
    global atm
    atm = ATMDispenser({500: 10, 200: 20, 100: 50, 50: 100})
    return jsonify({
        'success': True,
        'cassette_status': atm.get_cassette_status()
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
