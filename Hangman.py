from flask import Flask, render_template_string, request, session
import random
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

# Simple word list - 5 words
WORDS = ["python", "computer", "keyboard", "internet", "programming"]

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Hangman Game</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #000000 0%, #1a0000 50%, #000000 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }

        .container {
            background: linear-gradient(135deg, #1a1a1a 0%, #0d0d0d 100%);
            border: 3px solid #ff0000;
            border-radius: 30px;
            padding: 40px;
            max-width: 700px;
            width: 100%;
            box-shadow: 0 0 40px rgba(255, 0, 0, 0.5);
            animation: slideIn 0.5s ease-out;
        }

        @keyframes slideIn {
            from {
                opacity: 0;
                transform: translateY(-50px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        .header {
            text-align: center;
            margin-bottom: 30px;
        }

        .header h1 {
            color: #ff0000;
            font-size: 3em;
            margin-bottom: 10px;
            text-shadow: 0 0 20px rgba(255, 0, 0, 0.8);
        }

        .header p {
            color: #999;
            font-size: 1.1em;
        }

        .hangman-visual {
            text-align: center;
            font-family: 'Courier New', monospace;
            font-size: 1.3em;
            background: rgba(0, 0, 0, 0.5);
            border: 2px solid #ff0000;
            padding: 25px;
            border-radius: 15px;
            margin: 20px 0;
            white-space: pre;
            line-height: 1.4;
            color: #ff0000;
            box-shadow: inset 0 0 20px rgba(255, 0, 0, 0.2);
        }

        .word-display {
            text-align: center;
            font-size: 3em;
            letter-spacing: 20px;
            margin: 30px 0;
            color: #ff0000;
            font-weight: bold;
            text-shadow: 0 0 15px rgba(255, 0, 0, 0.7);
        }

        .info-box {
            display: flex;
            justify-content: space-around;
            margin: 20px 0;
            flex-wrap: wrap;
            gap: 15px;
        }

        .info-item {
            background: linear-gradient(135deg, #ff0000 0%, #990000 100%);
            color: white;
            padding: 15px 25px;
            border-radius: 15px;
            text-align: center;
            flex: 1;
            min-width: 150px;
            box-shadow: 0 0 20px rgba(255, 0, 0, 0.4);
            transition: transform 0.3s;
        }

        .info-item:hover {
            transform: translateY(-5px);
        }

        .info-item i {
            font-size: 1.5em;
            margin-bottom: 5px;
            display: block;
        }

        .keyboard {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(50px, 1fr));
            gap: 10px;
            margin: 30px 0;
        }

        .key {
            background: linear-gradient(135deg, #ff0000 0%, #cc0000 100%);
            color: white;
            border: 2px solid #ff0000;
            padding: 15px;
            border-radius: 10px;
            font-size: 1.2em;
            font-weight: bold;
            cursor: pointer;
            transition: all 0.3s;
            box-shadow: 0 4px 15px rgba(255, 0, 0, 0.3);
        }

        .key:hover:not(:disabled) {
            transform: translateY(-3px);
            box-shadow: 0 6px 25px rgba(255, 0, 0, 0.6);
        }

        .key:disabled {
            background: #333;
            border-color: #555;
            cursor: not-allowed;
            transform: scale(0.95);
            opacity: 0.5;
        }

        .key.correct {
            background: linear-gradient(135deg, #00ff00 0%, #00aa00 100%);
            border-color: #00ff00;
        }

        .key.wrong {
            background: linear-gradient(135deg, #666 0%, #333 100%);
            border-color: #888;
        }

        .message {
            text-align: center;
            font-size: 1.5em;
            margin: 20px 0;
            padding: 20px;
            border-radius: 15px;
            font-weight: bold;
            animation: bounceIn 0.5s;
        }

        @keyframes bounceIn {
            0% { transform: scale(0); }
            50% { transform: scale(1.1); }
            100% { transform: scale(1); }
        }

        .message.win {
            background: linear-gradient(135deg, #00ff00 0%, #00aa00 100%);
            color: white;
            border: 2px solid #00ff00;
        }

        .message.lose {
            background: linear-gradient(135deg, #ff0000 0%, #990000 100%);
            color: white;
            border: 2px solid #ff0000;
        }

        .btn-reset {
            display: block;
            margin: 20px auto;
            padding: 15px 40px;
            font-size: 1.2em;
            background: linear-gradient(135deg, #ff0000 0%, #aa0000 100%);
            color: white;
            border: 2px solid #ff0000;
            border-radius: 50px;
            cursor: pointer;
            transition: all 0.3s;
            box-shadow: 0 0 20px rgba(255, 0, 0, 0.4);
            font-weight: bold;
        }

        .btn-reset:hover {
            transform: translateY(-3px);
            box-shadow: 0 0 40px rgba(255, 0, 0, 0.7);
        }

        .btn-reset i {
            margin-right: 10px;
        }

        @media (max-width: 600px) {
            .word-display {
                font-size: 2em;
                letter-spacing: 10px;
            }
            
            .keyboard {
                grid-template-columns: repeat(auto-fit, minmax(40px, 1fr));
            }
            
            .key {
                padding: 10px;
                font-size: 1em;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1><i class="fas fa-gamepad"></i> HANGMAN</h1>
            <p>Guess the word one letter at a time!</p>
        </div>

        {% if game_over %}
            {% if won %}
                <div class="message win">
                    <i class="fas fa-trophy"></i> Congratulations! You Won!<br>
                    The word was: <strong>{{ word }}</strong>
                </div>
            {% else %}
                <div class="message lose">
                    <i class="fas fa-skull-crossbones"></i> Game Over! You Lost!<br>
                    The word was: <strong>{{ word }}</strong>
                </div>
            {% endif %}
        {% endif %}

        <div class="hangman-visual">{{ hangman_stage }}</div>

        <div class="word-display">{{ word_display }}</div>

        <div class="info-box">
            <div class="info-item">
                <i class="fas fa-heart"></i>
                <div>Lives Left</div>
                <strong>{{ tries }}</strong>
            </div>
            <div class="info-item">
                <i class="fas fa-keyboard"></i>
                <div>Guessed</div>
                <strong>{{ guessed_count }}</strong>
            </div>
        </div>

        {% if not game_over %}
        <div class="keyboard">
            {% for letter in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' %}
            <form method="POST" style="display: inline;">
                <input type="hidden" name="guess" value="{{ letter }}">
                <button type="submit" class="key {% if letter in guessed %}{% if letter in word.upper() %}correct{% else %}wrong{% endif %}{% endif %}" 
                        {% if letter in guessed or game_over %}disabled{% endif %}>
                    {{ letter }}
                </button>
            </form>
            {% endfor %}
        </div>
        {% endif %}

        <form method="POST" action="/reset">
            <button type="submit" class="btn-reset">
                <i class="fas fa-redo"></i> New Game
            </button>
        </form>
    </div>
</body>
</html>
"""

def get_hangman_stage(tries):
    stages = [
        """
   --------
   |      |
   |      O
   |     \\|/
   |      |
   |     / \\
   -
        """,
        """
   --------
   |      |
   |      O
   |     \\|/
   |      |
   |     / 
   -
        """,
        """
   --------
   |      |
   |      O
   |     \\|/
   |      |
   |      
   -
        """,
        """
   --------
   |      |
   |      O
   |     \\|
   |      |
   |     
   -
        """,
        """
   --------
   |      |
   |      O
   |      |
   |      |
   |     
   -
        """,
        """
   --------
   |      |
   |      O
   |      
   |      
   |     
   -
        """,
        """
   --------
   |      |
   |      
   |      
   |      
   |     
   -
        """
    ]
    return stages[tries]

@app.route('/', methods=['GET', 'POST'])
def index():
    if 'word' not in session:
        session['word'] = random.choice(WORDS).upper()
        session['guessed'] = []
        session['tries'] = 6
    
    if request.method == 'POST' and 'guess' in request.form:
        guess = request.form['guess'].upper()
        if guess not in session['guessed']:
            session['guessed'].append(guess)
            if guess not in session['word']:
                session['tries'] -= 1
            session.modified = True
    
    word = session['word']
    guessed = session['guessed']
    tries = session['tries']
    
    word_display = ' '.join([letter if letter in guessed else '_' for letter in word])
    word_letters = set(word)
    guessed_letters = set(guessed)
    
    game_over = tries == 0 or word_letters.issubset(guessed_letters)
    won = word_letters.issubset(guessed_letters) and tries > 0
    
    return render_template_string(
        HTML_TEMPLATE,
        word=word,
        word_display=word_display,
        guessed=guessed,
        tries=tries,
        game_over=game_over,
        won=won,
        hangman_stage=get_hangman_stage(tries),
        guessed_count=len(guessed)
    )

@app.route('/reset', methods=['POST'])
def reset():
    session.clear()
    return index()

if __name__ == '__main__':
    print("\n" + "="*60)
    print("HANGMAN GAME - BLACK & RED THEME".center(60))
    print("="*60)
    print("\nStarting server...")
    print("Open your browser and go to: http://localhost:5000")
    print("Press Ctrl+C to stop the server\n")
    app.run(debug=True, port=5000)