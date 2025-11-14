from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import data_processor as dp
import os

app = Flask(__name__)
# Set a secret key for flash messages
app.config['SECRET_KEY'] = os.environ.get('FLASK_SECRET_KEY', 'a_very_secure_default_key_12345')

# Pre-load static options for forms
ALL_LGAS = dp.get_lga_options()
ALL_PARTIES = dp.ALL_PARTIES


# Main Routes
@app.route('/')
def index():
    return render_template('index.html')


# Question 1 Routes
@app.route('/q1', methods=['GET'])
def question_1():
    results = None
    pu_name = None
    pu_id = request.args.get('pu_id')

    if pu_id:
        results = dp.get_pu_results(pu_id)
        if results:
            pu_name = results[0]['polling_unit_name']

    return render_template('question_1.html', lgas=ALL_LGAS, results=results, pu_name=pu_name)


# Question 2 Routes
@app.route('/q2', methods=['GET'])
def question_2():
    lga_id = request.args.get('lga_id')
    results = None
    lga_name = None

    if lga_id:
        results = dp.get_lga_summed_results(lga_id)
        if results:
            lga_name = results[0]['lga_name']

    return render_template('question_2.html', lgas=ALL_LGAS, results=results, lga_name=lga_name, selected_lga_id=lga_id)


# Question 3 Routes
@app.route('/q3', methods=['GET', 'POST'])
def question_3():
    if request.method == 'POST':
        lga_id = request.form.get('lga_id')
        ward_id = request.form.get('ward_id')
        pu_name = request.form.get('pu_name')

        # --- THIS IS THE FIX (Part 1) ---
        # We get the user's IP address from the request
        user_ip = request.remote_addr

        # Collect all party scores from the form
        scores = {party: request.form.get(f'score_{party}') for party in ALL_PARTIES}

        if not lga_id or not ward_id or not pu_name:
            flash('LGA, Ward, and Polling Unit Name are required.', 'error')
        else:
            # Pass the user_ip to the data processor
            if dp.store_new_pu_result(lga_id, ward_id, pu_name, scores, user_ip):
                flash(f"New Polling Unit '{pu_name}' stored successfully!", 'success')
                return redirect(url_for('question_3'))
            else:
                flash('Error storing new Polling Unit. Check server logs.', 'error')

    return render_template('question_3.html', lgas=ALL_LGAS, parties=ALL_PARTIES)


# --- API Routes (for JavaScript) ---
@app.route('/api/polling_units/<int:lga_id>')
def api_get_polling_units(lga_id):
    """API endpoint for Q1 chained select."""
    polling_units = dp.get_polling_unit_options(lga_id)
    return jsonify(polling_units)


@app.route('/api/wards/<int:lga_id>')
def api_get_wards(lga_id):
    """API endpoint for Q3 chained select."""
    wards = dp.get_ward_options(lga_id)
    return jsonify(wards)


if __name__ == '__main__':
    app.run(debug=True)