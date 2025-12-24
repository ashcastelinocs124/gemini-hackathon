import os
import json
from datetime import datetime
from typing import List, Dict, Any
import logging

from slide_processor import SlideProcessor
from content_extractor import ContentExtractor
from note_generator import NoteGenerator
from question_generator import QuestionGenerator


class EducationalModuleGenerator:
    """Main class to generate complete educational modules from slides"""

    def __init__(self, openai_api_key: str = None):
        self.slide_processor = SlideProcessor()
        self.content_extractor = ContentExtractor(openai_api_key)
        self.note_generator = NoteGenerator(openai_api_key)
        self.question_generator = QuestionGenerator(openai_api_key)
        self.logger = logging.getLogger(__name__)

    def generate_module(
        self, file_path: str, module_title: str = None, output_dir: str = "output"
    ) -> Dict[str, Any]:
        """Generate a complete educational module from slides"""

        try:
            # Process the slides
            self.logger.info(f"Processing slides from {file_path}")
            slides = self.slide_processor.process_file(file_path)

            if not slides:
                raise ValueError("No content extracted from slides")

            # Generate module title if not provided
            if not module_title:
                module_title = self._generate_module_title(slides, file_path)

            self.logger.info(f"Generating educational module: {module_title}")

            # Extract content and key information
            key_concepts = self.content_extractor.extract_key_concepts(slides)
            learning_objectives = self.content_extractor.extract_learning_objectives(
                slides
            )
            summary = self.content_extractor.summarize_slide_content(slides)

            # Generate comprehensive notes
            self.logger.info("Generating study notes...")
            notes = self.note_generator.generate_comprehensive_notes(
                slides, module_title
            )
            flashcards = self.note_generator.generate_flashcards(slides)

            # Generate practice exam
            self.logger.info("Generating practice exam...")
            practice_exam = self.question_generator.generate_practice_exam(
                slides, num_questions=20
            )
            exam_formats = self.question_generator.create_exam_formats(practice_exam)

            # Create the complete module
            module = {
                "metadata": {
                    "title": module_title,
                    "source_file": os.path.basename(file_path),
                    "generated_date": datetime.now().isoformat(),
                    "total_slides": len(slides),
                    "content_slides": len([s for s in slides if s["text"].strip()]),
                },
                "content": {
                    "summary": summary,
                    "key_concepts": key_concepts,
                    "learning_objectives": learning_objectives,
                    "raw_slides": slides,
                },
                "materials": {
                    "notes": notes,
                    "flashcards": flashcards,
                    "practice_exam": practice_exam,
                },
                "exam_formats": exam_formats,
            }

            # Save module files
            self._save_module_files(module, output_dir)

            return module

        except Exception as e:
            self.logger.error(f"Error generating module: {str(e)}")
            raise

    def _generate_module_title(
        self, slides: List[Dict[str, Any]], file_path: str
    ) -> str:
        """Generate a title for the module"""
        # Use filename as base
        base_title = os.path.splitext(os.path.basename(file_path))[0]

        # Try to extract title from first few slides
        for slide in slides[:3]:
            text = slide["text"].strip()
            if len(text) < 100 and any(
                keyword in text.lower()
                for keyword in ["course", "module", "topic", "subject"]
            ):
                return text

        return base_title.replace("_", " ").replace("-", " ").title()

    def _save_module_files(self, module: Dict[str, Any], output_dir: str):
        """Save all module files to output directory"""
        os.makedirs(output_dir, exist_ok=True)

        # Save complete module as JSON
        module_file = os.path.join(
            output_dir, f"{module['metadata']['title']}_module.json"
        )
        with open(module_file, "w", encoding="utf-8") as f:
            json.dump(module, f, indent=2, ensure_ascii=False)

        # Save individual components as separate files

        # Study notes
        notes_file = os.path.join(
            output_dir, f"{module['metadata']['title']}_notes.txt"
        )
        self._save_notes_as_text(module["materials"]["notes"], notes_file)

        # Flashcards
        flashcards_file = os.path.join(
            output_dir, f"{module['metadata']['title']}_flashcards.txt"
        )
        self._save_flashcards_as_text(
            module["materials"]["flashcards"], flashcards_file
        )

        # Practice exam (student version)
        exam_file = os.path.join(output_dir, f"{module['metadata']['title']}_exam.txt")
        with open(exam_file, "w", encoding="utf-8") as f:
            f.write(module["exam_formats"]["student_exam"])

        # Answer key
        answer_key_file = os.path.join(
            output_dir, f"{module['metadata']['title']}_answer_key.txt"
        )
        with open(answer_key_file, "w", encoding="utf-8") as f:
            f.write(module["exam_formats"]["answer_key"])

        # Summary report
        summary_file = os.path.join(
            output_dir, f"{module['metadata']['title']}_summary.txt"
        )
        self._save_summary_report(module, summary_file)

        self.logger.info(f"Module files saved to {output_dir}")

    def _save_notes_as_text(self, notes: Dict[str, Any], filename: str):
        """Save notes in readable text format"""
        with open(filename, "w", encoding="utf-8") as f:
            f.write(f"{notes['title']}\n")
            f.write("=" * 60 + "\n\n")
            f.write(f"Generated: {notes['generated_date']}\n")
            f.write(f"Total Slides: {notes['total_slides']}\n\n")

            # AI-generated notes
            if "ai_generated_notes" in notes:
                f.write("STUDY NOTES\n")
                f.write("=" * 40 + "\n\n")
                f.write(notes["ai_generated_notes"])
                f.write("\n\n")

            # Structured notes
            if "introduction" in notes:
                f.write(notes["introduction"])
                f.write("\n\n")

            if "key_concepts" in notes:
                f.write("KEY CONCEPTS\n")
                f.write("=" * 40 + "\n\n")
                for concept in notes["key_concepts"]:
                    f.write(f"• {concept['term']}: {concept['definition']}\n")
                    f.write(f"  (Slide {concept['slide_reference']})\n\n")

            if "detailed_content" in notes:
                f.write("DETAILED CONTENT\n")
                f.write("=" * 40 + "\n\n")
                for section in notes["detailed_content"]:
                    f.write(
                        f"{section['section_title']} (Slides {section['slide_range']})\n"
                    )
                    f.write("-" * 50 + "\n")
                    f.write(f"{section['content']}\n\n")
                    if section["key_points"]:
                        f.write("Key Points:\n")
                        for point in section["key_points"]:
                            f.write(f"• {point}\n")
                        f.write("\n")

            if "summary" in notes:
                f.write(notes["summary"])
                f.write("\n\n")

            if "study_tips" in notes:
                f.write("STUDY TIPS\n")
                f.write("=" * 40 + "\n\n")
                for tip in notes["study_tips"]:
                    f.write(f"• {tip}\n")

    def _save_flashcards_as_text(self, flashcards: List[Dict[str, str]], filename: str):
        """Save flashcards in printable format"""
        with open(filename, "w", encoding="utf-8") as f:
            f.write("FLASHCARDS\n")
            f.write("=" * 60 + "\n\n")

            for i, card in enumerate(flashcards, 1):
                f.write(f"Card {i}\n")
                f.write("-" * 30 + "\n")
                f.write(f"Q: {card['question']}\n")
                f.write(f"A: {card['answer']}\n")
                if card.get("slide_reference"):
                    f.write(f"Reference: Slide {card['slide_reference']}\n")
                f.write("\n" + "=" * 50 + "\n\n")

    def _save_summary_report(self, module: Dict[str, Any], filename: str):
        """Save a summary report of the generated module"""
        with open(filename, "w", encoding="utf-8") as f:
            f.write("EDUCATIONAL MODULE SUMMARY\n")
            f.write("=" * 60 + "\n\n")

            metadata = module["metadata"]
            f.write(f"Module Title: {metadata['title']}\n")
            f.write(f"Source File: {metadata['source_file']}\n")
            f.write(f"Generated: {metadata['generated_date']}\n")
            f.write(f"Total Slides: {metadata['total_slides']}\n")
            f.write(f"Content Slides: {metadata['content_slides']}\n\n")

            f.write("CONTENT OVERVIEW\n")
            f.write("-" * 30 + "\n")
            f.write(module["content"]["summary"])
            f.write("\n\n")

            f.write("LEARNING OBJECTIVES\n")
            f.write("-" * 30 + "\n")
            for obj in module["content"]["learning_objectives"]:
                f.write(f"• {obj}\n")
            f.write("\n")

            f.write("KEY CONCEPTS\n")
            f.write("-" * 30 + "\n")
            for concept in module["content"]["key_concepts"][:10]:
                f.write(f"• {concept}\n")
            f.write("\n")

            f.write("GENERATED MATERIALS\n")
            f.write("-" * 30 + "\n")
            f.write(
                f"• Study Notes: {len(str(module['materials']['notes']))} characters\n"
            )
            f.write(f"• Flashcards: {len(module['materials']['flashcards'])} cards\n")
            f.write(
                f"• Practice Questions: {module['materials']['practice_exam']['total_questions']} questions\n"
            )
            f.write("\n")

            f.write("FILES GENERATED\n")
            f.write("-" * 30 + "\n")
            f.write(f"• Complete Module: {metadata['title']}_module.json\n")
            f.write(f"• Study Notes: {metadata['title']}_notes.txt\n")
            f.write(f"• Flashcards: {metadata['title']}_flashcards.txt\n")
            f.write(f"• Practice Exam: {metadata['title']}_exam.txt\n")
            f.write(f"• Answer Key: {metadata['title']}_answer_key.txt\n")
            f.write(f"• This Summary: {metadata['title']}_summary.txt\n")

    def get_module_preview(self, module: Dict[str, Any]) -> str:
        """Generate a text preview of the module"""
        metadata = module["metadata"]
        content = module["content"]

        preview = f"""
MODULE PREVIEW: {metadata["title"]}
{"=" * 50}

Source: {metadata["source_file"]}
Generated: {metadata["generated_date"]}
Slides: {metadata["content_slides"]} / {metadata["total_slides"]} contain content

LEARNING OBJECTIVES:
{chr(10).join(f"• {obj}" for obj in content["learning_objectives"][:5])}

KEY CONCEPTS:
{", ".join(content["key_concepts"][:8])}

MATERIALS GENERATED:
• Study notes with sections and key points
• {len(module["materials"]["flashcards"])} flashcards for review
• {module["materials"]["practice_exam"]["total_questions"]} practice exam questions
• Multiple exam formats (student version + answer key)

{content["summary"]}
        """.strip()

        return preview
