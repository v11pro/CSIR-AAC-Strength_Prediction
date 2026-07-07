let currentMixData = null;

async function predictAAC() {

    const data = {

        Fly_Ash:
        document.getElementById('Fly_Ash').value,

        GGBS_Slag:
        document.getElementById('GGBS_Slag').value,

        Na2SiO3:
        document.getElementById('Na2SiO3').value,

        NaOH:
        document.getElementById('NaOH').value,

        Fine_Agg:
        document.getElementById('Fine_Agg').value,

        Gravel_4_10:
        document.getElementById('Gravel_4_10').value,

        Gravel_10_20:
        document.getElementById('Gravel_10_20').value,

        Water_Solids_Ratio:
        document.getElementById('Water_Solids_Ratio').value,

        Molarity:
        document.getElementById('Molarity').value
    };

    try {

        const response = await fetch('/predict', {

            method: 'POST',

            headers: {
                'Content-Type': 'application/json'
            },

            body: JSON.stringify(data)
        });

        const result = await response.json();

        // Strength Result
        document.getElementById('strengthResult').innerHTML =
            result.strength + " MPa";

        // Density Result
        document.getElementById('densityResult').innerHTML =
            result.density + " kg/m³";

        // Scroll to top
        window.scrollTo({

            top: 0,
            behavior: 'smooth'

        });

        // Check New Mix
        if (result.new_mix) {

            currentMixData = {

                Fly_Ash: parseFloat(data.Fly_Ash),
                GGBS_Slag: parseFloat(data.GGBS_Slag),
                Na2SiO3: parseFloat(data.Na2SiO3),
                NaOH: parseFloat(data.NaOH),
                Fine_Agg: parseFloat(data.Fine_Agg),
                Gravel_4_10: parseFloat(data.Gravel_4_10),
                Gravel_10_20: parseFloat(data.Gravel_10_20),
                Water_Solids_Ratio: parseFloat(data.Water_Solids_Ratio),
                Molarity: parseFloat(data.Molarity),

                Strength: result.strength,
                Density: result.density
            };

            // Show Modal
            document.getElementById('newMixModal').style.display = 'flex';

        } else {

            alert("✓ Existing Mix Found in Dataset");

        }

    }
    catch (error) {

        console.error(error);

        alert("Prediction Failed!");

    }
}

// ======================================
// YES BUTTON
// ======================================

document.addEventListener('DOMContentLoaded', function () {

    const yesBtn = document.getElementById('yesBtn');

    if (yesBtn) {

        yesBtn.addEventListener('click', async function () {

            try {

                const response = await fetch('/save_mix', {

                    method: 'POST',

                    headers: {
                        'Content-Type': 'application/json'
                    },

                    body: JSON.stringify(currentMixData)

                });

                const result = await response.json();

                alert(" New Mix Added Successfully!");

                document.getElementById('newMixModal').style.display = 'none';

            }
            catch (error) {

                console.error(error);

                alert("Failed to Save Mix!");

            }

        });

    }

});

// ======================================
// NO BUTTON
// ======================================

document.addEventListener('DOMContentLoaded', function () {

    const noBtn = document.getElementById('noBtn');

    if (noBtn) {

        noBtn.addEventListener('click', function () {

            document.getElementById('newMixModal').style.display = 'none';

        });

    }

});


