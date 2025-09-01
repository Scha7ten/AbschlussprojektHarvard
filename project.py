import csv
import random
import tkinter as tk
from tkinter import messagebox
import os

class Hangman:
    def __init__(self, language='de', difficulty='medium'):
        self.language = language  # Stores the selected language (default is German)
        self.difficulty = difficulty  # Stores the selected difficulty level (default is medium)
        self.word_list = self.load_words()  # Loads words from a CSV file and stores them in a list
        self.word_to_guess = random.choice(self.word_list).upper()  # Selects a random word from the word list and converts it to uppercase
        self.attempts_left = self.set_attempts()  # Sets the number of attempts based on the difficulty level
        self.max_attempts = self.attempts_left  # Stores the maximum number of attempts (for later use)
        self.guessed_letters = set([c for c in self.word_to_guess if not c.isalpha()])  # Initializes a set for the letters that have been guessed, including space and non-letter characters
        self.wrong_attempts = 0  # Initializes the number of wrong attempts to 0
        self.translations = load_translations()  # Loads translations for the selected language
        self.keyboard_layout = self.get_keyboard_layout()  # Determines the keyboard layout for the selected language
        self.hints_used = 0  # Initializes the number of hints used
        self.max_hints = 3  # Maximum number of hints per game
        self.points = 0  # Initializes the points for the current game

    def load_words(self):
        # Construct the file path dynamically
        file_path = os.path.join(os.path.dirname(__file__), 'Languages', f'{self.language}.csv')
        with open(file_path, mode='r', encoding='utf-8') as file:
            reader = csv.reader(file)
            return [row[0].strip() for row in reader]

    def set_attempts(self):
        # Set the number of attempts based on the difficulty level
        if self.difficulty == 'easy':
            return 15
        elif self.difficulty == 'hard':
            return 5
        return 10

    def get_display_word(self):
        # Get the word to display with guessed letters revealed and retain non-letter characters
        return ' '.join([letter if letter in self.guessed_letters or not letter.isalpha() else '_' for letter in self.word_to_guess])

    def get_keyboard_layout(self):
        # Get the keyboard layout for the selected language, excluding certain characters for German
        layouts = {
            'de': 'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÜß',
            'fr': 'ABCDEFGHIJKLMNOPQRSTUVWXYZÀÂÉÈÊËÎÏÔÙÛÜÇ',
            'it': 'ABCDEFGHIJKLMNOPQRSTUVWXYZÁÀÉÈÍÌÓÒÚÙ',
            'es': 'ABCDEFGHIJKLMNOPQRSTUVWXYZÁÉÍÓÚÜÑ',
            'en': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
        }
        return layouts[self.language]

    def display_status(self):
        # Return the current game status as a string
        display_word = self.get_display_word()
        remaining_attempts = self.attempts_left - self.wrong_attempts
        status_text = f"{self.translations[self.language]['remaining_attempts']}{remaining_attempts}\n{self.translations[self.language]['word']}{display_word}\nPoints: {self.points}"
        return status_text

    def guess(self, letter):
        # Process a guessed letter and return the result message
        letter = letter.upper()
        if letter in self.guessed_letters or letter == ' ':
            return None
        elif letter in self.word_to_guess:
            self.guessed_letters.add(letter)
            self.points += 20 * len(letter)  # Points for guessing a letter correctly
            return f"{self.translations[self.language]['correct']}{letter}"
        else:
            self.wrong_attempts += 1
            return f"{self.translations[self.language]['wrong']}{self.attempts_left - self.wrong_attempts}{self.translations[self.language]['tries_left']}"

    def use_hint(self):
        # Use a hint to remove a letter from the keyboard that is not in the word
        if self.hints_used >= self.max_hints:
            return None
        available_letters = set(self.keyboard_layout) - self.guessed_letters
        non_word_letters = available_letters - set(self.word_to_guess)
        if non_word_letters:
            removed_letter = random.choice(list(non_word_letters))
            self.guessed_letters.add(removed_letter)
            self.hints_used += 1
            return removed_letter
        return None

    def is_game_over(self):
        # Check if the game is over
        return self.wrong_attempts >= self.attempts_left or self.is_word_guessed()

    def is_word_guessed(self):
        # Check if the word has been fully guessed
        return all(letter in self.guessed_letters for letter in self.word_to_guess if letter != ' ')

    def calculate_final_points(self):
        # Calculate the final points based on remaining attempts and hints
        if self.difficulty == 'easy':
            self.points += (self.attempts_left - self.wrong_attempts) * 10
            self.points += (self.max_hints - self.hints_used) * 20
        elif self.difficulty == 'medium':
            self.points += (self.attempts_left - self.wrong_attempts) * 20
            self.points += (self.max_hints - self.hints_used) * 40
        elif self.difficulty == 'hard':
            self.points += (self.attempts_left - self.wrong_attempts) * 30
            self.points += (self.max_hints - self.hints_used) * 60


