from flask import Blueprint, render_template, request, flash, redirect, url_for

def init_routes(app):
    @app.route('/')
    def index():
        cur = app.get_db().cursor(dictionary=True)
        cur.execute("SELECT uniqueid, polling_unit_name FROM polling_unit ORDER BY polling_unit_name")
        units = cur.fetchall()
        cur.close()
        return render_template('index.html', units=units)

    @app.route('/polling_unit/<int:unit_id>')
    def polling_unit(unit_id):
        cur = app.get_db().cursor(dictionary=True)
        cur.execute("""
            SELECT * FROM announced_pu_results
            WHERE polling_unit_uniqueid = %s
        """, (unit_id,))
        results = cur.fetchall()
        cur.close()
        return render_template('polling_unit.html', results=results, unit_id=unit_id)

    @app.route('/lga_total/<int:lga_id>')
    def lga_total(lga_id):
        cur = app.get_db().cursor(dictionary=True)
        cur.execute("""
            SELECT party_abbreviation, SUM(party_score) AS total
            FROM announced_pu_results
            WHERE polling_unit_uniqueid IN (
                SELECT uniqueid FROM polling_unit WHERE lga_id = %s
            )
            GROUP BY party_abbreviation
            ORDER BY total DESC
        """, (lga_id,))
        totals = cur.fetchall()
        cur.close()
        return render_template('lga_total.html', totals=totals, lga_id=lga_id)

    @app.route('/store_results', methods=['GET', 'POST'])
    def store_results():
        if request.method == 'POST':
            # Example: store a new result (adjust columns to your schema)
            try:
                polling_unit = request.form['polling_unit']
                party = request.form['party']
                score = int(request.form['score'])
                entered_by = request.form['entered_by']

                cur = app.get_db().cursor()
                cur.execute("""
                    INSERT INTO announced_pu_results
                    (polling_unit_uniqueid, party_abbreviation, party_score, entered_by_user, date_entered)
                    VALUES (%s, %s, %s, %s, NOW())
                """, (polling_unit, party, score, entered_by))
                cur.close()
                flash('Result saved!', 'success')
                return redirect(url_for('store_results'))
            except Exception as e:
                flash(f'Error: {e}', 'danger')

        # GET – show the form
        cur = app.get_db().cursor(dictionary=True)
        cur.execute("SELECT uniqueid, polling_unit_name FROM polling_unit ORDER BY polling_unit_name")
        units = cur.fetchall()
        cur.close()
        return render_template('store_results.html', units=units)