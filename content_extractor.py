import openai
import logging
from typing import List, Dict, Any
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
import numpy as np


class ContentExtractor:
    """Extract and summarize content from slides"""

    def __init__(self, api_key: str = None):
        self.client = openai.OpenAI(api_key=api_key) if api_key else None
        self.logger = logging.getLogger(__name__)

    def clean_text(self, text: str) -> str:
        """Clean and normalize text content"""
        # Remove extra whitespace
        text = re.sub(r"\s+", " ", text)
        # Remove page numbers and slide numbers
        text = re.sub(r"Page \d+|Slide \d+", "", text)
        # Remove special characters that might interfere
        text = re.sub(r"[^\w\s\-\.,!?;:]", "", text)
        return text.strip()

    def extract_key_concepts(self, slides: List[Dict[str, Any]]) -> List[str]:
        """Extract key concepts from slides using TF-IDF and clustering"""
        texts = [
            self.clean_text(slide["text"]) for slide in slides if slide["text"].strip()
        ]

        if not texts:
            return []

        # Use TF-IDF to identify important terms
        vectorizer = TfidfVectorizer(
            max_features=100, stop_words="english", ngram_range=(1, 2)
        )

        try:
            tfidf_matrix = vectorizer.fit_transform(texts)
            feature_names = vectorizer.get_feature_names_out()

            # Get top terms
            mean_scores = np.mean(tfidf_matrix.toarray(), axis=0)
            top_indices = np.argsort(mean_scores)[-20:]  # Top 20 terms

            key_concepts = [feature_names[i] for i in top_indices]
            return key_concepts

        except Exception as e:
            self.logger.error(f"Error in key concept extraction: {str(e)}")
            return []

    def summarize_slide_content(self, slides: List[Dict[str, Any]]) -> str:
        """Summarize all slide content"""
        if not self.client:
            return self._simple_summary(slides)

        all_text = "\n\n".join(
            [
                f"Slide {slide.get('page_number', slide.get('slide_number', 'N/A'))}: {self.clean_text(slide['text'])}"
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
                        "content": "You are an expert educator. Create a comprehensive summary of the educational content from these slides, focusing on key learning objectives and main topics.",
                    },
                    {
                        "role": "user",
                        "content": f"Summarize this slide content:\n\n{all_text}",
                    },
                ],
                max_tokens=1000,
                temperature=0.3,
            )

            return response.choices[0].message.content

        except Exception as e:
            self.logger.error(f"Error in AI summarization: {str(e)}")
            return self._simple_summary(slides)

    def _simple_summary(self, slides: List[Dict[str, Any]]) -> str:
        """Simple text-based summary without AI"""
        key_concepts = self.extract_key_concepts(slides)
        total_slides = len([s for s in slides if s["text"].strip()])

        summary = f"Educational Module Summary:\n"
        summary += f"• Total slides with content: {total_slides}\n"
        summary += f"• Key concepts: {', '.join(key_concepts[:10])}\n"

        # Extract main topics by grouping related slides
        main_topics = self._identify_main_topics(slides)
        if main_topics:
            summary += f"• Main topics: {', '.join(main_topics)}\n"

        return summary

    def _identify_main_topics(self, slides: List[Dict[str, Any]]) -> List[str]:
        """Identify main topics from slide content"""
        texts = [
            self.clean_text(slide["text"]) for slide in slides if slide["text"].strip()
        ]

        if len(texts) < 3:
            return []

        try:
            vectorizer = TfidfVectorizer(max_features=50, stop_words="english")
            tfidf_matrix = vectorizer.fit_transform(texts)

            # Use clustering to identify main topics
            n_clusters = min(5, len(texts) // 2)
            if n_clusters < 2:
                return []

            kmeans = KMeans(n_clusters=n_clusters, random_state=42)
            clusters = kmeans.fit_predict(tfidf_matrix)

            # Get representative terms for each cluster
            feature_names = vectorizer.get_feature_names_out()
            main_topics = []

            for i in range(n_clusters):
                cluster_center = kmeans.cluster_centers_[i]
                top_indices = np.argsort(cluster_center)[-3:]
                topic_terms = [feature_names[idx] for idx in top_indices]
                main_topics.append(" ".join(topic_terms))

            return main_topics

        except Exception as e:
            self.logger.error(f"Error identifying topics: {str(e)}")
            return []

    def extract_learning_objectives(self, slides: List[Dict[str, Any]]) -> List[str]:
        """Extract learning objectives from slides"""
        learning_objectives = []

        for slide in slides:
            text = self.clean_text(slide["text"]).lower()

            # Look for common learning objective patterns
            objective_patterns = [
                r"after this.*?(?:you will|students will|learner will)",
                r"upon completion",
                r"learning objective",
                r"by the end of",
                r"you will be able to",
                r"objective[s]?:",
            ]

            for pattern in objective_patterns:
                if re.search(pattern, text):
                    # Extract sentences containing objectives
                    sentences = re.split(r"[.!?]", text)
                    for sentence in sentences:
                        if re.search(pattern, sentence):
                            learning_objectives.append(sentence.strip())

        # If no explicit objectives found, generate them
        if not learning_objectives and self.client:
            return self._generate_learning_objectives(slides)

        return learning_objectives[:5]  # Limit to top 5 objectives

    def _generate_learning_objectives(self, slides: List[Dict[str, Any]]) -> List[str]:
        """Generate learning objectives using AI"""
        content = "\n".join(
            [slide["text"] for slide in slides[:10] if slide["text"].strip()]
        )

        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": "Generate 3-5 specific, measurable learning objectives based on the educational content provided.",
                    },
                    {
                        "role": "user",
                        "content": f"Create learning objectives for this content:\n\n{content}",
                    },
                ],
                max_tokens=300,
                temperature=0.3,
            )

            objectives_text = response.choices[0].message.content
            # Split into individual objectives
            objectives = re.split(r"\n|;", objectives_text)
            return [
                obj.strip()
                for obj in objectives
                if obj.strip() and len(obj.strip()) > 10
            ]

        except Exception as e:
            self.logger.error(f"Error generating objectives: {str(e)}")
            return []