class HangmanApp:
    def __init__(self, root, reset_results=False):
        # Initialize the main application window and variables
        self.root = root  # Store the main application window
        self.root.title("Hangman Game")  # Set the window title to "Hangman Game"
        self.root.attributes('-fullscreen', True)  # Make the window fullscreen
        self.hangman = None  # Initialize the Hangman game object as None
        self.language = tk.StringVar(value='en')  # Variable to store the selected language, default is 'en'
        self.difficulty = tk.StringVar()  # Variable to store the selected difficulty level
        self.buttons = {}  # Dictionary to store the buttons for letters
        self.total_games = 0  # Counter for the total number of games played
        self.wins = 0  # Counter for the number of games won
        self.losses = 0  # Counter for the number of games lost
        self.current_streak = 0  # Counter for the current win streak
        self.longest_streak = 0  # Counter for the longest win streak
        self.highest_score = 0  # Highest score achieved
        self.hint_label = None  # Label to show remaining hints
        self.hint_button = None  # Reference to the hint button
        self.translations = load_translations()  # Load the translations
        self.results_path = os.path.join(os.path.dirname(__file__), 'results.txt')  # Path to results.txt in the same directory as project.py
        if reset_results:
            self.reset_results()  # Reset results if specified
        else:
            self.load_results()  # Load previous results

    def add_exit_button(self):
        # Create the exit button with text in the selected language
        exit_text = self.translations[self.language.get()].get('exit', 'Exit')
        exit_button = tk.Button(self.root, text=exit_text, command=self.root.quit,
                                bg="red", fg="white", relief="solid", bd=1, padx=20, pady=10, font=("Helvetica", 18))
        exit_button.place(relx=1.0, rely=0, anchor="ne")

    def create_language_selection(self):
        # Create the language selection screen
        languages = {'de': 'Deutsch', 'fr': 'Français', 'it': 'Italiano', 'es': 'Español', 'en': 'English'}  # Dictionary of language codes and names
        clear_screen(self.root)  # Clear the current screen
        self.add_exit_button()  # Add an exit button to the screen
        tk.Label(self.root, text="Sprache/Langue/Lingua/Lengua/Language:", font=("Helvetica", 24)).pack(pady=20)  # Add a label for language selection
        for lang_code, lang_name in languages.items():  # Iterate over the dictionary of languages
            # Create a button for each language and set its command to call the set_language method with the language code
            btn = tk.Button(self.root, text=lang_name, command=lambda lc=lang_code: self.set_language(lc),
                            bg="lightblue", fg="black", relief="solid", bd=1, padx=20, pady=10, font=("Helvetica", 18))
            btn.pack(pady=10, padx=20)  # Pack the button with padding

    def set_language(self, language):
        # Set the selected language and move to difficulty selection
        self.language.set(language)
        self.create_difficulty_selection()

    def create_difficulty_selection(self):
        # Create the difficulty selection screen
        if not self.language.get():  # Check if a language has been selected
            tk.messagebox.showwarning("Warning", "Please select a language!")  # Show a warning if no language is selected
            return  # Exit the method if no language is selected
        clear_screen(self.root)  # Clear the current screen
        self.add_exit_button()  # Add an exit button to the screen
        translations = self.translations  # Load the translations for the game
        # Define the difficulty text in different languages
        difficulty_text = {
            'de': "Wählen Sie die Schwierigkeit:",  # German
            'en': "Choose the difficulty:",  # English
            'es': "Elija la dificultad:",  # Spanish
            'it': "Scegli la difficoltà:",  # Italian
            'fr': "Choisissez la difficulté:"  # French
        }
        # Get the selected language
        selected_language = self.language.get()  # Get the currently selected language
        # Get the difficulty text in the selected language
        text_to_display = difficulty_text.get(selected_language, "Choose the difficulty:")  # Default to English if not found
        difficulties = {
            'easy': translations[selected_language]['easy'],  # Easy difficulty text in selected language
            'medium': translations[selected_language]['medium'],  # Medium difficulty text in selected language
            'hard': translations[selected_language]['hard']  # Hard difficulty text in selected language
        }
        tk.Label(self.root, text=text_to_display, font=("Helvetica", 24)).pack(pady=20)  # Display the difficulty selection prompt
        for diff_code, diff_name in difficulties.items():  # Iterate over the difficulties
            # Create a button for each difficulty and set its command to call start_game with the difficulty code
            btn = tk.Button(self.root, text=diff_name, command=lambda dc=diff_code: self.start_game(dc),
                            bg="lightgreen", fg="black", relief="solid", bd=1, padx=20, pady=10, font=("Helvetica", 18))
            btn.pack(pady=10, padx=20)  # Pack the button with padding
        # Create a 'Back' button to return to the language selection screen
        back_btn = tk.Button(self.root, text="Back", command=self.create_language_selection,
                             bg="green", fg="orange", relief="solid", bd=1, padx=20, pady=10, font=("Helvetica", 18))
        back_btn.pack(pady=20)  # Pack the button with padding

    def start_game(self, difficulty):
        # Start the game with the selected language and difficulty
        self.difficulty.set(difficulty)  # Set the difficulty level
        clear_screen(self.root)  # Clear the current screen
        self.add_exit_button()  # Add an exit button to the screen
        # Initialize the Hangman game with the selected language and difficulty
        self.hangman = Hangman(language=self.language.get(), difficulty=self.difficulty.get())
        # Display a welcome message in the selected language
        tk.Label(self.root, text=self.hangman.translations[self.hangman.language]['welcome'], font=("Helvetica", 24)).pack(pady=20)
        # Display the initial game status
        self.status_label = tk.Label(self.root, text=self.hangman.display_status(), font=("Helvetica", 24))
        self.status_label.pack(pady=20)
        self.create_keyboard()  # Create the on-screen keyboard for guessing letters
        # Create a surrender button with text in the selected language
        surrender_text = self.hangman.translations[self.hangman.language].get('surrender', 'Surrender')
        surrender_btn = tk.Button(self.root, text=surrender_text, command=self.surrender,
                                  bg="black", fg="white", relief="solid", bd=1, padx=20, pady=10, font=("Helvetica", 18))
        surrender_btn.pack(pady=20)  # Pack the button with padding
        # Create a hint button with text in the selected language
        hint_text = self.hangman.translations[self.hangman.language].get('hint', 'Hint')
        self.hint_button = tk.Button(self.root, text=hint_text, command=self.use_hint,
                                     bg="yellow", fg="black", relief="solid", bd=1, padx=20, pady=10, font=("Helvetica", 18))
        self.hint_button.pack(pady=20)  # Pack the button with padding
        # Create a label to show the remaining hints in the selected language
        hint_label_text = f"{self.hangman.translations[self.hangman.language]['rhint']} {self.hangman.max_hints - self.hangman.hints_used}"
        self.hint_label = tk.Label(self.root, text=hint_label_text, font=("Helvetica", 18))
        self.hint_label.pack(pady=5)

    def create_keyboard(self):
        # Create the on-screen keyboard for guessing letters
        frame = tk.Frame(self.root)  # Create a frame to hold the keyboard buttons
        frame.pack(pady=20)  # Add padding around the frame
        # Arrange the letters in rows
        layout = self.hangman.get_keyboard_layout()  # Get the keyboard layout for the selected language
        rows = [layout[i:i + 10] for i in range(0, len(layout), 10)]  # Split the layout into rows of 10 letters each
        for row in rows:  # Iterate over each row of letters
            row_frame = tk.Frame(frame)  # Create a frame for each row
            row_frame.pack()  # Pack the row frame into the main frame
            for letter in row:  # Iterate over each letter in the row
                # Create a button for each letter and set its command to call make_guess with the letter
                btn = tk.Button(row_frame, text=letter, command=lambda l=letter: self.make_guess(l),
                                bg="lightgray", fg="black", relief="solid", bd=1, padx=10, pady=10, font=("Helvetica", 18))
                btn.pack(side=tk.LEFT, padx=5, pady=5)  # Pack the button with padding and place it to the left
                self.buttons[letter] = btn  # Store the button in the dictionary

    def make_guess(self, letter):
        # Process the guessed letter and update the game status
        message = self.hangman.guess(letter)  # Process the guessed letter in the Hangman game
        self.status_label.config(text=self.hangman.display_status())  # Update the status label with the current game status
        if self.hangman.is_game_over():  # Check if the game is over
            self.hangman.calculate_final_points()  # Calculate the final points
            self.update_highest_score()  # Update the highest score if necessary
            self.display_game_result()  # Display the game result if the game is over
        else:
            self.buttons[letter].destroy()  # Remove the button for the guessed letter

    def use_hint(self):
        # Use a hint to remove a non-relevant letter from the keyboard
        removed_letter = self.hangman.use_hint()
        if removed_letter:
            self.buttons[removed_letter].destroy()  # Remove the button for the hinted letter
            del self.buttons[removed_letter]  # Remove the button from the dictionary
        self.status_label.config(text=self.hangman.display_status())  # Update the status label
        hint_label_text = f"{self.hangman.translations[self.hangman.language]['rhint']} {self.hangman.max_hints - self.hangman.hints_used}"
        self.hint_label.config(text=hint_label_text)  # Update the hint label
        if self.hangman.hints_used >= self.hangman.max_hints:
            self.hint_button.destroy()  # Remove the hint button

    def surrender(self):
        # Set the number of failed tries to the maximum for the current difficulty
        self.hangman.wrong_attempts = self.hangman.max_attempts
        self.display_game_result()  # Display the game result

    def update_highest_score(self):
        # Update the highest score if the current game points are higher
        if self.hangman.points > self.highest_score:
            self.highest_score = self.hangman.points
            self.save_results()  # Save results if there is a new highest score

    def display_game_result(self):
        # Display the game result when the game is over
        self.total_games += 1  # Increment the total number of games played
        result_message = ""  # Initialize the result message
        if self.hangman.is_word_guessed():  # Check if the word has been guessed correctly
            self.wins += 1  # Increment the number of wins
            self.current_streak += 1  # Increment the current win streak
            if self.current_streak > self.longest_streak:  # Check if the current streak is the longest
                self.longest_streak = self.current_streak  # Update the longest streak
            # Set the result message to the congratulations message
            result_message = f"{self.hangman.translations[self.hangman.language]['congratulations']}{self.hangman.word_to_guess}"
        else:
            self.losses += 1  # Increment the number of losses
            self.current_streak = 0  # Reset the current streak
            # Set the result message to the lost message
            result_message = f"{self.hangman.translations[self.hangman.language]['lost']}{self.hangman.word_to_guess}"
        clear_screen(self.root)  # Clear the current screen
        self.add_exit_button()  # Add an exit button to the screen
        # Display the result message
        tk.Label(self.root, text=result_message, font=("Helvetica", 24)).pack(pady=20)
        # Display the statistics
        display_statistics(self)
        # Save the results after displaying the game result
        self.save_results()  # Save results after each round
        # Display the play again prompt
        tk.Label(self.root, text=self.hangman.translations[self.hangman.language]['play_again'], font=("Helvetica", 24)).pack(pady=20)
        # Create and display the 'Yes' button for playing again
        tk.Button(self.root, text=self.hangman.translations[self.hangman.language]['yes'], command=self.restart_game,
                  bg="lightgreen", fg="black", relief="solid", bd=1, padx=20, pady=10, font=("Helvetica", 18)).pack(pady=10)
        # Create and display the 'No' button for exiting the game
        tk.Button(self.root, text=self.hangman.translations[self.hangman.language]['no'], command=self.exit_game,
                  bg="lightcoral", fg="black", relief="solid", bd=1, padx=20, pady=10, font=("Helvetica", 18)).pack(pady=10)


    def restart_game(self):
        # Restart the game by going back to language selection
        self.create_language_selection()

    def exit_game(self):
        # Exit the game
        self.root.quit()

    def get_win_percentage(self):
        # Calculate the win percentage
        if self.total_games == 0:
            return 0
        return round((self.wins / self.total_games) * 100, 2)

    def load_results(self):
        # Load results from a file
        try:
            with open(self.results_path, "r") as file:
                data = file.readlines()
                if len(data) >= 6:  # Ensure the file has enough lines
                    self.total_games = int(data[0].strip())
                    self.wins = int(data[1].strip())
                    self.losses = int(data[2].strip())
                    self.longest_streak = int(data[3].strip())
                    self.highest_score = int(data[4].strip())
                    self.current_streak = int(data[5].strip())
                else:
                    self.reset_results()
        except Exception as e:
            print(f"Error loading results: {e}")
            self.reset_results()

    def save_results(self):
        # Save results to a file
        try:
            with open(self.results_path, "w") as file:
                file.write(f"{self.total_games}\n")
                file.write(f"{self.wins}\n")
                file.write(f"{self.losses}\n")
                file.write(f"{self.longest_streak}\n")
                file.write(f"{self.highest_score}\n")
                file.write(f"{self.current_streak}\n")
        except Exception as e:
            print(f"Error saving results: {e}")

    def reset_results(self):
        # Reset results and save to a file
        self.total_games = 0
        self.wins = 0
        self.losses = 0
        self.current_streak = 0
        self.longest_streak = 0
        self.highest_score = 0
        self.save_results()


