import re
import random
import nltk
from nltk.tokenize import sent_tokenize

class ContentAnalyzer:
    def __init__(self):
        self.subject_patterns = {
            "mathematics": [
                r'\$[^$]+\$', r'\\\(.*\\\)', r'\\\[.*\\\]',
                r'[a-zA-Z]=[0-9+\-*/^()]+', r'[0-9+\-*/^=()]{5,}',
                r'(sin|cos|tan|log|ln|derivative|integral|limit|sum|prod|theorem|proof|equation)'
            ],
            "computer_science": [
                r'(def|class|function|import|package|public|private|void|int|string|algorithm|program|code)',
                r'[{};]', r'(if|else|for|while|return|python|java|javascript|c\+\+|html|css)',
                r'(function|variable|loop|array|object|class|inheritance|polymorphism)'
            ],
            "science": [
                r'(cell|molecule|atom|energy|force|velocity|acceleration|chemical|biology|physics|chemistry)',
                r'[A-Z][a-z]?[0-9]*',  # Chemical formulas
                r'(experiment|hypothesis|theory|law|scientific method|organism|reaction)'
            ],
            "history": [
                r'(century|war|revolution|empire|king|queen|battle|historical|era|ancient|medieval)',
                r'[0-9]{4}', r'(BC|AD|BCE|CE|dynasty|civilization|archaeology)'
            ],
            "literature": [
                r'(poem|novel|author|character|plot|theme|metaphor|simile|protagonist|antagonist)',
                r'(".*"|\'.*\')',  # Quotations
                r'(chapter|scene|act|stanza|verse|poetry|prose|drama|fiction)'
            ]
        }
    
    def classify_content(self, text):
        """Classify content type and subject area"""
        scores = {subject: 0 for subject in self.subject_patterns.keys()}
        
        for subject, patterns in self.subject_patterns.items():
            for pattern in patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                scores[subject] += len(matches)
        
        # Determine primary subject
        primary_subject = max(scores, key=scores.get)
        
        # If no strong match, classify as general
        if scores[primary_subject] < 3:
            return "general", "text"
        
        # Determine content type based on subject
        if primary_subject == "mathematics":
            content_type = "math"
        elif primary_subject == "computer_science":
            content_type = "code"
        else:
            content_type = "text"
        
        return primary_subject, content_type
    
    def generate_mcqs(self, text, subject, num_questions=5):
        """Generate multiple-choice questions from text content"""
        mcqs = []
        
        # Extract key sentences
        sentences = sent_tokenize(text)
        important_sentences = [s for s in sentences if len(s.split()) > 5][:15]  # More sentences
        
        for sentence in important_sentences[:num_questions]:
            if subject == "mathematics":
                mcq = self.generate_math_mcq(sentence)
            elif subject == "computer_science":
                mcq = self.generate_cs_mcq(sentence)
            elif subject == "science":
                mcq = self.generate_science_mcq(sentence)
            elif subject == "history":
                mcq = self.generate_history_mcq(sentence)
            elif subject == "literature":
                mcq = self.generate_literature_mcq(sentence)
            else:
                mcq = self.generate_general_mcq(sentence, subject)
            
            if mcq:
                mcqs.append(mcq)
        
        return mcqs
    
    def generate_math_mcq(self, sentence):
        """Generate math-specific MCQs with better options"""
        import random
        
        equation_pattern = r'([a-zA-Z])\s*=\s*([0-9+\-*/^()]+)'
        matches = re.findall(equation_pattern, sentence)
        
        if matches:
            variable, expression = matches[0]
            question = f"If {variable} = {expression}, what is the value of {variable}?"
            
            try:
                # Safe evaluation
                answer = eval(expression)
                
                # Generate better distractors
                distractors = [
                    answer + random.randint(1, 10),
                    answer - random.randint(1, 10),
                    answer * 2,
                    answer / 2 if answer != 0 else 1
                ]
                
                # Remove duplicates and ensure 4 options
                options = list(set([answer] + distractors))[:4]
                random.shuffle(options)
                
                return {
                    "question": question,
                    "options": options,
                    "correct_answer": answer,
                    "type": "math_equation"
                }
            except:
                return None
        
        return None
    
    def generate_cs_mcq(self, sentence):
        """Generate computer science MCQs with better options"""
        programming_keywords = {
            "variable": ["stores", "holds", "contains", "value", "assign"],
            "function": ["performs", "returns", "calculates", "method", "call"],
            "loop": ["repeats", "iterates", "multiple times", "foreach", "while"],
            "conditional": ["checks", "condition", "if", "else", "switch"],
            "algorithm": ["solves", "step-by-step", "procedure", "efficient"]
        }
        
        for concept, keywords in programming_keywords.items():
            if any(keyword in sentence.lower() for keyword in keywords):
                question = f"What is the primary purpose of a {concept} in programming?"
                
                options = [
                    f"To {concept} data and values",
                    "To display graphical user interfaces",
                    "To manage database connections",
                    "To style web page elements",
                    "To handle network communications"
                ]
                
                # Take 4 options including the correct one
                correct_option = f"To {concept} data and values"
                other_options = [opt for opt in options if opt != correct_option]
                selected_options = [correct_option] + random.sample(other_options, 3)
                random.shuffle(selected_options)
                
                return {
                    "question": question,
                    "options": selected_options,
                    "correct_answer": correct_option,
                    "type": "cs_concept"
                }
        
        return None
    
    def generate_science_mcq(self, sentence):
        """Generate science MCQs with better options"""
        science_terms = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', sentence)
        
        if science_terms:
            term = random.choice(science_terms)
            question = f"What is the significance of '{term}' in this scientific context?"
            
            options = [
                "It's a fundamental scientific concept or principle",
                "It's an experimental variable or parameter",
                "It's a measurement unit or standard",
                "It's a biological organism or species",
                "It's a chemical compound or element"
            ]
            
            random.shuffle(options)
            
            return {
                "question": question,
                "options": options,
                "correct_answer": "It's a fundamental scientific concept or principle",
                "type": "science_concept"
            }
        
        return None
    
    def generate_history_mcq(self, sentence):
        """Generate history MCQs with better options"""
        historical_terms = re.findall(r'\b([A-Z][a-z]+ [A-Z][a-z]+|[A-Z][a-z]{4,})\b', sentence)
        
        if historical_terms:
            term = random.choice(historical_terms)
            question = f"What is the historical significance of '{term}'?"
            
            options = [
                "It represents an important historical event or period",
                "It's a key historical figure or leader",
                "It's a significant geographical location in history",
                "It's a cultural or social movement",
                "It's an economic system or policy"
            ]
            
            random.shuffle(options)
            
            return {
                "question": question,
                "options": options,
                "correct_answer": "It represents an important historical event or period",
                "type": "history_concept"
            }
        
        return None
    
    def generate_literature_mcq(self, sentence):
        """Generate literature MCQs with better options"""
        literary_terms = re.findall(r'\b([A-Z][a-z]+ [A-Z][a-z]+|[A-Z][a-z]{4,})\b', sentence)
        
        if literary_terms:
            term = random.choice(literary_terms)
            question = f"What is the literary significance of '{term}'?"
            
            options = [
                "It's a key literary work or author",
                "It's an important character in literature",
                "It's a significant literary theme or motif",
                "It's a literary device or technique",
                "It's a historical period in literature"
            ]
            
            random.shuffle(options)
            
            return {
                "question": question,
                "options": options,
                "correct_answer": "It's a key literary work or author",
                "type": "literature_concept"
            }
        
        return None
    
    def generate_general_mcq(self, sentence, subject):
        """Generate general knowledge MCQs with better options"""
        important_words = [word for word in sentence.split() if len(word) > 4 and word.isalpha()]
        
        if important_words:
            term = random.choice(important_words)
            question = f"What is the main concept related to '{term}' in this {subject} context?"
            
            options = [
                "It's a fundamental concept in this field",
                "It's a supporting detail or example",
                "It's a methodological approach",
                "It's a theoretical framework",
                "It's a practical application"
            ]
            
            random.shuffle(options)
            
            return {
                "question": question,
                "options": options,
                "correct_answer": "It's a fundamental concept in this field",
                "type": f"{subject}_concept"
            }
        
        return None