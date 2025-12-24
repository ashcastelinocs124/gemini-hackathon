# Educational Module Creator

A Python tool that transforms slide presentations (PDF/PPTX) into comprehensive educational modules with study notes, practice exams, flashcards, and learning materials.

## Features

- **Slide Processing**: Extract content from PDF and PowerPoint presentations
- **AI-Powered Content Generation**: Use OpenAI API for enhanced content creation
- **Study Notes**: Generate comprehensive, structured notes with key concepts
- **Practice Exams**: Create multiple choice, true/false, and short answer questions
- **Flashcards**: Auto-generate question-answer flashcard sets
- **Multiple Output Formats**: Save materials in various text formats
- **Content Analysis**: Extract learning objectives and key concepts automatically

## Installation

1. Clone or download this project
2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Command Line Interface

```bash
# Basic usage
python main.py presentation.pdf

# With custom title and output directory
python main.py lecture.pptx --title "Biology 101" --output ./materials

# With OpenAI API for enhanced content
python main.py slides.pdf --api-key YOUR_API_KEY --verbose

# Preview only (don't save files)
python main.py presentation.pdf --preview-only
```

### Interactive Mode

Run without arguments for interactive mode:
```bash
python main.py
```

### Environment Variables

Set your OpenAI API key as an environment variable:
```bash
export OPENAI_API_KEY="your-api-key-here"
```

## Generated Files

For each input presentation, the tool creates:

- `*_module.json` - Complete module data in JSON format
- `*_notes.txt` - Comprehensive study notes
- `*_flashcards.txt` - Printable flashcard set
- `*_exam.txt` - Practice exam (student version)
- `*_answer_key.txt` - Complete answer key
- `*_summary.txt` - Module summary and statistics

## API Key Setup

The tool works in two modes:

1. **Basic Mode** (no API key required): Uses rule-based content generation
2. **AI Enhanced Mode** (OpenAI API key): Provides higher quality, more sophisticated content

Get your API key from [OpenAI Platform](https://platform.openai.com/)

## Requirements

- Python 3.7+
- PyMuPDF (for PDF processing)
- python-pptx (for PowerPoint processing)
- OpenAI Python library (optional, for AI features)
- scikit-learn (for content analysis)

## Example Output

```
MODULE GENERATED: Introduction to Biology
════════════════════════════════════════════════════════════════

📊 Statistics:
   • Source: intro_bio.pdf
   • Content Slides: 24/30
   • Generated: 2024-01-15T10:30:00

🎯 Learning Objectives (3):
   1. Understand the basic principles of cellular biology...
   2. Identify the main components of plant and animal cells...
   3. Explain the process of photosynthesis...

💡 Key Concepts (Top 5):
   1. cell structure
   2. photosynthesis
   3. cellular respiration
   4. dna replication
   5. mitosis

📚 Materials Created:
   • Study Notes: Comprehensive notes with sections
   • Flashcards: 25 cards for review
   • Practice Exam: 20 questions
   • Answer Key: Complete solutions included
```

## File Structure

```
educational_module_creator/
├── main.py                    # Main application interface
├── module_generator.py        # Core module generation logic
├── slide_processor.py          # PDF/PPTX processing
├── content_extractor.py       # Content analysis and extraction
├── note_generator.py          # Study notes generation
├── question_generator.py      # Practice exam creation
├── requirements.txt           # Python dependencies
└── README.md                 # This file
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is open source and available under the MIT License.