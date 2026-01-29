from flask import Flask, render_template

app = Flask(__name__)

count = 0

@app.route('/')
def home():
    return render_template('index.html', count=count)

@app.route("/click", methods=["POST"])
def click():
    global count
    count += 1
    return render_template('index.html', count=count)

if __name__ == '__main__':
    app.run(debug=True)

