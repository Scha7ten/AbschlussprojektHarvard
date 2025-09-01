# Hangman Game
#### Video Demo: [https://www.youtube.com/watch?v=vCey-5EvBr4]
#### Description:
The Hangman Game project is a graphical implementation of the classic word-guessing game, Hangman. This project is developed using Python and Tkinter for the graphical user interface (GUI). The game supports multiple languages and difficulty levels, making it an engaging experience for players of all ages.

### Project Files and Structure:
1. **project.py**: This is the main file containing the core logic and GUI implementation of the Hangman game. It includes two main classes:
    - **Hangman**: This class handles the game logic, including loading words, processing guesses, and tracking the game state.
    - **HangmanApp**: This class manages the GUI, allowing users to interact with the game through buttons and display elements.

2. **Languages**: This directory contains CSV files with words for each supported language. Each file is named according to the language code (e.g., `de.csv` for German, `en.csv` for English) and contains a list of words that can be used in the game. This could be further expanded on, but that would require also changing the code for the buttons displaying language.

3. **test_hangman.py**: This file contains unit tests for the Hangman game. It uses the pytest framework to ensure the game logic works correctly. The tests cover various aspects such as initialization, word loading, guessing logic, and game state management.

### Detailed Description:
The Hangman game starts by displaying a language selection screen. Users can choose from multiple languages including German, French, Italian, Spanish, and English. Once a language is selected, the game moves to the difficulty selection screen, where users can choose between easy, medium, and hard levels. The number of attempts allowed varies based on the difficulty level.

After selecting the language and difficulty, the game displays the main gameplay screen. The word to be guessed is represented by underscores, with each underscore corresponding to a letter in the word. Users guess letters by clicking on the on-screen keyboard. Correct guesses reveal the corresponding letters in the word, while incorrect guesses reduce the number of remaining attempts. The game ends when the player either guesses the word correctly or runs out of attempts. The player earns points for correctly guessed letters and for don't taking hints. Also remaining attempts give point based on difficulty.

### Design Choices:
1. **Language Support**: The game supports multiple languages to make it accessible and enjoyable for a wider audience. This feature required creating separate word lists for each language and ensuring the game logic could handle different character sets. This was one of the more difficult tasks, as I needed a translation software to translate my selection of 600 words. I used https://www.deepl.com/translator for that

2. **Difficulty Levels**: Implementing varying difficulty levels adds a layer of challenge and replayability. The number of attempts is adjusted based on the selected difficulty, providing a more tailored experience for players with different skill levels.  This decision was made, because I wanted the game to be relaxing if chosen or hard and challenging if wanted.

3. **Graphical User Interface (GUI)**: Using Tkinter for the GUI ensures the game is interactive and visually appealing. The GUI includes buttons for each letter, status displays, and messages, enhancing the overall user experience. This decision was made, because I didn't want a game only happening inside of the terminal, but inside of an own window. Reading through the documentation was not as easy as expected and I needed many tries until I had the buttons and text where I wanted them to be.

4. **Separation of Logic and UI**: The project separates game logic (Hangman class) from the UI (HangmanApp class). This separation makes the code more modular, easier to maintain, and testable. The game logic can be tested independently of the GUI.

### Implementation Details:
- **Loading Words**: Words are loaded from CSV files corresponding to the selected language. This approach makes it easy to add new languages or update word lists without changing the core logic.
- **Translations**: A dictionary of translations is used to display messages in the selected language. This dictionary includes translations for all game prompts and messages, ensuring a consistent experience across different languages.
- **Game State Management**: The Hangman class tracks the current state of the game, including the word to guess, guessed letters, remaining attempts, and whether the game is over. This state management is crucial for the game's logic and ensures accurate updates to the UI. The gamestate is afterwards saved into a file to ensure that the results a player achieved are saved between runs. If the data inside of the file are non-sensical, they are all reset to 0.

### Conclusion:
This Hangman Game project demonstrates the integration of game logic with a graphical user interface, providing a fun tool for players. The support for multiple languages and difficulty levels, along with the clear separation of logic and UI, showcases best practices in software development. The accompanying test suite ensures the game functions correctly, making it a robust and reliable application.

Feel free to explore the code, play the game, and enjoy the experience of guessing words in different languages!
