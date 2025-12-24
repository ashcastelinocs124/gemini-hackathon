#!/usr/bin/env python3
"""
Educational Module Creator
A tool to convert slides (PDF/PPTX) into comprehensive educational modules
with notes, practice exams, flashcards, and study materials.
"""

import os
import sys
import argparse
import logging
from typing import Optional

from module_generator import EducationalModuleGenerator


def setup_logging(verbose: bool = False):
    """Setup logging configuration"""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )


def validate_file(file_path: str) -> bool:
    """Validate that the input file exists and is supported"""
    if not os.path.exists(file_path):
        print(f"Error: File '{file_path}' not found.")
        return False

    supported_extensions = [".pdf", ".pptx", ".ppt"]
    file_ext = os.path.splitext(file_path)[1].lower()

    if file_ext not in supported_extensions:
        print(
            f"Error: Unsupported file type '{file_ext}'. Supported types: {', '.join(supported_extensions)}"
        )
        return False

    return True


def print_banner():
    """Print application banner"""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║           Educational Module Creator v1.0                    ║
║  Transform slides into comprehensive learning materials          ║
╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def print_module_preview(module, title: str):
    """Print a preview of the generated module"""
    metadata = module["metadata"]
    content = module["content"]

    print(f"\n{'=' * 60}")
    print(f"MODULE GENERATED: {title}")
    print(f"{'=' * 60}")

    print(f"📊 Statistics:")
    print(f"   • Source: {metadata['source_file']}")
    print(
        f"   • Content Slides: {metadata['content_slides']}/{metadata['total_slides']}"
    )
    print(f"   • Generated: {metadata['generated_date']}")

    print(f"\n🎯 Learning Objectives ({len(content['learning_objectives'])}):")
    for i, obj in enumerate(content["learning_objectives"][:3], 1):
        print(f"   {i}. {obj[:80]}...")

    print(f"\n💡 Key Concepts (Top 5):")
    for i, concept in enumerate(content["key_concepts"][:5], 1):
        print(f"   {i}. {concept}")

    print(f"\n📚 Materials Created:")
    print(f"   • Study Notes: Comprehensive notes with sections")
    print(f"   • Flashcards: {len(module['materials']['flashcards'])} cards for review")
    print(
        f"   • Practice Exam: {module['materials']['practice_exam']['total_questions']} questions"
    )
    print(f"   • Answer Key: Complete solutions included")

    print(f"\n📁 Output Directory: output/")
    print(f"   Files saved with prefix: '{metadata['title']}'")


def main():
    """Main application entry point"""
    parser = argparse.ArgumentParser(
        description="Convert slides into comprehensive educational modules",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py presentation.pdf
  python main.py lecture.pptx --title "Biology 101" --output ./materials
  python main.py slides.pdf --api-key YOUR_API_KEY --verbose
        """,
    )

    parser.add_argument("input_file", help="Path to the slide file (PDF or PPTX)")

    parser.add_argument(
        "--title",
        "-t",
        help="Custom title for the educational module (default: extracted from filename)",
    )

    parser.add_argument(
        "--output",
        "-o",
        default="output",
        help="Output directory for generated files (default: output)",
    )

    parser.add_argument(
        "--api-key",
        "-k",
        help="OpenAI API key for enhanced AI-generated content (optional)",
    )

    parser.add_argument(
        "--verbose", "-v", action="store_true", help="Enable verbose logging"
    )

    parser.add_argument(
        "--preview-only",
        "-p",
        action="store_true",
        help="Only show preview without saving files",
    )

    args = parser.parse_args()

    # Setup logging
    setup_logging(args.verbose)

    print_banner()

    # Validate input file
    if not validate_file(args.input_file):
        sys.exit(1)

    # Get API key from argument or environment
    api_key = args.api_key or os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("\n⚠️  No OpenAI API key provided.")
        print("   • Use --api-key or set OPENAI_API_KEY environment variable")
        print("   • Running in basic mode (rule-based content generation)")
        print()
    else:
        print("✅ OpenAI API key detected - Enhanced AI generation enabled")

    try:
        # Initialize the module generator
        print(f"\n🔧 Initializing module generator...")
        generator = EducationalModuleGenerator(api_key)

        # Generate the module
        print(f"📖 Processing slides: {args.input_file}")
        module = generator.generate_module(
            file_path=args.input_file,
            module_title=args.title,
            output_dir=args.output if not args.preview_only else None,
        )

        # Show results
        module_title = module["metadata"]["title"]
        print_module_preview(module, module_title)

        if not args.preview_only:
            print(f"\n✅ Module successfully created!")
            print(f"📁 All files saved to: {args.output}/")
            print(f"\nGenerated files:")
            print(f"   • {module_title}_module.json")
            print(f"   • {module_title}_notes.txt")
            print(f"   • {module_title}_flashcards.txt")
            print(f"   • {module_title}_exam.txt")
            print(f"   • {module_title}_answer_key.txt")
            print(f"   • {module_title}_summary.txt")
        else:
            print(f"\n📋 Preview mode - No files saved")
            print(f"   Use --output flag to generate actual files")

    except KeyboardInterrupt:
        print(f"\n\n⏹️  Process interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        if args.verbose:
            import traceback

            traceback.print_exc()
        sys.exit(1)


def interactive_mode():
    """Interactive mode for user-friendly operation"""
    print_banner()

    print("🎓 Welcome to Educational Module Creator!")
    print("Let's create comprehensive learning materials from your slides.\n")

    # Get input file
    while True:
        file_path = input("📁 Enter path to your slide file (PDF/PPTX): ").strip()
        if validate_file(file_path):
            break

    # Get module title
    title = input("📝 Enter module title (press Enter to use filename): ").strip()
    if not title:
        title = None  # Will be auto-generated

    # Get output directory
    output_dir = input("💾 Output directory (press Enter for 'output'): ").strip()
    if not output_dir:
        output_dir = "output"

    # Get API key
    api_key = input("🔑 OpenAI API key (press Enter to skip AI enhancement): ").strip()
    if not api_key:
        api_key = os.getenv("OPENAI_API_KEY")

    # Generate module
    try:
        generator = EducationalModuleGenerator(api_key if api_key else None)
        module = generator.generate_module(file_path, title, output_dir)

        module_title = module["metadata"]["title"]
        print_module_preview(module, module_title)
        print(f"\n✅ Module successfully created in '{output_dir}/'")

    except Exception as e:
        print(f"\n❌ Error: {str(e)}")


if __name__ == "__main__":
    # If no arguments provided, run interactive mode
    if len(sys.argv) == 1:
        interactive_mode()
    else:
        main()
