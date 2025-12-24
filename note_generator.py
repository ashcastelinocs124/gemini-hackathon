import openai
import logging
from typing import List, Dict, Any
import re
from datetime import datetime


class NoteGenerator:
    """Generate comprehensive notes from slide content"""

    def __init__(self, api_key: str = None):
        self.client = openai.OpenAI(api_key=api_key) if api_key else None
        self.logger = logging.getLogger(__name__)

    def generate_comprehensive_notes(
        self, slides: List[Dict[str, Any]], module_title: str = "Educational Module"
    ) -> Dict[str, Any]:
        """Generate comprehensive study notes"""

        if self.client:
            return self._generate_ai_notes(slides, module_title)
        else:
            return self._generate_structured_notes(slides, module_title)

    def _generate_ai_notes(
        self, slides: List[Dict[str, Any]], module_title: str
    ) -> Dict[str, Any]:
        """Generate notes using AI"""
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
                        "content": """You are an expert educational content creator. Generate comprehensive study notes from slide content. 
                        Include:
                        1. Key concepts and definitions
                        2. Important formulas or equations
                        3. Step-by-step explanations
                        4. Examples and applications
                        5. Summary points
                        Format the notes in a clear, organized way suitable for studying.""",
                    },
                    {
                        "role": "user",
                        "content": f"Generate comprehensive study notes for '{module_title}' from these slides:\n\n{all_text}",
                    },
                ],
                max_tokens=2000,
                temperature=0.3,
            )

            ai_notes = response.choices[0].message.content

            return {
                "title": module_title,
                "generated_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "total_slides": len(slides),
                "ai_generated_notes": ai_notes,
                "sections": self._parse_ai_notes_to_sections(ai_notes),
            }

        except Exception as e:
            self.logger.error(f"Error generating AI notes: {str(e)}")
            return self._generate_structured_notes(slides, module_title)

    def _generate_structured_notes(
        self, slides: List[Dict[str, Any]], module_title: str
    ) -> Dict[str, Any]:
        """Generate structured notes without AI"""
        notes = {
            "title": module_title,
            "generated_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "total_slides": len(slides),
            "introduction": self._generate_introduction(slides),
            "key_concepts": self._extract_key_concepts(slides),
            "detailed_content": self._create_detailed_content(slides),
            "summary": self._create_summary(slides),
            "study_tips": self._generate_study_tips(slides),
        }

        return notes

    def _parse_ai_notes_to_sections(self, ai_notes: str) -> Dict[str, str]:
        """Parse AI-generated notes into sections"""
        sections = {}
        current_section = "main_content"
        current_content = []

        lines = ai_notes.split("\n")

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Check if it's a section header
            if line.lower().startswith(
                (
                    "key concepts",
                    "definitions",
                    "formulas",
                    "examples",
                    "summary",
                    "introduction",
                )
            ):
                if current_content:
                    sections[current_section] = "\n".join(current_content)
                current_section = line.lower().replace(":", "").replace(" ", "_")
                current_content = []
            else:
                current_content.append(line)

        # Add the last section
        if current_content:
            sections[current_section] = "\n".join(current_content)

        return sections

    def _generate_introduction(self, slides: List[Dict[str, Any]]) -> str:
        """Generate introduction from first few slides"""
        intro_slides = slides[:3]  # First 3 slides typically contain intro
        intro_content = []

        for slide in intro_slides:
            if slide["text"].strip():
                intro_content.append(self._clean_text(slide["text"]))

        return f"Introduction\n{'=' * 50}\n\n" + "\n\n".join(intro_content)

    def _extract_key_concepts(
        self, slides: List[Dict[str, Any]]
    ) -> List[Dict[str, str]]:
        """Extract key concepts and definitions"""
        concepts = []

        for i, slide in enumerate(slides):
            text = slide["text"]

            # Look for definition patterns
            definition_patterns = [
                r"(\w+)\s*is\s*defined\s*as\s*([^.!?]+)",
                r"(\w+):\s*([^.!?]+)",
                r"definition:\s*([^.!?]+)",
                r"means?\s*([^.!?]+)",
            ]

            for pattern in definition_patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    if len(match.groups()) == 2:
                        concepts.append(
                            {
                                "term": match.group(1).strip(),
                                "definition": match.group(2).strip(),
                                "slide_reference": slide.get(
                                    "page_number", slide.get("slide_number", i + 1)
                                ),
                            }
                        )

        return concepts[:15]  # Limit to top 15 concepts

    def _create_detailed_content(
        self, slides: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Create detailed content organized by topics"""
        content_sections = []

        # Group slides by topic (simple approach - every 3-5 slides)
        group_size = 3
        for i in range(0, len(slides), group_size):
            group_slides = slides[i : i + group_size]
            group_text = "\n".join(
                [slide["text"] for slide in group_slides if slide["text"].strip()]
            )

            if group_text.strip():
                content_sections.append(
                    {
                        "section_title": f"Section {(i // group_size) + 1}",
                        "slide_range": f"{i + 1}-{min(i + group_size, len(slides))}",
                        "content": self._clean_text(group_text),
                        "key_points": self._extract_key_points(group_text),
                    }
                )

        return content_sections

    def _extract_key_points(self, text: str) -> List[str]:
        """Extract key points from text"""
        # Look for bullet points, numbered lists, or short declarative sentences
        key_points = []

        # Split by lines and look for patterns
        lines = text.split("\n")
        for line in lines:
            line = line.strip()

            # Check for bullet points or numbered lists
            if re.match(r"^[•\-\*\d\.]\s+", line):
                key_points.append(line)
            # Check for short, important sentences
            elif len(line) < 100 and any(
                keyword in line.lower()
                for keyword in ["important", "key", "essential", "critical", "must"]
            ):
                key_points.append(line)

        return key_points[:5]  # Limit to 5 key points per section

    def _create_summary(self, slides: List[Dict[str, Any]]) -> str:
        """Create a summary of all content"""
        all_text = " ".join(
            [slide["text"] for slide in slides if slide["text"].strip()]
        )

        # Extract key themes from last few slides (often contain summaries)
        summary_slides = slides[-3:] if len(slides) > 3 else slides
        summary_content = "\n".join(
            [slide["text"] for slide in summary_slides if slide["text"].strip()]
        )

        summary = f"Summary\n{'=' * 50}\n\n"
        summary += f"Total slides processed: {len(slides)}\n\n"

        if summary_content.strip():
            summary += "Key Takeaways:\n" + summary_content
        else:
            summary += "Review all sections for important concepts and definitions."

        return summary

    def _generate_study_tips(self, slides: List[Dict[str, Any]]) -> List[str]:
        """Generate study tips based on content"""
        tips = []
        all_text = " ".join(
            [slide["text"].lower() for slide in slides if slide["text"].strip()]
        )

        # Analyze content type to provide relevant tips
        if "formula" in all_text or "equation" in all_text:
            tips.append("Practice working through formulas and equations step by step")

        if "definition" in all_text:
            tips.append("Create flashcards for key terms and definitions")

        if "example" in all_text:
            tips.append("Review all examples and try to create your own")

        if "step" in all_text or "process" in all_text:
            tips.append("Focus on understanding the sequence of steps in each process")

        # General study tips
        tips.extend(
            [
                "Review the key concepts section daily",
                "Test yourself with practice questions",
                "Explain concepts to someone else to reinforce learning",
            ]
        )

        return tips

    def _clean_text(self, text: str) -> str:
        """Clean and format text"""
        # Remove extra whitespace
        text = re.sub(r"\s+", " ", text)
        # Remove slide numbers
        text = re.sub(r"Slide\s*\d+|Page\s*\d+", "", text, re.IGNORECASE)
        return text.strip()

    def generate_flashcards(self, slides: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Generate flashcards from slide content"""
        flashcards = []

        for slide in slides:
            text = slide["text"]

            # Extract question-answer pairs
            qa_patterns = [
                r"([^.!?]*\?)\s*([^.!?]+)",
                r"What\s+is\s+([^?]+)\?\s*([^.!?]+)",
                r"Why\s+([^?]+)\?\s*([^.!?]+)",
                r"How\s+([^?]+)\?\s*([^.!?]+)",
            ]

            for pattern in qa_patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    question = match.group(1).strip()
                    answer = match.group(2).strip()

                    if question and answer and len(question) > 5 and len(answer) > 5:
                        flashcards.append(
                            {
                                "question": question,
                                "answer": answer,
                                "slide_reference": slide.get(
                                    "page_number", slide.get("slide_number")
                                ),
                            }
                        )

        # Also create concept-definition flashcards
        concepts = self._extract_key_concepts(slides)
        for concept in concepts:
            if concept["definition"] and len(concept["definition"]) > 10:
                flashcards.append(
                    {
                        "question": f"What is {concept['term']}?",
                        "answer": concept["definition"],
                        "slide_reference": concept["slide_reference"],
                    }
                )

        return flashcards[:30]  # Limit to 30 flashcards
