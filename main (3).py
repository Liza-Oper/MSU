from flask import Flask, render_template, request, jsonify
import math

app = Flask(__name__)

def convert_temperature(value, from_unit, to_unit):
    if from_unit == to_unit:
        return value
    if from_unit == 'C' and to_unit == 'F':
        return value * 9/5 + 32
    elif from_unit == 'F' and to_unit == 'C':
        return (value - 32) * 5/9
    elif from_unit == 'C' and to_unit == 'K':
        return value + 273.15
    elif from_unit == 'K' and to_unit == 'C':
        return value - 273.15
    elif from_unit == 'F' and to_unit == 'K':
        return (value - 32) * 5/9 + 273.15
    elif from_unit == 'K' and to_unit == 'F':
        return (value - 273.15) * 9/5 + 32
    else:
        raise ValueError("Invalid temperature conversion")

def get_conversion_factor(unit):
    length_units = {
        'mm':0.001, 'cm':0.01, 'm':1, 'km':1000,
        'inch':0.0254, 'foot':0.3048, 'yard':0.9144, 'mile':1609.34,
        'nmi':1852  # морская миля
    }
    area_units = {
        'mm2':1e-6, 'cm2':1e-4, 'm2':1,
        'inch2':0.00064516, 'foot2':0.092903, 'yard2':0.836127,
        'acre':4046.8564224, 'are':100, 'hectare':10000
    }
    mass_units = {
        'mg':1e-6, 'g':0.001, 'kg':1, 'ton':1000,
        'long_ton':1016.0469088, 'short_ton':907.18474,
        'lb':0.453592, 'oz':0.0283495
    }
    volume_units = {
        'ml':0.001, 'l':1, 'm3':1000,
        'in3':0.0163871, 'ft3':28.3168, 'gal':3.78541
    }
    data_units = {
        'bit':1, 'byte':8,
        'kb':8e3, 'kib':8*1024,
        'mb':8e6, 'mib':8*1024**2,
        'gb':8e9, 'gib':8*1024**3,
        'tb':8e12, 'tib':8*1024**4
    }
    time_units = {
        'ms':0.001, 's':1, 'min':60, 'h':3600,
        'day':86400, 'week':604800
    }
    speed_units = {
        'm/s':1, 'm/h':1/3600,
        'km/h':1000/3600, 'km/s':1000,
        'inch/s':0.0254, 'inch/h':0.0254/3600,
        'ft/s':0.3048, 'ft/h':0.3048/3600,
        'mile/s':1609.34, 'mile/h':1609.34/3600,
        'knot':1852/3600
    }

    all_units = {}
    all_units.update(length_units)
    all_units.update(area_units)
    all_units.update(mass_units)
    all_units.update(volume_units)
    all_units.update(data_units)
    all_units.update(time_units)
    all_units.update(speed_units)
    return all_units.get(unit)


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/calculate', methods=['POST'])
def calculate():
    data = request.get_json()
    expr = data.get("expression")
    try:
        result = eval(expr, {"__builtins__": {}}, {
            "abs": abs, "round": round, "pow": pow,
            "sin": math.sin, "cos": math.cos, "tan": math.tan,
            "asin": math.asin, "acos": math.acos, "atan": math.atan,
            "log": math.log, "sqrt": math.sqrt, "pi": math.pi, "e": math.e
        })
        return jsonify({"result": result})
    except Exception as e:
        return jsonify({"error": str(e)}), 400

def calculate_tip(amount, percent):
    return amount * (percent / 100.0)

@app.route('/tip', methods=['POST'])
def tip():
    data = request.get_json()
    try:
        amt = float(data['amount'])
        pct = float(data['percent'])
        tip = calculate_tip(amt, pct)
        return jsonify({'tip': round(tip, 2)})
    except Exception as e:
        return jsonify({'error': str(e)}), 400
@app.route('/convert', methods=['POST'])
def convert():
    data = request.get_json()
    try:
        value = float(data['value'])
        from_unit = data['from']
        to_unit = data['to']

        if from_unit in ['C', 'F', 'K'] and to_unit in ['C', 'F', 'K']:
            result = convert_temperature(value, from_unit, to_unit)
        else:
            from_factor = get_conversion_factor(from_unit)
            to_factor = get_conversion_factor(to_unit)
            if from_factor is None or to_factor is None:
                raise ValueError("Unsupported conversion units")
            base_value = value * from_factor
            result = base_value / to_factor

        return jsonify({"converted": round(result, 6)})
    except Exception as e:
        return jsonify({"error": str(e)}), 400
@app.route('/converter')
def converter_view():
    return render_template('converter.html')
# @app.route('/converter')
# def converter_page():
#     return render_template('converter.html')

@app.route('/basecalc')
def basecalc_view():
    return render_template('basecalc.html')
if __name__ == '__main__':
    app.run(debug=True)
