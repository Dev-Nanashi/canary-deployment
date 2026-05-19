from flask import Flask, jsonify

app = Flask(__name__)

@app.route('/')
def home():
    return jsonify({"version": "1.0", "status": "stable"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)