def load_translations():
    # Return translations dictionary for different languages
    return {
            'de': {
                'welcome': 'Willkommen zum Hangman-Spiel!',
                'remaining_attempts': 'Anzahl verbleibender Fehlversuche: ',
                'word': 'Wort: ',
                'correct': 'Richtig! Das Wort enthält den Buchstaben: ',
                'wrong': 'Falsch! ',
                'tries_left': ' Versuche übrig.',
                'guess_letter': 'Raten Sie einen Buchstaben: ',
                'congratulations': 'Glückwunsch! Sie haben das Wort erraten: ',
                'lost': 'Sie haben verloren! Das Wort war: ',
                'select_language': 'Wählen Sie die Sprache:',
                'select_difficulty': 'Wählen Sie die Schwierigkeit:',
                'play_again': 'Möchten Sie noch eine Runde spielen?',
                'yes': 'Ja',
                'no': 'Nein',
                'statistics': 'Statistiken',
                'total_games': 'Gesamtspiele: ',
                'wins': 'Gewonnen: ',
                'losses': 'Verloren: ',
                'win_percentage': 'Gewinnprozentsatz: ',
                'current_streak': 'Aktuelle Serie: ',
                'longest_streak': 'Längste Serie: ',
                'easy': 'Einfach',
                'medium': 'Mittel',
                'hard': 'Schwer',
                'surrender': 'Aufgeben',
                'rhint': 'Verbleibende Hinweise:',
                'hint': 'Hinweis',
                'exit': 'Beenden',
                'highest_score': 'Höchste Punktzahl: ',
                'current_game_points': 'Aktuelle Spielpunkte: '
            },
            'fr': {
                'welcome': 'Bienvenue au jeu du pendu!',
                'remaining_attempts': 'Nombre de tentatives restantes: ',
                'word': 'Mot: ',
                'correct': 'Correct! Le mot contient la lettre: ',
                'wrong': 'Faux! ',
                'tries_left': ' essais restants.',
                'guess_letter': 'Devinez une lettre: ',
                'congratulations': 'Félicitations! Vous avez deviné le mot: ',
                'lost': 'Vous avez perdu! Le mot était: ',
                'select_language': 'Choisissez la langue:',
                'select_difficulty': 'Choisissez la difficulté:',
                'play_again': 'Voulez-vous jouer une autre partie?',
                'yes': 'Oui',
                'no': 'Non',
                'statistics': 'Statistiques',
                'total_games': 'Total des jeux: ',
                'wins': 'Gagné: ',
                'losses': 'Perdu: ',
                'win_percentage': 'Pourcentage de victoires: ',
                'current_streak': 'Série actuelle: ',
                'longest_streak': 'La plus longue série: ',
                'easy': 'Facile',
                'medium': 'Moyen',
                'hard': 'Difficile',
                'surrender': 'Abandonner',
                'rhint': 'Conseils restants: ',
                'hint': 'Conseil',
                'exit': 'Sortie',
                'highest_score': 'Meilleur score: ',
                'current_game_points': 'Points de jeu actuels: '
            },
            'it': {
                'welcome': 'Benvenuti al gioco dell\'impiccato!',
                'remaining_attempts': 'Numero di tentativi rimanenti: ',
                'word': 'Parola: ',
                'correct': 'Corretto! La parola contiene la lettera: ',
                'wrong': 'Sbagliato! ',
                'tries_left': ' tentativi rimasti.',
                'guess_letter': 'Indovina una lettera: ',
                'congratulations': 'Congratulazioni! Hai indovinato la parola: ',
                'lost': 'Hai perso! La parola era: ',
                'select_language': 'Scegli la lingua:',
                'select_difficulty': 'Scegli la difficoltà:',
                'play_again': 'Vuoi giocare un\'altra partita?',
                'yes': 'Sì',
                'no': 'No',
                'statistics': 'Statistiche',
                'total_games': 'Giochi totali: ',
                'wins': 'Vinto: ',
                'losses': 'Perso: ',
                'win_percentage': 'Percentuale di vittorie: ',
                'current_streak': 'Serie attuale: ',
                'longest_streak': 'Serie più lunga: ',
                'easy': 'Facile',
                'medium': 'Medio',
                'hard': 'Difficile',
                'surrender': 'Renditi',
                'rhint': 'Suggerimenti rimanenti: ',
                'hint': 'Suggerimento',
                'exit': 'Esci',
                'highest_score': 'Punteggio più alto: ',
                'current_game_points': 'Punti di gioco attuali: '
            },
            'es': {
                'welcome': '¡Bienvenido al juego del ahorcado!',
                'remaining_attempts': 'Número de intentos restantes: ',
                'word': 'Palabra: ',
                'correct': '¡Correcto! La palabra contiene la letra: ',
                'wrong': '¡Incorrecto! ',
                'tries_left': ' intentos restantes.',
                'guess_letter': 'Adivina una letra: ',
                'congratulations': '¡Felicidades! Has adivinado la palabra: ',
                'lost': '¡Has perdido! La palabra era: ',
                'select_language': 'Elija el idioma:',
                'select_difficulty': 'Elija la dificultad:',
                'play_again': '¿Quieres jugar otra partida?',
                'yes': 'Sí',
                'no': 'No',
                'statistics': 'Estadísticas',
                'total_games': 'Juegos totales: ',
                'wins': 'Ganado: ',
                'losses': 'Perdido: ',
                'win_percentage': 'Porcentaje de victorias: ',
                'current_streak': 'Racha actual: ',
                'longest_streak': 'Racha más larga: ',
                'easy': 'Fácil',
                'medium': 'Medio',
                'hard': 'Difícil',
                'surrender': 'Rendirse',
                'rhint': 'Pistas restantes:',
                'hint': 'Pista',
                'exit': 'Salir',
                'highest_score': 'Puntuación más alta: ',
                'current_game_points': 'Puntos del juego actual: '
            },
            'en': {
                'welcome': 'Welcome to the Hangman game!',
                'remaining_attempts': 'Number of attempts remaining: ',
                'word': 'Word: ',
                'correct': 'Correct! The word contains the letter: ',
                'wrong': 'Wrong! ',
                'tries_left': ' attempts left.',
                'guess_letter': 'Guess a letter: ',
                'congratulations': 'Congratulations! You guessed the word: ',
                'lost': 'You lost! The word was: ',
                'select_language': 'Choose the language:',
                'select_difficulty': 'Choose the difficulty:',
                'play_again': 'Do you want to play another round?',
                'yes': 'Yes',
                'no': 'No',
                'statistics': 'Statistics',
                'total_games': 'Total games: ',
                'wins': 'Wins: ',
                'losses': 'Losses: ',
                'win_percentage': 'Win percentage: ',
                'current_streak': 'Current streak: ',
                'longest_streak': 'Longest streak: ',
                'easy': 'Easy',
                'medium': 'Medium',
                'hard': 'Hard',
                'surrender': 'Surrender',
                'rhint': 'Remaining hints:',
                'hint': 'Hint',
                'exit': 'Exit',
                'highest_score': 'Highest Score: ',
                'current_game_points': 'Current Game Points: '
            }
        }

