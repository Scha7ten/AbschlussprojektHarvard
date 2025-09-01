import tkinter as tk
from project import Hangman, HangmanApp, start_hangman_game, guess_letter, use_game_hint

# Tests for Hangman class
def test_hangman_initialization():
    hangman = Hangman(language='en', difficulty='medium')
    assert hangman.language == 'en'
    assert hangman.difficulty == 'medium'
    assert hangman.word_to_guess.isupper()
    assert hangman.max_attempts == 10
    assert hangman.attempts_left == 10
    assert hangman.wrong_attempts == 0

def test_load_words():
    hangman = Hangman(language='en')
    words = hangman.load_words()
    assert isinstance(words, list)
    assert len(words) > 0

def test_load_translations():
    translations = Hangman.load_translations()
    assert 'en' in translations
    assert 'de' in translations
    assert translations['en']['welcome'] == 'Welcome to the Hangman game!'

def test_set_attempts():
    hangman_easy = Hangman(difficulty='easy')
    assert hangman_easy.set_attempts() == 15

    hangman_medium = Hangman(difficulty='medium')
    assert hangman_medium.set_attempts() == 10

    hangman_hard = Hangman(difficulty='hard')
    assert hangman_hard.set_attempts() == 5

def test_get_display_word():
    hangman = Hangman()
    hangman.word_to_guess = 'TEST'
    hangman.guessed_letters = {'T', 'E'}
    display_word = hangman.get_display_word()
    assert display_word == 'T E _ T'

def test_guess_correct_letter():
    hangman = Hangman()
    hangman.word_to_guess = 'TEST'
    result = hangman.guess('T')
    assert result == "Correct! The word contains the letter: T"
    assert hangman.wrong_attempts == 0

def test_guess_wrong_letter():
    hangman = Hangman()
    hangman.word_to_guess = 'TEST'
    result = hangman.guess('X')
    assert result == "Wrong! 9 attempts left."
    assert hangman.wrong_attempts == 1

def test_is_game_over():
    hangman = Hangman()
    hangman.word_to_guess = 'TEST'
    hangman.wrong_attempts = 10
    assert hangman.is_game_over() == True

def test_is_word_guessed():
    hangman = Hangman()
    hangman.word_to_guess = 'TEST'
    hangman.guessed_letters = {'T', 'E', 'S'}
    assert hangman.is_word_guessed() == True

def test_calculate_final_points():
    hangman = Hangman(difficulty='easy')
    hangman.wrong_attempts = 5
    hangman.hints_used = 1
    hangman.calculate_final_points()
    assert hangman.points > 0

# Tests for HangmanApp class
def test_initialization():
    root = tk.Tk()
    app = HangmanApp(root)
    assert app.total_games == 0
    assert app.wins == 0
    assert app.losses == 0
    assert app.current_streak == 0
    assert app.longest_streak == 0

def test_language_selection():
    root = tk.Tk()
    app = HangmanApp(root)
    app.create_language_selection()
    assert app.language.get() == ''
    assert app.root.winfo_children()  # Check if widgets are created

def test_set_language():
    root = tk.Tk()
    app = HangmanApp(root)
    app.set_language('en')
    assert app.language.get() == 'en'

def test_create_difficulty_selection():
    root = tk.Tk()
    app = HangmanApp(root)
    app.language.set('en')
    app.create_difficulty_selection()
    assert app.root.winfo_children()  # Check if widgets are created

def test_start_game():
    root = tk.Tk()
    app = HangmanApp(root)
    app.language.set('en')
    app.start_game('medium')
    assert app.difficulty.get() == 'medium'
    assert app.hangman.language == 'en'
    assert app.hangman.difficulty == 'medium'
    assert app.hangman.word_to_guess.isupper()

def test_exit_game():
    root = tk.Tk()
    app = HangmanApp(root)
    app.exit_game()
    assert app.root.quit  # Check if quit is called

# Tests for new functions
def test_start_hangman_game():
    hangman = start_hangman_game('en', 'medium')
    assert hangman.language == 'en'
    assert hangman.difficulty == 'medium'

def test_guess_letter():
    hangman = Hangman(language='en', difficulty='medium')
    hangman.word_to_guess = 'TEST'
    result = guess_letter(hangman, 'T')
    assert 'Correct' in result
    assert 'T' in hangman.guessed_letters

def test_use_game_hint():
    hangman = Hangman(language='en', difficulty='medium')
    hangman.word_to_guess = 'TEST'
    removed_letter = use_game_hint(hangman)
    assert removed_letter not in hangman.word_to_guess
    assert removed_letter in hangman.guessed_letters
