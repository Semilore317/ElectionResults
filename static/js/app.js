document.addEventListener('DOMContentLoaded', () => {

    // --- Logic for Question 1: Chained PU Select ---
    const q1LgaSelect = document.getElementById('q1_lga_select');
    const q1PuSelect = document.getElementById('q1_pu_select');

    if (q1LgaSelect) {
        q1LgaSelect.addEventListener('change', () => {
            const lgaId = q1LgaSelect.value;
            q1PuSelect.innerHTML = '<option value="">-- Select Polling Unit --</option>'; // Clear old options
            q1PuSelect.disabled = true;

            if (lgaId) {
                q1PuSelect.disabled = false;
                q1PuSelect.innerHTML = '<option value="">Loading...</option>';

                fetch(`/api/polling_units/${lgaId}`)
                    .then(response => response.json())
                    .then(data => {
                        q1PuSelect.innerHTML = '<option value="">-- Select Polling Unit --</option>';
                        data.forEach(pu => {
                            const option = document.createElement('option');
                            option.value = pu.polling_unit_uniqueid;
                            option.textContent = pu.polling_unit_name;
                            q1PuSelect.appendChild(option);
                        });
                    })
                    .catch(error => {
                        console.error('Error fetching polling units:', error);
                        q1PuSelect.innerHTML = '<option value="">Error loading</option>';
                    });
            }
        });
    }

    // Logic for Question 3: Chained Ward Select
    const q3LgaSelect = document.getElementById('q3_lga_select');
    const q3WardSelect = document.getElementById('q3_ward_select');

    if (q3LgaSelect) {
        q3LgaSelect.addEventListener('change', () => {
            const lgaId = q3LgaSelect.value;
            q3WardSelect.innerHTML = '<option value="">-- Select Ward --</option>';
            q3WardSelect.disabled = true;

            if (lgaId) {
                q3WardSelect.disabled = false;
                q3WardSelect.innerHTML = '<option value="">Loading...</option>';

                fetch(`/api/wards/${lgaId}`)
                    .then(response => response.json())
                    .then(data => {
                        q3WardSelect.innerHTML = '<option value="">-- Select Ward --</option>';
                        data.forEach(ward => {
                            const option = document.createElement('option');
                            option.value = ward.ward_id;
                            option.textContent = ward.ward_name;
                            q3WardSelect.appendChild(option);
                        });
                    })
                    .catch(error => {
                        console.error('Error fetching wards:', error);
                        q3WardSelect.innerHTML = '<option value="">Error loading</nonvalue=>';
                    });
            }
        });
    }

    // Logic for Question 2: Auto-submit
    const q2LgaSelect = document.getElementById('q2_lga_select');
    if (q2LgaSelect) {
        q2LgaSelect.addEventListener('change', () => {
            q2LgaSelect.form.submit(); // Submit the form when selection changes
        });
    }

});