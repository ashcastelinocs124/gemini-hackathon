import openai
import logging
from typing import List, Dict, Any
import re
import random


class QuestionGenerator:
    """Generate practice exam questions from slide content"""

    def __init__(self, api_key: str = None):
        self.client = openai.OpenAI(api_key=api_key) if api_key else None
        self.logger = logging.getLogger(__name__)

    def generate_practice_exam(
        self, slides: List[Dict[str, Any]], num_questions: int = 20
    ) -> Dict[str, Any]:
        """Generate a complete practice exam"""

        if self.client:
            return self._generate_ai_exam(slides, num_questions)
        else:
            return self._generate_structured_exam(slides, num_questions)

    def _generate_ai_exam(
        self, slides: List[Dict[str, Any]], num_questions: int
    ) -> Dict[str, Any]:
        """Generate exam using AI"""
        all_text = "\n\n".join(
            [
                f"Slide {slide.get('page_number', slide.get('slide_number', 'N/A'))}: {slide['text']}"
                for slide in slides
                if slide["text"].strip()
            ]
        )

        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": f"""You are an expert educational assessor. Create {num_questions} practice exam questions from the provided slide content.
                        
                        Include a mix of:
                        - Multiple choice questions (4 options each)
                        - True/False questions  
                        - Short answer questions
                        - Fill-in-the-blank questions
                        
                        Format each question like this:
                        Q1. [Question text]
                        A) Option 1
                        B) Option 2  
                        C) Option 3
                        D) Option 4
                        Correct: [letter]
                        
                        For True/False: T/F [Question text] Correct: [True/False]
                        For Short Answer: SA [Question text] Correct: [answer]
                        For Fill-in-blank: FIB [Sentence with ___] Correct: [missing word]""",
                    },
                    {
                        "role": "user",
                        "content": f"Generate {num_questions} practice questions from this content:\n\n{all_text}",
                    },
                ],
                max_tokens=3000,
                temperature=0.3,
            )

            exam_content = response.choices[0].message.content

            return {
                "title": "Practice Examination",
                "total_questions": num_questions,
                "generated_by": "AI",
                "questions": self._parse_ai_questions(exam_content),
                "raw_content": exam_content,
            }

        except Exception as e:
            self.logger.error(f"Error generating AI exam: {str(e)}")
            return self._generate_structured_exam(slides, num_questions)

    def _parse_ai_questions(self, content: str) -> List[Dict[str, Any]]:
        """Parse AI-generated questions into structured format"""
        questions = []
        lines = content.strip().split("\n")
        current_question = {}

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Check for new question
            if re.match(r"^Q\d+\.", line):
                if current_question:
                    questions.append(current_question)
                current_question = {
                    "question_text": line[3:].strip(),
                    "type": "multiple_choice",
                    "options": [],
                    "correct_answer": None,
                }

            # Check for options
            elif re.match(r"^[A-D]\)", line):
                if current_question:
                    current_question["options"].append(line[3:].strip())

            # Check for correct answer
            elif line.startswith("Correct:"):
                if current_question:
                    current_question["correct_answer"] = line[8:].strip()

            # True/False questions
            elif line.startswith("T/F "):
                questions.append(
                    {
                        "question_text": line[4:].strip(),
                        "type": "true_false",
                        "options": ["True", "False"],
                        "correct_answer": line.split("Correct:")[1].strip()
                        if "Correct:" in line
                        else None,
                    }
                )

            # Short answer questions
            elif line.startswith("SA "):
                questions.append(
                    {
                        "question_text": line[3:].strip(),
                        "type": "short_answer",
                        "options": [],
                        "correct_answer": line.split("Correct:")[1].strip()
                        if "Correct:" in line
                        else None,
                    }
                )

            # Fill in the blank
            elif line.startswith("FIB "):
                questions.append(
                    {
                        "question_text": line[4:].strip(),
                        "type": "fill_in_blank",
                        "options": [],
                        "correct_answer": line.split("Correct:")[1].strip()
                        if "Correct:" in line
                        else None,
                    }
                )

        # Add the last question if exists
        if current_question:
            questions.append(current_question)

        return questions

    def _generate_structured_exam(
        self, slides: List[Dict[str, Any]], num_questions: int
    ) -> Dict[str, Any]:
        """Generate exam without AI using structured approach"""
        questions = []

        # Extract content for question generation
        concepts = self._extract_concepts(slides)
        facts = self._extract_facts(slides)
        processes = self._extract_processes(slides)

        # Generate different types of questions
        questions.extend(
            self._generate_multiple_choice(concepts, facts, num_questions // 2)
        )
        questions.extend(self._generate_true_false(facts, num_questions // 4))
        questions.extend(
            self._generate_short_answer(processes, concepts, num_questions // 4)
        )

        # Shuffle and limit to requested number
        random.shuffle(questions)
        questions = questions[:num_questions]

        return {
            "title": "Practice Examination",
            "total_questions": len(questions),
            "generated_by": "Structured",
            "questions": questions,
        }

    def _extract_concepts(self, slides: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Extract key concepts from slides"""
        concepts = []

        for slide in slides:
            text = slide["text"]

            # Look for definition patterns
            patterns = [
                r"(\w+)\s+is\s+([^.!?]+)",
                r"(\w+):\s+([^.!?]+)",
                r"defined\s+as\s+([^.!?]+)",
            ]

            for pattern in patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    if len(match.groups()) >= 2:
                        concepts.append(
                            {
                                "term": match.group(1).strip(),
                                "definition": match.group(2).strip(),
                            }
                        )

        return concepts[:20]  # Limit to top 20 concepts

    def _extract_facts(self, slides: List[Dict[str, Any]]) -> List[str]:
        """Extract factual statements from slides"""
        facts = []

        for slide in slides:
            text = slide["text"]
            sentences = re.split(r"[.!?]", text)

            for sentence in sentences:
                sentence = sentence.strip()
                # Look for factual statements (numbers, dates, specific claims)
                if (
                    len(sentence) > 10
                    and len(sentence) < 100
                    and any(char.isdigit() for char in sentence)
                    or any(
                        keyword in sentence.lower()
                        for keyword in ["is", "are", "was", "were"]
                    )
                ):
                    facts.append(sentence)

        return facts[:30]  # Limit to 30 facts

    def _extract_processes(self, slides: List[Dict[str, Any]]) -> List[str]:
        """Extract process descriptions from slides"""
        processes = []

        for slide in slides:
            text = slide["text"].lower()

            # Look for process indicators
            if any(
                keyword in text
                for keyword in [
                    "step",
                    "process",
                    "procedure",
                    "first",
                    "then",
                    "next",
                    "finally",
                ]
            ):
                processes.append(slide["text"])

        return processes[:15]  # Limit to 15 processes

    def _generate_multiple_choice(
        self, concepts: List[Dict[str, str]], facts: List[str], count: int
    ) -> List[Dict[str, Any]]:
        """Generate multiple choice questions"""
        questions = []

        # Generate concept-based questions
        for concept in concepts[: count // 2]:
            if len(concept["definition"]) > 20:
                q = {
                    "question_text": f"What is {concept['term']}?",
                    "type": "multiple_choice",
                    "options": [
                        concept["definition"],
                        f"Incorrect definition for {concept['term']}",
                        f"Another incorrect option for {concept['term']}",
                        f"Final incorrect option for {concept['term']}",
                    ],
                    "correct_answer": "A",
                }
                questions.append(q)

        # Generate fact-based questions
        for fact in facts[: count // 2]:
            if len(fact) > 20:
                # Convert to question by removing key information
                question_fact = fact
                for num in re.findall(r"\d+", fact):
                    question_fact = question_fact.replace(num, "___", 1)
                    if "___" in question_fact:
                        break

                q = {
                    "question_text": question_fact,
                    "type": "multiple_choice",
                    "options": [
                        re.search(r"\d+", fact).group()
                        if re.search(r"\d+", fact)
                        else "42",
                        "25",
                        "100",
                        "10",
                    ],
                    "correct_answer": "A",
                }
                questions.append(q)

        return questions

    def _generate_true_false(
        self, facts: List[str], count: int
    ) -> List[Dict[str, Any]]:
        """Generate true/false questions"""
        questions = []

        for fact in facts[:count]:
            if len(fact) > 15:
                # Alternate between true and false
                is_true = len(questions) % 2 == 0
                statement = fact if is_true else self._create_false_statement(fact)

                q = {
                    "question_text": statement,
                    "type": "true_false",
                    "options": ["True", "False"],
                    "correct_answer": "True" if is_true else "False",
                }
                questions.append(q)

        return questions

    def _create_false_statement(self, true_statement: str) -> str:
        """Create a false version of a true statement"""
        # Simple approach: negate or change key elements
        false_statement = true_statement

        # Change numbers
        for num in re.findall(r"\d+", true_statement):
            new_num = str(int(num) + 1)
            false_statement = false_statement.replace(num, new_num, 1)
            break

        # Change qualitative terms
        replacements = [
            ("increases", "decreases"),
            ("important", "unimportant"),
            ("high", "low"),
            ("large", "small"),
            ("always", "never"),
        ]

        for old, new in replacements:
            if old in false_statement.lower():
                false_statement = false_statement.replace(old, new, 1)
                break

        return false_statement

    def _generate_short_answer(
        self, processes: List[str], concepts: List[Dict[str, str]], count: int
    ) -> List[Dict[str, Any]]:
        """Generate short answer questions"""
        questions = []

        # Process questions
        for process in processes[: count // 2]:
            q = {
                "question_text": f"Describe the key steps in: {process[:100]}...",
                "type": "short_answer",
                "options": [],
                "correct_answer": "Refer to the slides for detailed process steps",
            }
            questions.append(q)

        # Concept explanation questions
        for concept in concepts[: count // 2]:
            q = {
                "question_text": f"Explain the importance of {concept['term']} in your own words.",
                "type": "short_answer",
                "options": [],
                "correct_answer": concept["definition"],
            }
            questions.append(q)

        return questions

    def generate_answer_key(self, exam_questions: List[Dict[str, Any]]) -> str:
        """Generate an answer key for the exam"""
        answer_key = "Answer Key\n" + "=" * 50 + "\n\n"

        for i, question in enumerate(exam_questions, 1):
            answer_key += f"Q{i}. {question['correct_answer']}\n"

        return answer_key

    def create_exam_formats(self, exam_data: Dict[str, Any]) -> Dict[str, str]:
        """Create different formats of the exam"""
        questions = exam_data["questions"]

        # Student version (without answers)
        student_exam = f"{exam_data['title']}\n{'=' * 50}\n\n"

        for i, question in enumerate(questions, 1):
            student_exam += f"{i}. {question['question_text']}\n"

            if question["type"] == "multiple_choice":
                for j, option in enumerate(question["options"], 65):  # A, B, C, D
                    student_exam += f"   {chr(j)}) {option}\n"
            elif question["type"] == "true_false":
                student_exam += "   _____ True   _____ False\n"
            elif question["type"] == "short_answer":
                student_exam += "   ________________________________________\n"
            elif question["type"] == "fill_in_blank":
                student_exam += "   ________________________________________\n"

            student_exam += "\n"

        # Answer key
        answer_key = self.generate_answer_key(questions)

        return {
            "student_exam": student_exam,
            "answer_key": answer_key,
            "combined": student_exam + "\n\n" + answer_key,
        }
