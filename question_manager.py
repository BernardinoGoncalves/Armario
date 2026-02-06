import json
import random
import os

class QuestionManager:
    def __init__(self, filepath=None):
        self.filepath = filepath
        self.questions = []
        self.current_index = 0
        if filepath:
            self.load_questions()
        
    def load_questions(self):
        self.load_file(self.filepath)

    def load_file(self, filepath):
        self.filepath = filepath
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                self.questions = json.load(f)
            self.shuffle_questions()
        except FileNotFoundError:
            print(f"Erro: Arquivo {self.filepath} não encontrado.")
            self.questions = []
            
    def shuffle_questions(self):
        random.shuffle(self.questions)
        self.current_index = 0
        
    def get_current_question(self):
        if 0 <= self.current_index < len(self.questions):
            return self.questions[self.current_index]
        return None
    
    def next_question(self):
        self.current_index += 1
        return self.get_current_question()
        
    def check_answer(self, option_index):
        question = self.get_current_question()
        if question:
            return option_index == question['correct_index']
        return False

    def is_finished(self):
        return self.current_index >= len(self.questions)

    def get_total_questions(self):
        return len(self.questions)
