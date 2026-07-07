from flask import Flask, render_template, request, jsonify
import pandas as pd
import webbrowser
from threading import Timer
from sklearn.svm import SVR
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer

app = Flask(__name__)

# ==========================================
# LOAD DATASET
# ==========================================

df = pd.read_csv("cleaned_concrete_data.csv")

# Remove spaces from column names
df.columns = df.columns.str.strip()

# Convert all columns to numeric
df = df.apply(pd.to_numeric, errors='coerce')

# ==========================================
# HANDLE MISSING VALUES
# ==========================================

# Fill missing values using column mean
imputer = SimpleImputer(strategy='mean')

df[df.columns] = imputer.fit_transform(df)

# ==========================================
# FEATURES & TARGETS
# ==========================================

strength_col = "Strength"
density_col = "Density"

X = df.drop(columns=[strength_col, density_col])

y_strength = df[strength_col]
y_density = df[density_col]

# ==========================================
# SVR MODELS
# ==========================================

strength_model = Pipeline([
    ('scaler', StandardScaler()),
    ('svr', SVR(
        kernel='rbf',
        C=150,
        gamma='scale',
        epsilon=0.1
    ))
])

density_model = Pipeline([
    ('scaler', StandardScaler()),
    ('svr', SVR(
        kernel='rbf',
        C=150,
        gamma='scale',
        epsilon=0.1
    ))
])

# ==========================================
# TRAIN MODELS
# ==========================================

strength_model.fit(X, y_strength)

density_model.fit(X, y_density)

print("SVR Models Trained Successfully")

# ==========================================
# ROUTES
# ==========================================

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/calculation')
def calculation():
    return render_template('calculation.html')

@app.route('/features')
def features():
    return render_template('features.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

# ==========================================
# PREDICTION API
# ==========================================

@app.route('/predict', methods=['POST'])
def predict():

    data = request.json

    input_dict = {

        'Fly_Ash': float(data['Fly_Ash']),
        'GGBS_Slag': float(data['GGBS_Slag']),
        'Na2SiO3': float(data['Na2SiO3']),
        'NaOH': float(data['NaOH']),
        'Fine_Agg': float(data['Fine_Agg']),
        'Gravel_4_10': float(data['Gravel_4_10']),
        'Gravel_10_20': float(data['Gravel_10_20']),
        'Water_Solids_Ratio': float(data['Water_Solids_Ratio']),
        'Molarity': float(data['Molarity'])

    }

    input_data = pd.DataFrame([input_dict])

    strength = strength_model.predict(input_data)[0]

    density = density_model.predict(input_data)[0]

    mix_exists = check_mix_exists(input_dict)

    return jsonify({

        'strength': round(strength, 2),
        'density': round(density, 2),

        'new_mix': not mix_exists

    })

def check_mix_exists(input_dict):

    conditions = (
        (df['Fly_Ash'] == input_dict['Fly_Ash']) &
        (df['GGBS_Slag'] == input_dict['GGBS_Slag']) &
        (df['Na2SiO3'] == input_dict['Na2SiO3']) &
        (df['NaOH'] == input_dict['NaOH']) &
        (df['Fine_Agg'] == input_dict['Fine_Agg']) &
        (df['Gravel_4_10'] == input_dict['Gravel_4_10']) &
        (df['Gravel_10_20'] == input_dict['Gravel_10_20']) &
        (df['Water_Solids_Ratio'] == input_dict['Water_Solids_Ratio']) &
        (df['Molarity'] == input_dict['Molarity'])
    )

    return len(df[conditions]) > 0


@app.route('/alterdata')
def alterdata():

    global df

    table_data = df.to_dict(orient='records')

    columns = df.columns.tolist()

    return render_template(
        'alterdata.html',
        data=table_data,
        columns=columns
    )

@app.route('/delete_row/<int:row_id>', methods=['POST'])
def delete_row(row_id):

    global df

    if row_id >= len(df):

        return jsonify({
            "success": False
        })

    df = df.drop(df.index[row_id])

    df.reset_index(
        drop=True,
        inplace=True
    )

    df.to_csv(
        "cleaned_concrete_data.csv",
        index=False
    )

    return jsonify({
        "success": True
    })

@app.route('/save_mix', methods=['POST'])
def save_mix():

    global df

    data = request.json

    new_row = pd.DataFrame([{

        'Fly_Ash': data['Fly_Ash'],
        'GGBS_Slag': data['GGBS_Slag'],
        'Na2SiO3': data['Na2SiO3'],
        'NaOH': data['NaOH'],
        'Fine_Agg': data['Fine_Agg'],
        'Gravel_4_10': data['Gravel_4_10'],
        'Gravel_10_20': data['Gravel_10_20'],
        'Water_Solids_Ratio': data['Water_Solids_Ratio'],
        'Molarity': data['Molarity'],

        'Strength': data['Strength'],
        'Density': data['Density']

    }])

    df = pd.concat([df, new_row], ignore_index=True)

    df.to_csv(
        "cleaned_concrete_data.csv",
        index=False
    )

    return jsonify({

        'message': 'Mix saved successfully'

    })

    
# ==========================================
# RUN FLASK
# ==========================================


def open_browser():
    webbrowser.open("http://127.0.0.1:5000")

if __name__ == "__main__":
    Timer(1, open_browser).start()
    app.run(debug=True)