def clear_screen(root):
    # Clear all widgets from the screen
    for widget in root.winfo_children():
        widget.destroy()

def display_statistics(app):
    # Display the statistics on the screen
    translations = load_translations()
    translation = translations[app.language.get()]
    tk.Label(app.root, text=translation['statistics'], font=("Helvetica", 24)).pack(pady=10)
    stats = [
        f"{translation['total_games']}{app.total_games}",  # Total games played
        f"{translation['wins']}{app.wins}",  # Total wins
        f"{translation['losses']}{app.losses}",  # Total losses
        f"{translation['win_percentage']}{app.get_win_percentage()}%",  # Win percentage
        f"{translation['current_streak']}{app.current_streak}",  # Current win streak
        f"{translation['longest_streak']}{app.longest_streak}",  # Longest win streak
        f"{translation['highest_score']}{app.highest_score}",  # Highest score achieved
        f"{translation['current_game_points']}{app.hangman.points}"  # Points of the current game
    ]
    for stat in stats:  # Iterate over the statistics
        tk.Label(app.root, text=stat, font=("Helvetica", 18)).pack(pady=5)  # Display each statistic


def main():
    # Main function to start the application
    root = tk.Tk()
    app = HangmanApp(root)
    app.create_language_selection()
    root.mainloop()


if __name__ == "__main__":
    main()
