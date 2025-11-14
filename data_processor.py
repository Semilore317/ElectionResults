from db_connector import fetch_data_as_df, execute_query
import uuid
from datetime import datetime

# Constants
DELTA_STATE_ID = 25
ALL_PARTIES = ['PDP', 'ACN', 'PPA', 'CDC', 'JP', 'AD', 'LAB', 'ANPP', 'PRP']


# functions for Populating Select Boxes
def get_lga_options(state_id=DELTA_STATE_ID):
    """Fetches LGAs that have polling units in the specified state."""
    query = """
            SELECT DISTINCT l.lga_id, \
                            l.lga_name
            FROM lga AS l
                     JOIN polling_unit AS pu ON l.lga_id = pu.lga_id
            WHERE l.state_id = %s
            ORDER BY l.lga_name; \
            """
    return fetch_data_as_df(query, params=(state_id,)).to_dict('records')


def get_polling_unit_options(lga_id):
    """Fetches PUs for a specific LGA."""

    # --- FIX FOR Q1 DUPLICATES ---
    query = """
            SELECT MIN(uniqueid) AS polling_unit_uniqueid, \
                   polling_unit_name
            FROM polling_unit
            WHERE lga_id = %s
            GROUP BY polling_unit_name
            ORDER BY polling_unit_name; \
            """
    return fetch_data_as_df(query, params=(lga_id,)).to_dict('records')


def get_ward_options(lga_id):
    # fetches Wards for a specific LGA (for Q3).
    query = "SELECT ward_id, ward_name FROM ward WHERE lga_id = %s ORDER BY ward_name;"
    return fetch_data_as_df(query, params=(lga_id,)).to_dict('records')


# Question 1
def get_pu_results(polling_unit_uniqueid):
    """Fetches results for a single polling unit."""
    query = """
            SELECT pu.polling_unit_name, \
                   pur.party_abbreviation, \
                   pur.party_score
            FROM polling_unit AS pu
                     JOIN announced_pu_results AS pur ON pu.uniqueid = pur.polling_unit_uniqueid
            WHERE pu.uniqueid = %s; \
            """
    return fetch_data_as_df(query, params=(polling_unit_uniqueid,)).to_dict('records')


# Question 2 Logic
def get_lga_summed_results(lga_id):
    # find summed PU results for a given LGA.
    query = """
            SELECT l.lga_name, \
                   pur.party_abbreviation, \
                   SUM(pur.party_score) AS total_score
            FROM announced_pu_results AS pur
                     JOIN polling_unit AS pu ON pur.polling_unit_uniqueid = pu.uniqueid
                     JOIN lga AS l ON pu.lga_id = l.lga_id
            WHERE l.lga_id = %s
            GROUP BY l.lga_name, pur.party_abbreviation
            ORDER BY total_score DESC; \
            """
    return fetch_data_as_df(query, params=(lga_id,)).to_dict('records')


# Question 3
def store_new_pu_result(lga_id, ward_id, pu_name, scores_dict):
    """Store a new polling unit and its 9 party scores."""

    # 1. Get the next available polling_unit_id
    try:
        id_query = "SELECT MAX(polling_unit_id) FROM polling_unit;"
        df_id = fetch_data_as_df(id_query)
        next_pu_id = int(df_id.iloc[0, 0]) + 1
    except Exception as e:
        print(f"Error getting next PU ID: {e}")
        return False

    # 2. Get the next available uniqueid
    try:
        uniqueid_query = "SELECT MAX(uniqueid) FROM polling_unit;"
        df_uniqueid = fetch_data_as_df(uniqueid_query)
        next_uniqueid = int(df_uniqueid.iloc[0, 0]) + 1
    except Exception as e:
        print(f"Error getting next uniqueid: {e}")
        return False

    # 3. Create the new Polling Unit
    pu_insert_query = """
                      INSERT INTO polling_unit
                      (polling_unit_id, uniqueid, lga_id, ward_id, polling_unit_name, polling_unit_number, \
                       polling_unit_description)
                      VALUES (%s, %s, %s, %s, %s, 'NEW', 'New PU created via web'); \
                      """
    if not execute_query(pu_insert_query, (next_pu_id, next_uniqueid, lga_id, ward_id, pu_name)):
        return False

        # 4. Insert the party scores

    # --- THIS IS THE FIX FOR Q3 ---
    result_insert_query = """
                          INSERT INTO announced_pu_results
                          (polling_unit_uniqueid, party_abbreviation, party_score, entered_by_user, date_entered)
                          VALUES (%s, %s, %s, %s, %s); \
                          """

    user_creating_entry = "WEB_APP_ADMIN"  # Placeholder for the required field
    time_of_entry = datetime.now()  # The current timestamp

    try:
        for party, score in scores_dict.items():
            score_val = int(score) if score and str(score).isdigit() else 0

            # Add the new values to the parameter list
            if not execute_query(result_insert_query,
                                 (next_uniqueid, party, score_val, user_creating_entry, time_of_entry)):
                raise Exception(f"Failed to insert score for {party}")
    except Exception as e:
        print(f"Error during score insertion: {e}")
        return False

    return True